# 中文开源版发布前核查记录

本记录初建于 2026 年 11 月 30 日。以下先记当前阅读版，再按日期保留早期版本的核查范围。仓库推送、自动检查和阅读站点部署分别以各自的记录为准。

## 2026 年 12 月 26 日　七篇修订稿

《本体工程》由袁梦伟、马金龙署名，公司为广州启明致远。按[全书目录](../book/目录.md)顺读前言、使用说明、39 章、附录 A—F 与后言。本版的 [OE39-20261226-01.zip](../OE39-20261226-01.zip) 也随整书 PDF 附送。第一次试做按[阅读指南](../book/00-如何使用本书.md)分次取题。[实验清单](../examples/manifest.json)中的 42 组有各自的输入条件和[核算结果](../examples/results.json)。

## 2026 年 12 月 21 日　六篇版核查记录

2026 年 12 月 21 日的[合订稿](https://github.com/utopian-yuan/ontology-book/blob/43e54aecf3e514996df6b8e2bed3786a56114b7f/ontology-book.pdf)共 643 页，署名为广州启明致远。前言在第 4 页，第六篇从第 504 页开始，附录从第 547 页开始，后言在第 642、643 页。全书含 144 幅正文图、298 张表。206 道章末题的答案集中在附录 D，从第 569 页按章往返。重排前的 521 页本地稿已保存，两个版本的书稿内容和随书资料相同。

正文和附录有 408 个编号标题。[图片目录](https://github.com/utopian-yuan/ontology-book/blob/43e54aecf3e514996df6b8e2bed3786a56114b7f/book/assets/README.md)按章存放实际引用的 SVG。36 组实验的检查结果见[随书报告](https://github.com/utopian-yuan/ontology-book/blob/43e54aecf3e514996df6b8e2bed3786a56114b7f/examples/results.json)。作者已选定此版用于 GitHub 仓库。外部平台实际写入和企业验收均无实测证据。[审读记录](editorial-audit.md)

- [书稿清单](https://github.com/utopian-yuan/ontology-book/blob/43e54aecf3e514996df6b8e2bed3786a56114b7f/book/manifest.json)依次列出前言、使用说明、六篇 30 章、附录 A—F 和后言。原有附录目录名保留。
- [完整目录](https://github.com/utopian-yuan/ontology-book/blob/43e54aecf3e514996df6b8e2bed3786a56114b7f/book/目录.md)按节导航。[实验清单](https://github.com/utopian-yuan/ontology-book/blob/43e54aecf3e514996df6b8e2bed3786a56114b7f/examples/manifest.json)记录来源、输入、工作目录和预期结果。
- [随书检查](https://github.com/utopian-yuan/ontology-book/blob/43e54aecf3e514996df6b8e2bed3786a56114b7f/examples/verify_all.py)核对 30 章和六个附录。[结构检查](https://github.com/utopian-yuan/ontology-book/blob/43e54aecf3e514996df6b8e2bed3786a56114b7f/scripts/check_book_structure.py)另有[故障样例](https://github.com/utopian-yuan/ontology-book/blob/43e54aecf3e514996df6b8e2bed3786a56114b7f/scripts/test_book_structure.py)。
- [配套资料](https://github.com/utopian-yuan/ontology-book/blob/43e54aecf3e514996df6b8e2bed3786a56114b7f/scripts/build_materials.py)版本为 BPLUS-20261221-01。使用 PDF 附件或[同版 ZIP](https://github.com/utopian-yuan/ontology-book/blob/43e54aecf3e514996df6b8e2bed3786a56114b7f/BPLUS-20261221-01.zip)，解压后先运行[完整性检查](https://github.com/utopian-yuan/ontology-book/blob/43e54aecf3e514996df6b8e2bed3786a56114b7f/verify_materials.py)。日志、讨论稿、试读反馈、虚拟环境和私有资料不随包分发。
- 从 GitHub 的同一提交下载 PDF 和 ZIP，核对版本、附件和摘要，复做首条查询、办理与回退。自动检查见[仓库工作流](https://github.com/utopian-yuan/ontology-book/actions/workflows/checks.yml)。本地站点构建和 GitHub Pages 部署分开记录。

第 13 章公开公告案例的本地复算结果见[全量报告](https://github.com/utopian-yuan/ontology-book/blob/43e54aecf3e514996df6b8e2bed3786a56114b7f/examples/results.json)的 `public_tender_review` 字段。9 月 29 日两行、10 月 1 日四行，每行附来源网址和条款位置。

## 较早阅读版的核查记录

2026 年 12 月 16 日的五篇版共 562 页，133 幅正文图、269 张表、174 道练习、390 个编号标题、31 组实验。该版的入口与页码保留在当时的核查记录中。

2026-12-08 阅读版共 335 页，26 章有 100 幅图，详细目录有 382 个编号小节。167 道章末练习与附录 D 题号逐一对应。当时生成的 134 个网页均已检查本地链接和锚点。

2026-12-07 本地 26 章版的结构检查涵盖 384 个编号标题，167 道思考题均与附录 D 按章逐题对应。站点构建得到 134 个 HTML 页面，本地链接与锚点检查通过。真实平台租户的审批、账号和目标写入仍待企业环境验证。

2026-11-30 当时的工作树通过结构检查和全量实验复算。目录与正文的 283 个编号标题一致，62 份 Markdown 的本地文件链接均可解析。用工作树中拟发布的文件建立隔离 Git 副本后，阅读站点生成 100 个 HTML 页面，本地链接与锚点检查通过。PDF 共 192 页，已核对目录从第 24 章接入附录 A—F，再到后言。

## 2026-11-30 较早书稿的核查记录

- 当时的结构检查和全量合成实验均通过。Pandoc 3.14 构建 104 个 HTML 页面，构建器报告的本地链接与锚点全部有效。
- 浏览器结构检查覆盖首页、完整目录、第 17 章、设备检修实验、附录 E，以及共享案例 JSON、实验清单、核验脚本和 LICENSE 下载；资源均返回 200，检查页无控制台错误。因未打开 Qoder Browser 可见面板，本次没有取得可见截图，不能把 DOM 检查称为完整视觉验收。
- 发布路径检查覆盖 242 个跟踪文件；历史扫描覆盖 76 个可达提交、970 条路径记录、1114 个文本 blob 和 242 个跟踪工作树文本文件，没有受限路径或内容模式命中。两个知乎问题 ID 按既有窄范围规则识别为网址路径，不是手机号内容命中。

## 历史核查证据（2026-09-28，重构前十五章快照）

以下结果保留原日期与统计，不自动覆盖后续重构和改稿。

| 核查项 | 本次结果 | 不能据此推断 |
| --- | --- | --- |
| 正文与案例 | 十五章、前后记和四份附录已写成初稿；五题查询、推理、SHACL、来源审核、检索对照和模拟动作由总入口复核 | 内容已获领域专家认可，或案例可直接用于企业生产 |
| 跟踪文件路径 | `python3 scripts/check_publication_files.py` 通过：222 个跟踪文件中没有该脚本禁止的 Word、密钥、环境文件和生成目录路径 | 文件正文及历史完全没有敏感信息 |
| 本地提交历史与暂存区 | `python3 scripts/audit_publication_history.py --check` 通过：非浅克隆中有 73 个可达提交、837 次历史文件路径记录；当时索引的 222 个 blob 也纳入内容扫描，未发现受限制的历史路径 | 其他机器或远端存在本地未取得的提交，或所有私有资料已被穷尽识别 |
| 启发式正文扫描 | 共检查 969 个不超过 2 MB 的 Git 对象文本 blob 和工作树中 222 个跟踪文本文件；无二进制或大文件跳过，也无未解释的邮箱、手机号格式、常见凭据赋值、私钥块及 GitHub token 形式命中 | 扫描器能识别所有凭据、私人信息、引文或版权问题；未跟踪文件不属于本次拟提交路径扫描范围 |
| 阅读网站 | 本轮本地 Pandoc 站点构建出 67 个 HTML 页面；本地链接与标题锚点通过检查。构建器仅从 Git 跟踪文件读取 Markdown 和示例 | GitHub Pages 已实际部署或外部链接长期有效 |
| GitHub Actions | `.github/workflows/checks.yml` 和 `pages.yml` 已写好；Pages 方案与 GitHub 官方推荐的自定义构建流程相符 | 工作流已在 GitHub runner 上成功运行，或仓库已设置 Pages 来源 |

路径检查脚本只检查**当前被 Git 跟踪的文件名**。历史扫描脚本现在同时检查本地可达提交、索引 blob 与工作树中的跟踪文本，并只报告命中的对象或路径，不打印匹配内容；它不在默认浅克隆的 CI 中运行，也不能判断作者权利或引用是否合规。本轮有一个手机号格式的启发式命中，脱敏核对后确认它恰好处在[知乎文章链接](research-notes.md)的 `question/<数字ID>/answer/<数字ID>` 路径段。扫描器仅对该完整网址模式中的问题 ID 作窄范围例外，并在报告中列出例外对象；同一行其他位置和其他网址中的手机号格式仍会告警。此判断只解释**本次字符串命中**，不证明引用页面没有其他个人信息。首次公开推送前应对最终提交与完整历史做人工复核，尤其核对案例文档、注释、引用材料和任何新加入的图片或数据。当时核查的检修示例和文档为合成教学材料；第三方规范、论文、产品和中文实践文章以链接与独立归纳的方式引用，仍需在发布版本复核每一处引文、图表和代码的来源与许可。

本轮按 README 原命令运行 `python3 scripts/build_site.py` 时，曾发现书稿已链接的四个原创实验文件仍是未跟踪状态，构建器因只读取 Git 索引而报告 20 处失效链接。现仅将 `check_record_id_projection.py`、`record-id-projection-results.json`、`check_query_evidence_ref.py` 和 `query-evidence-ref-results.json` 加入索引，未提交或推送；再按原命令构建得到 67 页、零本地断链，总核验与发布路径／历史启发式检查也通过。此处的原因与处理依据 [Git 官方对 `git ls-files` 默认读取索引的说明](https://git-scm.com/docs/git-ls-files)及本仓库构建脚本；先前使用临时索引的成功结果不能代替读者直接运行的结果。以上仍只覆盖上述当时工作树与索引，首次公开发布要在最终提交状态重跑。

此后第 7 章新增的 `check_ontology_instance_scope.py` 和 `ontology-instance-scope-results.json` 也因被正文引用而精确加入索引。当时 220 个跟踪路径重新通过发布路径及历史启发式检查，阅读站点仍为 67 页、零本地断链；这两个文件尚未提交或推送。

此后第 3 章新增的 `check_revision_link_gap.py` 和 `revision-link-gap-results.json` 也已精确加入索引。本次索引含 222 个路径；直接构建阅读站点为 67 页、零本地断链，总核验与发布路径／历史启发式扫描通过。两个新文件尚未提交或推送。

2026-09-28 在第 13 章发布物对照、附录清单与 W3C 草案状态更新后，又对**当时工作树与索引**运行总入口、站点构建、发布路径检查及历史启发式扫描，均退出 0：15 章、196 个编号标题、49 份 Markdown、零本地断链；站点 67 页；索引 222 个路径；本地可达历史 73 个提交、837 条路径记录，扫描 969 个对象文本 blob 和 222 个跟踪工作树文本文件。报告中只有已解释的知乎网址问题 ID 例外，没有内容模式命中。`git diff --check` 也通过。新增的 OEO 与 W3C 内容只阅读并引用固定版本原文，没有导入外部本体或复制其图示；当前核查仍不覆盖未跟踪文件、外部链接长期可用性、第三方素材的最终权利判断和公开 GitHub 运行结果。

## 素材与输出范围初查（2026-09-24 历史快照）

以下文件数量与排除路径对应当时索引；新结构的当前发布范围须重新盘点。

当时索引的 222 个跟踪文件中有 49 份 Markdown、67 份 Python 脚本，以及 Turtle、SPARQL、JSON、CSV、TXT、CSS、Lua 和工作流等文本文件；**没有被跟踪的图片、PDF、Word 或其他媒体文件**。仓库根目录有 1 份原始 Word 选题稿，已被 `.gitignore` 排除；本地 `site/` 中没有 Word 文件。书稿中的外部规范、论文、产品和中文实践材料以资料链接与作者归纳为主，不能因此直接认定每段引文、代码和未来配图都具有再发布权利。

阅读站点除把跟踪的 Markdown 转为 HTML，还会复制跟踪的示例代码和合成数据供读者下载；将来纳入 Git 的 `figures/*.html` 和 `images/*.svg` 也会进入站点。因此正文、站点页面、图示和可下载样例都要进入最终素材权利清单。构建器目前只读取 Git 跟踪文件，排除了未跟踪的本地草稿及 `examples/04-applications/ch18-rag/runs/` 等运行输出；这项防泄露检查仍需在最终构建产物上复核。

## 许可和署名：发布前的明确决定

计划中曾建议正文采用 **CC BY-SA 4.0**、原创示例代码采用 **Apache-2.0**；[许可范围与素材权利核查方案](license-scope-proposal.md)按当时索引的 222 个跟踪文件列出 Markdown、程序及机器可读样例的拟议边界和待核权利事实。该双许可建议尚未采用。仓库首次提交起已有 [MIT License](../LICENSE)，当前实际授权以该文件为准；仍需由有权决定的人确认署名、正文与图示范围、第三方素材例外，以及是否维持 MIT 或正式改用双许可：

1. **署名与权利方**：公开展示的作者名、版权归属，以及是否存在雇主、合作者或其他人对书稿、案例和代码的权利。
2. **文字与图示**：`book/`、说明性 Markdown、未来原创配图是否采用 CC BY-SA 4.0；如纳入第三方素材，逐项注明其原有许可和署名，不能简单套用本书许可。
3. **代码与机器可读样例**：`scripts/`、`.github/workflows/`、`examples/` 下的 Python、SPARQL、Turtle、JSON、CSV、TXT 等文件如何划界。混合目录中的说明文字和可执行文件不能仅凭目录名默认同一许可；合成数据也需明确适用许可。
4. **最终呈现**：选择后放置对应许可全文及范围说明，在仓库首页、阅读站点和发布包中让读者能找到；对未获授权的素材先删除或替换。

这个建议保留两种授权的不同目的：CC BY-SA 4.0 允许在满足署名与相同方式共享等条件下改编文字；Apache-2.0 是软件许可，规定代码再分发等条件。具体权利范围以各自的[正式许可文本](https://creativecommons.org/licenses/by-sa/4.0/legalcode)和[Apache 官方文本](https://www.apache.org/licenses/LICENSE-2.0)为准。选择许可应由权利方决定，本记录不代替法律审查。

## 首次公开发布的顺序

1. 冻结拟公开提交，复核正文、案例、外部引用、附件和完整 Git 历史；确认作者、权利方与现有 MIT 许可的适用范围，并核对 README 声明。
2. 在非浅克隆的完整本地历史上重新运行 `python3 scripts/audit_publication_history.py --check`；对拟公开提交运行 `python3 scripts/check_book_structure.py`、`python3 scripts/check_publication_files.py`、`python3 examples/verify_all.py --check` 和 `python3 scripts/build_site.py`，查看构建产物及首页、目录、章节、可下载样例和本地临时文件排除效果。网站构建通过只证明展示与本地链接，不证明所有技术断言或真实环境行为。
3. 核对 GitHub 账号或组织、目标仓库 `utopian-yuan/ontology-book` 与公开范围，配置本地远端并推送。公开仓库中的源码在推送时即对外可见；即使仓库设为私有，GitHub 官方也提示 Pages 站点可能公开，因此在 Pages 上线前须独立检查站点产物。
4. 在仓库设置中把 Pages 发布来源选为 **GitHub Actions**，允许 `pages.yml` 上传并部署本地构建的静态站点；按 GitHub 建议将 `github-pages` 环境限制为默认分支部署。查看 Actions 的实际运行记录、部署网址以及线上章节与下载文件。
5. 首版标签、README 与站点醒目标记当前审阅阶段，列出已验证实验与未验证范围。后续外部审校、勘误和新资料复核应作为可追踪的修订，不把一次站点部署当作内容完稿。

目前第 1 步中的**署名、素材权利和许可范围决定**尚未全部完成；仓库已有 MIT 许可文件，GitHub 目标仓库 `utopian-yuan/ontology-book` 也已存在。是否已配置远端、是否已推送、Actions 是否成功及 Pages 是否上线，须在操作后分别核对，不能从目标 URL 或本地验收推断。`pages.yml` 在推送到 `main` 后会自动执行；推送前应先完成上述材料核查。

## 本记录依据

- [GitHub：为仓库选择许可](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/licensing-a-repository)
- [GitHub：配置 Pages 发布来源](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site)
- [Creative Commons：CC BY-SA 4.0 摘要与正式文本入口](https://creativecommons.org/licenses/by-sa/4.0/)
- [Apache Software Foundation：Apache License 2.0](https://www.apache.org/licenses/LICENSE-2.0)
