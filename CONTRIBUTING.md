# 感谢你的贡献

感谢你愿意为本项目作出贡献！

我们相信开放协作的力量，也希望这本书、其中的实验和围绕它生长的工具，能够帮助更多人理解本体工程。项目仍处于早期阶段，你的阅读、反馈和分享都很珍贵。

你可以按自己的方式参与：试读、提出疑问、记录勘误、补充反例、改进实验、撰写文章、制作工具，或通过 Pull Request 分享你的修改。我们欢迎不同的思路，不要求遵循固定模板或既定路线；这份仓库也可以成为你的灵感与起点，而不是必须遵守的方向。

分享材料时，请确保自己有权发布，并避免包含真实客户资料、凭据、个人联系方式或未经许可的第三方内容。

再次感谢你让这个项目变得更好。探索未至之境。

## 提交案例与勘误

请写明册号与出版号、章节和原句。改动判断规则时，附一条能让新旧规则给出不同结果的合成记录，并说明预期差异。涉及插图和摘录时，请写清出处和许可范围，见 [NOTICE](NOTICE) 与[企业进阶篇使用说明](book/practice/LICENSE.md)。

## 本地复核

使用 Python 3.12、Pandoc 和 Poppler。在独立环境中安装依赖，新增的站点文件须先加入 Git 索引，构建程序只读取受版本管理的文件。

```sh
python -m pip install -r requirements.txt pymupdf==1.26.7 beautifulsoup4==4.14.3
python scripts/check_environment.py
python scripts/check_book_structure.py
python scripts/check_practice.py
python scripts/test_book_structure.py
python scripts/test_lab.py
python examples/verify_all.py --check
python scripts/build_site.py
python scripts/check_series.py
python scripts/check_reader_edition.py
python scripts/check_publication_files.py
```

生成的阅读站入口为 `site/index.html`。`check_series.py` 对照书稿、网页和两册 PDF，逐章检查书签、正文段落、表格和程序。`check_reader_edition.py` 核对单独下载的实验包以及历史版整书和内嵌资料。两册的署名和许可各自保留。

## 重新排版

两册共用 `scripts/print.css`，分别读取两份书稿清单。用 Python 3.12、Pandoc 和 Chromium 排印。只做网页检查无需安装浏览器。初次排版先安装以下依赖。

```sh
python -m pip install -r scripts/requirements-print.txt
python -m playwright install chromium
python scripts/print_series.py --proof
```

检查 `dist/series` 的样书、目录和封面。确认后运行 `python scripts/print_series.py`，同时生成 `books/` 下的两册 PDF、出版清单和 `images/` 下的两个封面缩略图。再按上面的本地复核命令建站和校验。正式发行新版本时同步更新两份书稿清单中的出版号。

已装浏览器可通过 `CHROMIUM` 指定可执行文件。本次排印用 macOS 宋体和黑体。其他平台可装思源宋体和思源黑体的 Noto CJK SC 版本。字体和浏览器版本会影响分页，换环境后需要重新查看样页。`ontology-book.pdf` 和同号旧资料按历史出版记录保留。

## 双册实验包与阅读站回归

首次双册 PDF 固定配套 OE-LAB-02。阅读站和源码目前推荐 OE-LAB-03。两册 PDF、首发标签、附件名与各版摘要见[发行清单](books/releases.json)。`book/manifest.json` 内的 `online_revision` 仍用于生成当时的 PDF。提交程序前，在新目录解压对应 ZIP，执行 `python lab.py verify`。01 册使用 `python lab.py guide 4`，02 册使用 `python lab.py guide 12 --volume 02`。

更新已发行的练习时，在发行清单中选用新编号 `current_lab`，保留旧版归档和摘要。先将新输入文件加入 Git 索引，运行 `python scripts/build_lab.py`，检查 `dist/` 下的 ZIP。确认后将新包复制到仓库根目录，把脚本输出的 SHA-256 记入清单的 `labs`，同步两份 README 的入口并加入 Git。构建时逐个核对所有归档，再按源码检查当前包的成员。发布后不要重写同名文件。

建站后可在本机使用 Chromium 检查两个视口的首页、下载、搜索、插图和案例。已有 Chrome 可设置环境变量 `CHROMIUM` 指向可执行文件，跳过浏览器安装。

```sh
python -m pip install playwright==1.58.0
python -m playwright install chromium
python scripts/test_reader.py
```

PR 只执行检查。主分支检查通过后，Pages 部署同一份产物，随后核对线上双语首页、两册 PDF、实验包、群码图片与阅读脚本。浏览器测试仅请求本机站点，不提交入群申请。

## 首次试读记录

可邀请初学者和工程读者各三位独立试读。先请对方从首页选册下载，再只领 01 袋并保存首答，最后从 02 册第 12 章找到发票案例，解释送审与支付的区别。只记录匿名代号、任务用时、首次走错的位置、是否提前看到答案和需要的提示。两人以上在同一步遇阻时，先改提示，再请新读者复测。程序检查、作者审阅、真人试读分别记录。反馈中不要提供个人资料或业务原件。

### 匿名试读记录表

每人每项任务单独一行，保存在本地。未试做的项目留空。首次完成后再向读者展示提示，避免影响首答。工具预检还会在微信入群日期前七天及过期后显示提醒，日期不一致时请先对照两份指南。

| 匿名代号 | 试读版本及设备 | 任务 | 用时 | 首次走错处 | 提前看到答案 | 提示与完成情况 |
| --- | --- | --- | --- | --- | --- | --- |
| | | 选册与下载 | | | | |
| | | 01 袋初审与保存首答 | | | | |
| | | 区分送审与支付 | | | | |
