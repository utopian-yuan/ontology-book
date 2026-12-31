"""Loopback downloads and offline reading-site regression checks. Run after build_site.py."""
import json
import re
import os
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread
from pathlib import Path
import unittest
from urllib.parse import unquote

from check_deployment import verify

from playwright.sync_api import sync_playwright, expect

SITE = Path(__file__).resolve().parents[1] / "site"


class ReaderTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.runtime = sync_playwright().start()
        cls.browser = cls.runtime.chromium.launch(executable_path=os.environ.get("CHROMIUM"))
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), partial(SimpleHTTPRequestHandler, directory=str(SITE)))
        Thread(target=cls.server.serve_forever, daemon=True).start()
        expect.set_options(timeout=5000)

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.browser.close()
        cls.runtime.stop()

    def open_page(self, path, width, http=False):
        page = self.browser.new_page(viewport={"width": width, "height": 820}, offline=not http)
        self.addCleanup(page.close)
        page.set_default_timeout(10000)
        page.goto(f"http://127.0.0.1:{self.server.server_port}/{path}" if http else (SITE / path).as_uri())
        self.assertLessEqual(page.evaluate("document.documentElement.scrollWidth"), width)
        return page

    def test_publication_assets(self):
        verify(f"http://127.0.0.1:{self.server.server_port}/")

    def test_volume_credits(self):
        for path, credits in (
            ("index.html", ("袁梦伟、马金龙、徐志坚、谢睿 编著", "马金龙、袁梦伟、徐志坚、谢睿 编著")),
            ("README.en.html", ("Written and edited by Mengwei Yuan, Jinlong Ma, Zhijian Xu, and Rui Xie",
                                "Written and edited by Jinlong Ma, Mengwei Yuan, Zhijian Xu, and Rui Xie")),
        ):
            page = self.open_page(path, 375)
            guide = SITE.parent / ("README.md" if path == "index.html" else "README.en.md")
            table = next(block for block in guide.read_text(encoding="utf-8").split("\n\n") if block.startswith("| **01"))
            for i, credit in enumerate(credits, 1):
                with self.subTest(path=path, volume=i):
                    self.assertTrue(any(credit in row.split("|")[i] for row in table.splitlines()))
                    expect(page.locator(f".vol-{i:02} .series-text")).to_contain_text(credit)
                    section = page.locator(f"article .vol-{i:02} > h2")
                    expect(section).to_contain_text(f"{i:02}")
                    expect(section.locator("xpath=following-sibling::p[1]")).to_contain_text(credit)
                    if path == "index.html":
                        contents = page.locator(f".vol-{i:02} .jacket").get_attribute("href")
                        directory = self.open_page(contents, 375)
                        expect(directory.locator("article > p").first).to_contain_text(credit)

    def test_home_guides(self):
        book = SITE.parent / "book"
        first = json.loads((book / "manifest.json").read_text(encoding="utf-8"))
        second = json.loads((book / "practice/manifest.json").read_text(encoding="utf-8"))
        volumes = (
            ("book", [item for item in first["items"] if item["kind"] == "chapter"]),
            ("book/practice/v216", second["chapters"]),
        )
        for path, suffix, title in (("index.html", "", "两本书怎么选"),
                                    ("README.en.html", ".en", "Choosing a volume")):
            with self.subTest(path=path):
                page = self.open_page(path, 375)
                header = page.locator(".series-head")
                expect(header.locator(f'img[src="images/readme/series{suffix}.png"]')).to_be_visible()
                expect(page.locator("article > h2").first).to_have_text(title)
                expect(page.locator(f'article img[src="images/readme/learning-map{suffix}.svg"]')).to_be_visible()
                for phrase in ("两次投标", "同一道题，做三遍", "two bids", "first-review"):
                    self.assertNotIn(phrase, page.locator("article").inner_text())
                for i, (root, chapters) in enumerate(volumes, 1):
                    expected = [(Path(root) / item["path"]).with_suffix(".html").as_posix()
                                for item in chapters]
                    volume = page.locator(f".vol-{i:02}")
                    start = volume.locator(".actions a").first
                    self.assertEqual(unquote(start.get_attribute("href")), expected[0])
                    volume.locator("summary").click()
                    links = volume.locator('details a[href^="book/"]').evaluate_all(
                        "links => links.map(a => decodeURI(a.getAttribute('href')))")
                    self.assertEqual([href for href in links if href in expected], expected)
                    volume.locator("summary").click()

    def test_groups_and_downloads(self):
        for width in (375, 1366):
            for path, anchor in (("index.html", "qq群"), ("README.en.html", "qq-group")):
                with self.subTest(path=path, width=width):
                    page = self.open_page(path, width, http=True)
                    wechat = "微信读者群" if anchor == "qq群" else "wechat-reader-group"
                    for selector in (".quick a", "article h3"):
                        order = page.locator(selector).evaluate_all(
                            "els => els.map(e => e.id || decodeURIComponent(e.hash.slice(1)))")
                        self.assertLess(order.index(wechat), order.index(anchor))
                    page.locator(f'.quick a[href="#{wechat}"]').click()
                    expect(page.locator(f"#{wechat}")).to_be_in_viewport()
                    page.locator(f'.quick a[href="#{anchor}"]').click()
                    expect(page.locator(f"#{anchor}")).to_be_in_viewport()
                    expect(page.locator('article a[href="https://qm.qq.com/q/JslKg0rYEQ"]')).to_be_visible()
                    for image in ("qq-group.webp", "wechat-group.jpg"):
                        img = page.locator(f'article a[href="images/{image}"] img')
                        img.scroll_into_view_if_needed()
                        page.wait_for_function("img => img.naturalWidth > 0", arg=img.element_handle())
                    for link in page.locator(".bookshelf a[download], .shared-lab a[download]").all():
                        link.scroll_into_view_if_needed()
                        with page.expect_download() as download:
                            link.click()
                        self.assertEqual(download.value.path().read_bytes(),
                                         (SITE / link.get_attribute("href")).read_bytes())

    def test_search_and_composition(self):
        page = self.open_page("index.html", 375)
        page.locator("#search").click()
        finder = page.locator(".finder")
        query = finder.locator("input[type=search]")
        query.fill("业务")
        expect(finder.locator("li")).to_have_count(30)
        finder.locator("button.more").click()
        expect(finder.locator("li")).to_have_count(60)
        query.dispatch_event("compositionstart")
        query.fill("abc")
        expect(finder.locator("li")).to_have_count(60)
        query.dispatch_event("compositionend")
        expect(finder.locator("li")).to_have_count(0)
        query.fill("发票")
        for value, prefix in [("01", "book/0"), ("02", "book/practice/"), ("lab", "examples/lab/")]:
            finder.locator("select").select_option(value)
            urls = finder.locator("li a").evaluate_all("links => links.map(a => decodeURI(a.href))")
            self.assertTrue(urls and all(prefix in url for url in urls), urls)
        finder.locator("li a").first.click()
        expect(finder).not_to_be_visible()

    def test_all_chapter_titles(self):
        page = self.open_page("index.html", 375)
        page.locator("#search").click()
        page.wait_for_function("window.bookSections !== undefined")
        query = page.locator(".finder input[type=search]")
        for volume, expected in (("01", 39), ("02", 14)):
            page.locator(".finder select").select_option(volume)
            links = page.locator(f".vol-{volume} details a").evaluate_all(
                "links => links.map(a => [a.textContent, a.href])")
            titles = [(m[1], href) for text, href in links
                      if (m := re.match(r"^(?:第 \d+ 章|\d\d) (.*)", " ".join(text.split())))]
            self.assertEqual(len(titles), expected)
            for title, href in titles:
                with self.subTest(title=title):
                    query.fill(title)
                    results = page.locator(".finder li a").evaluate_all("ls => ls.map(a => a.href)")
                    self.assertIn(href, results[:3])

    def test_evidence_only_search(self):
        page = self.open_page("examples/lab/教育标.html", 375)
        page.locator("#search").click()
        page.wait_for_function("window.bookSections !== undefined")
        query = page.locator(".finder input[type=search]")
        for phrase in ("报告对象不符", "本行证据相符", "发票"):
            query.fill(phrase)
            self.assertEqual(page.locator(".finder li").count(), 0)
        for phrase in ("HT-A", "PRJ-2024-001"):
            query.fill(phrase)
            self.assertGreater(page.locator(".finder li").count(), 0)
        page.locator(".finder li a").first.click()
        expect(page.locator("#proof-10 p")).to_be_visible()
        expect(page.locator("#proof-10")).to_be_in_viewport()
        expect(page.locator("#bid-desk .verdict:visible")).to_have_count(0)

    def test_routes_and_offline_downloads(self):
        for path in ("index.html", "README.en.html"):
            page = self.open_page(path, 375)
            img = page.locator(".series-head img")
            self.assertIn("-small.png", img.evaluate("i => i.currentSrc"))
            self.assertGreater(img.evaluate("i => i.naturalWidth"), 0)
            items = page.locator('article > details:has(a[href$="#focus-14"])')
            route = items.filter(has=page.locator('a[href$="#focus-06"]')).last
            route.locator("summary").click()
            expect(route.locator('a[href*="#focus-"]')).to_have_count(7)
            self.assertLessEqual(page.evaluate("document.documentElement.scrollWidth"), 375)
            # file:// origins can open a PDF inline instead of emitting a download.
            # Resolve the offline target, then test the actual download on loopback.
            served = self.open_page(path, 375, http=True)
            for name in ("ontology-book.pdf", "OE39-20261226-01.zip"):
                selector = f'article a[download][href="{name}"]'
                self.assertEqual(page.locator(selector).evaluate("a => a.href"), (SITE / name).as_uri())
                link = served.locator(selector)
                link.evaluate("e => e.closest('details').open = true")
                with served.expect_download() as download:
                    link.click()
                self.assertEqual(download.value.path().read_bytes(), (SITE / name).read_bytes())

    def test_first_attempt_search(self):
        page = self.open_page("examples/lab/教育标.html", 375)
        page.locator("#search").click()
        page.locator('.finder input[type="search"]').fill("发票")
        expect(page.locator(".finder [role=status]")).to_contain_text("找到 0 处")
        expect(page.locator(".finder select")).not_to_be_visible()
        page.locator('.finder input[type="checkbox"]').check()
        expect(page.locator(".finder li").first).to_be_visible()

    def test_v216_chapter_and_pairing(self):
        page = self.open_page("book/practice/v216/07.html", 375)
        expect(page.locator("footer")).to_contain_text("V2.16")
        expect(page.locator("article img")).to_have_count(10)
        image = page.locator('img[src$="7-7.jpg"]')
        image.scroll_into_view_if_needed()
        page.wait_for_function("img => img.naturalWidth > 0", arg=image.element_handle())
        image.click()
        expect(page.locator("dialog.zoom")).to_be_visible()
        page.keyboard.press("Escape")
        page.locator('article a[href="../07.html#focus-07"]').click()
        self.assertTrue(page.url.endswith("/practice/07.html#focus-07"))
        expect(page.locator("a.case-link")).to_be_visible()

    def test_figures_and_cases(self):
        for width in (375, 1366):
            page = self.open_page("book/practice/11.html", width)
            figures = page.locator(".chapter-display img")
            expect(figures).to_have_count(17)
            expect(figures.first).to_have_attribute("loading", "eager")
            expect(figures.last).to_have_attribute("loading", "lazy")
            figures.last.click()
            expect(page.locator("dialog.zoom")).to_be_visible()
            page.keyboard.press("Escape")
            page = self.open_page("examples/lab/迁移练习.html", width)
            expect(page.locator(".replay")).to_have_count(14)
            page.locator(".invoice select").evaluate("el => el.closest('details').open = true")
            page.locator(".invoice select").select_option(index=1)
            expect(page.locator(".invoice p:visible")).to_contain_text("待复核")


if __name__ == "__main__":
    unittest.main(verbosity=2)
