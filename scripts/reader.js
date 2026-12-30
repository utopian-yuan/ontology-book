// Designed to work from file:// as well as a static web host. No remote services.
(() => {
  const $ = selector => document.querySelector(selector);
  const root = new URL(document.body.dataset.root, location.href);
  const en = document.documentElement.lang === 'en';
  const tools = $('.tools');
  const active = $('.layout > .sidebar [aria-current]');
  if (active) active.parentElement.scrollTop = Math.max(0, active.offsetTop - innerHeight / 3);
  const toc = $('#local');
  const items = [...document.querySelectorAll('article h2[id], article h3[id]')];
  toc.hidden = !items.length;
  for (const h of items) {
    const link = document.createElement('a');
    link.href = '#' + encodeURIComponent(h.id);
    link.textContent = h.textContent;
    link.className = h.localName;
    link.onclick = () => {
      toc.open = false;
      const fold = h.closest('details');
      if (fold) fold.open = true;
    };
    toc.querySelector('nav').append(link);
  }
  document.addEventListener('click', ev => {
    if (!toc.contains(ev.target)) toc.open = false;
  });
  document.addEventListener('keydown', ev => {
    if (ev.key === 'Escape' && toc.open) {
      toc.open = false;
      toc.querySelector('summary').focus();
    }
  });
  // Avoid localStorage for answers, search terms or sensitive data.
  const bookmark = 'oe:last-reading:' + root.href;
  const resume = $('#resume');
  try {
    const previous = localStorage.getItem(bookmark);
    if (previous) {
      const url = new URL(previous);
      if (url.href.startsWith(root.href + 'book/') && url.href !== location.href) {
        resume.href = url.href;
        resume.hidden = false;
      }
    }
  } catch { /* Private browsing can disable storage. */ }
  const progress = $('progress');
  function position() {
    const length = document.documentElement.scrollHeight - innerHeight;
    progress.value = length > 0 ? scrollY / length : 1;
  }
  tools.hidden = false;
  position();
  addEventListener('scroll', position, {passive:true});
  addEventListener('resize', position);
  addEventListener('pagehide', () => {
    if (!active || !items.length) return;
    const heading = items.filter(h => h.getBoundingClientRect().top < 160).pop();
    const url = new URL(location.href);
    url.hash = heading?.id || '';
    try { localStorage.setItem(bookmark, url.href); } catch { /* Optional. */ }
  });
  // Fetch the local static index only when the reader requests search.
  const finder = document.createElement('dialog');
  finder.className = 'finder';
  finder.setAttribute('aria-label', en ? 'Search' : '搜索全书');
  finder.innerHTML = '<form method="dialog"><input type="search" autocomplete="off"><button>×</button></form><p role="status"></p><ol></ol>';
  document.body.append(finder);
  const input = finder.querySelector('input');
  const status = finder.querySelector('p');
  const list = finder.querySelector('ol');
  input.placeholder = en ? 'Search the Chinese book and lab' : '搜索两册正文与实验室';
  input.setAttribute('aria-label', input.placeholder);
  finder.querySelector('button').setAttribute('aria-label', en ? 'Close' : '关闭搜索');
  input.onkeydown = e => { if (e.key === 'Enter') e.preventDefault(); };
  const practice = document.querySelector('#bid-desk');
  const scope = document.createElement('select');
  scope.setAttribute('aria-label', en ? 'Search in' : '搜索范围');
  const labels = en ? ['All', '01 · Foundations', '02 · Enterprise', 'Lab']
                    : ['全部', '01 · 基础与实战', '02 · 企业进阶', '实验室'];
  ['all', '01', '02', 'lab'].forEach((key, i) => scope.add(new Option(labels[i], key)));
  status.before(scope);
  scope.onchange = search;
  const more = document.createElement('button');
  more.className = 'more';
  more.type = 'button';
  more.hidden = true;
  more.textContent = en ? 'Show more' : '显示更多';
  list.after(more);
  const expandSearch = document.createElement('input');
  scope.hidden = Boolean(practice);
  if (practice) {
    const opt = document.createElement('label');
    expandSearch.type = 'checkbox';
    opt.append(expandSearch, ' 搜索全书（含后续解答）');
    status.before(opt);
    expandSearch.onchange = () => {
      scope.hidden = !expandSearch.checked;
      scope.value = 'all';
      search();
    };
  }
  let composing = false;
  let results = [];
  // Match only spaces at Chinese/Latin boundaries. Keep identifiers, English
  // word breaks and the original character offsets used in snippets intact.
  const boundary = /(?<=\p{Script=Han})\s*(?=[A-Za-z0-9])|(?<=[A-Za-z0-9])\s*(?=\p{Script=Han})/u;
  function queryPattern(query) {
    const parts = query.split(boundary).map(part => part.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'));
    return new RegExp(parts.join('\\s*'), 'iu');
  }
  function search() {
    if (!window.bookSections || composing) return;
    results = [];
    more.hidden = true;
    const query = input.value.trim().toLowerCase();
    list.replaceChildren();
    if (!query) {
      status.textContent = practice && !expandSearch.checked ? '当前只搜本题。' : en ? 'Try SHACL, 终验 or 发票.' : '例如 终验、发票、SHACL。结果可能包含答案。';
      return;
    }
    const pattern = queryPattern(query);
    for (const [url, title, heading, text] of window.bookSections) {
      if (practice && !expandSearch.checked && !url.split('#')[0].endsWith('/教育标.html')) continue;
      const volume = url.startsWith('book/practice/') ? '02' : url.startsWith('book/') ? '01' : 'lab';
      if (scope.value !== 'all' && scope.value !== volume) continue;
      const offset = text.search(pattern);
      const direct = pattern.test(heading);
      if (!direct && offset < 0) continue;
      const rank = direct ? (heading === title ? 2 : 1) : 0;
      results.push({url, title, heading, rank, sample: text.slice(Math.max(0, offset - 24), offset + 65)});
    }
    results.sort((a,b) => b.rank - a.rank);
    status.textContent = en ? results.length + ' sections' : '找到 ' + results.length + ' 处' +
      (results.length ? '' : '，请换一个词试试');
    showBatch();
    list.scrollTop = 0;
  }
  function showBatch() {
    const start = list.childElementCount;
    for (const {url, title, heading, sample} of results.slice(start, start + 30)) {
      const li = document.createElement('li');
      const a = document.createElement('a');
      a.href = new URL(url, root).href;
      a.textContent = heading && heading !== title ? title + ' · ' + heading : title;
      a.onclick = () => {
        finder.close();
        if (a.href === location.href) revealProof();
      };
      const summary = document.createElement('span');
      summary.textContent = sample;
      li.append(a, summary);
      list.append(li);
    }
    more.hidden = list.childElementCount >= results.length;
    if (start) list.children[start].querySelector('a').focus();
  }
  more.onclick = showBatch;
  input.addEventListener('compositionstart', () => { composing = true; });
  input.addEventListener('compositionend', () => { composing = false; search(); });
  input.oninput = search;
  let loading = false;
  $('#search').onclick = () => {
    finder.showModal();
    input.focus();
    if (window.bookSections) return search();
    if (loading) return;
    loading = true;
    status.textContent = en ? 'Loading…' : '正在载入本地索引…';
    const index = document.createElement('script');
    index.src = new URL('search-data.js', root).href;
    index.onload = search;
    index.onerror = () => {
      loading = false;
      status.textContent = en ? 'Index unavailable. Reopen to retry.' : '未找到索引，请确认阅读站文件完整后重新打开。';
    };
    document.head.append(index);
  };

  // A scrollable enlargement keeps narrow labels legible without leaving the chapter.
  const zoom = document.createElement('dialog');
  zoom.className = 'zoom';
  zoom.innerHTML = '<form method="dialog"><a target="_blank" rel="noopener">原图</a><button>返回正文</button></form><div><img alt=""></div>';
  document.body.append(zoom);
  document.querySelectorAll('.chapter-display a img').forEach(img => {
    img.parentElement.addEventListener('click', event => {
      if (event.ctrlKey || event.metaKey || event.shiftKey) return;
      event.preventDefault();
      zoom.querySelector('a').href = img.parentElement.href;
      const expanded = zoom.querySelector('img');
      expanded.src = img.src;
      expanded.alt = img.alt;
      zoom.showModal();
      zoom.querySelector('div').scrollTo(0,0);
    });
  });

  function revealProof() {
    const proof = document.getElementById(location.hash.slice(1));
    if (!proof?.matches('#bid-desk details[data-proof]')) return;
    proof.open = true;
    proof.scrollIntoView();
  }
  const desk = $('#bid-desk');
  if (desk) {
    revealProof();
    addEventListener("hashchange", revealProof);
    const rows = [...desk.querySelectorAll('fieldset')];
    const summary = $('#summary');
    let first = null;
    let hints = false;
    expandSearch.addEventListener('change', () => { hints ||= expandSearch.checked; });
    function clear() {
      for (const line of rows) {
        line.querySelector('.verdict').hidden = true;
        for (const box of line.querySelectorAll('[data-expected]')) box.removeAttribute('aria-invalid');
      }
      summary.textContent = '';
    }
    desk.addEventListener('input', clear);
    desk.addEventListener('reset', () => {
      clear();
      desk.querySelectorAll('details').forEach(d => d.open = false);
    });
    desk.addEventListener('submit', e => {
      e.preventDefault();
      if (!first) {
        first = answer();
        $('#first-copy').hidden = false;
      }
      let count = 0, valid = 0, checked = 0;
      for (const row of rows) {
        const match = row.querySelector('input:checked').value === row.dataset.result;
        const hint = row.querySelector('.verdict');
        hint.hidden = false;
        hint.querySelector('b').textContent = (match ? '判断一致' : '再查两页') + ' · 参考意见为' + row.dataset.result;
        const corrections = [];
        for (const box of row.querySelectorAll('[data-expected]')) {
          const good = box.value.trim().toUpperCase() === box.dataset.expected;
          box.setAttribute('aria-invalid', String(!good));
          if (!good) corrections.push(box.dataset.label + ' 应为 ' + box.dataset.expected);
          valid += Number(good);
          checked++;
        }
        hint.querySelector('span').textContent = corrections.length ? corrections.join('。') + '。' : '四栏编号一致。';
        count += Number(match);
      }
      summary.textContent = '与参考决定一致 ' + count + ' / ' + rows.length + ' 行。编号一致 ' + valid + ' / ' + checked + ' 栏。请同事再核理由和角色。';
    });
    function answer() {
      const lines = ['教育标 Z1-V2 · S01 · 01 袋 · 内部教学', new Date().toISOString(),
        summary.textContent ? '已核对的答卷' : first ? '看过参考意见后的重答' :
          hints ? '核对前的记录（曾开启全书搜索）' : '核对前的记录'];
      for (const row of rows) {
        lines.push('', row.querySelector('legend').textContent);
        for (const field of row.querySelectorAll('[data-expected]')) {
          lines.push(field.dataset.label + '　' + (field.value.trim() || '未填'));
        }
        lines.push('判断　' + (row.querySelector('input:checked')?.value || '未作答'),
          '依据与补查　' + (row.querySelector('input[name^="note"]').value || '未填'));
        const hint = row.querySelector('.verdict');
        if (!hint.hidden) lines.push('核对意见　' + hint.textContent);
      }
      return lines.join('\n');
    }
    function download(contents, label) {
      const blob = new Blob([contents], {type:'text/plain;charset=utf-8'});
      const save = document.createElement('a');
      save.href = URL.createObjectURL(blob);
      save.download = '教育标-V2-' + label + '.txt';
      save.click();
      setTimeout(() => URL.revokeObjectURL(save.href), 2000);
    }
    $('#first-copy').onclick = () => download(first, '本页首答');
    $('#save-copy').onclick = () => download(answer(), summary.textContent ? '核对后' : first ? '重答' : '我的答卷');
  }
  const invoice = $('.invoice select');
  if (invoice) {
    const show = () => document.querySelectorAll('.invoice p').forEach((p,i) => p.hidden = i !== invoice.selectedIndex);
    invoice.onchange = show;
    show();
  }
})();
