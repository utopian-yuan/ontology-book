# 中文开源书许可范围与素材权利核查方案

> 2026-09-24 初查；2026 年 11 月更新当前路径。本轮文件数量来自当时 Git 索引的 222 个跟踪路径，是**重构前历史快照**，当时包含尚未提交的新增文件。现行书稿的六篇正文及附录 A—F 见[书稿清单](https://github.com/utopian-yuan/ontology-book/blob/43e54aecf3e514996df6b8e2bed3786a56114b7f/book/manifest.json)、[实验清单](../examples/manifest.json)与[完整目录](https://github.com/utopian-yuan/ontology-book/blob/43e54aecf3e514996df6b8e2bed3786a56114b7f/book/目录.md)。本文保留供权利方审阅的**双许可提案和待核清单**，不是当前生效的许可声明；仓库首次提交起已有 [MIT License](../LICENSE)，当前授权以该文件为准。GitHub 目标仓库已经存在；本地是否配置远端、是否完成推送或站点部署，应分别以 Git 与 GitHub 记录为准。

## 拟议的授权方式

建议采用两种标准许可，并用**文件类型与明确例外**确定范围，而不把整个 `examples/` 目录粗略归为一种许可：

| 拟议范围 | 本次文件 | 拟议许可 | 读者应如何理解 |
| --- | ---: | --- | --- |
| 中文正文和说明文字：根目录、`book/`、`references/`、`examples/` 中的全部 Markdown | 49 份 `.md` | CC BY-SA 4.0 | 可在符合署名和相同方式共享等条件下复制、改编；页面内的代码围栏与表格，除另有逐项标记外，也随所在 Markdown。若需直接复用可运行代码，应取独立的示例文件。 |
| 教学程序和构建配置：Python、SPARQL 查询、Lua、CSS、GitHub Actions、依赖清单、`.gitignore` | 67 份 `.py`、7 份 `.rq`、1 份 `.lua`、1 份 `.css`、2 份 `.yml`、1 份依赖 `.txt`、1 份 `.gitignore` | Apache-2.0 | 便于读者运行、修改和集成教学程序；依赖清单不改变第三方包各自的许可。 |
| 机器可读的原创教学材料：本体和形状、合成记录、实验输入及保存结果 | 19 份 `.ttl`、70 份 `.json`、2 份 `.csv`、2 份来源 `.txt` | Apache-2.0 | 本体词汇、三元组、查询样例、合成数据及运行结果可随程序复现和改写；不能据此给外部本体、规范词汇或真实数据重新授权。 |

按此划分，222 个当时跟踪文件均有拟议归属；这只是**范围设计**，从未单独对任何文件生效。CC 官方不建议把 CC 许可用于软件，因此可运行文件采用软件许可。Apache 官方建议随作品提供完整许可文本，并对特定文件清楚标记适用范围。两份许可都会授予后续使用者持续的权利；尤其 CC BY-SA 4.0 明确要求许可人先取得必要权利，且停止分发不会终止已作出的许可。初查时“不先放置许可文件”的建议解释了当时状态；首次提交随后加入了 MIT License，当前实际授权应读取[仓库许可文件](../LICENSE)，不能把本提案当成已经采用的双许可。[CC BY-SA 4.0 正式文本](https://creativecommons.org/licenses/by-sa/4.0/legalcode.en)、[CC 软件许可说明](https://creativecommons.org/faq/#can-i-apply-a-creative-commons-license-to-software)、[Apache-2.0 正式文本及适用说明](https://www.apache.org/licenses/LICENSE-2.0)。

## 重构前素材初查（2026-09-24）与尚需人工核对的点

以下数量与路径检查保留为历史快照；当前素材表使用重构后的路径，最终发布须重新盘点。

本地 `git ls-files` 显示 222 个跟踪文件，其中 `book/` 有 23 份 Markdown，`examples/` 有 17 份，`references/` 有 5 份，根目录有 4 份；未跟踪任何图片、PDF、Word 或音视频。Markdown 中未发现内嵌图片语法。根目录有 1 份被 `.gitignore` 排除的原始 Word 选题稿；不得将其、真实个人/单位资料或本地运行输出纳入发布包。这个检查只能说明当时路径和简单语法的状态，不能证明没有被改写过的第三方文字、代码或数据，也不能代替历史审查。

| 素材与位置 | 当前可见依据 | 公开前要确认的权利事实 |
| --- | --- | --- |
| 章节、前后记、附录及写作说明 | 书稿以中文原创叙述和外部链接组织；本次未发现内嵌图片 | 谁对正文、目录和从原始 Word 选题稿发展出的表达拥有授权权利；是否有出版社、单位或合作者的约定；逐段检查可能较长的外部引文和译写。 |
| 可运行代码、Turtle 本体及 SPARQL | 仓库源码为本书教学案例服务，`requirements.txt` 列依赖但未打包依赖源码 | 确认是否包含从第三方仓库改写或复制的代码/公理；若有，逐文件记录原许可、版权声明、改动和相容性，不能用本书 Apache 声明覆盖原权利。 |
| `examples/shared/case/`、`examples/04-applications/ch16-ingest/sources/`、`examples/04-applications/ch18-rag/` 等输入 | 现有说明称设备、规程、工单、人员、审核和片段都是虚构教学样本 | 由熟悉来源的人确认它们不是内部文档、客户数据、真实工单或可识别个人信息的脱敏版；若取材于受限材料，应重新创作或取得允许公开和再授权的依据。 |
| JSON 结果、站点输出和将来的插图 | 结果由固定合成输入生成；`site/` 为忽略的构建产物，当前没有跟踪图片 | 新数据、截图、商标、字体、图表和图片逐项登记来源与许可。第三方素材若依法使用，也要显著标记其**不属于本书许可**；不能只在总页放一个笼统声明。[CC 关于第三方内容的说明](https://creativecommons.org/faq/#may-i-apply-a-cc-license-to-my-work-if-it-incorporates-material-used-under-fair-use-or-another-exception-or-limitation-to-copyright)。 |
| 第三方规范、论文、产品与中文实践资料 | `references/research-notes.md` 记录了链接及各自证据边界；示例图引用少量 PROV-O 术语 IRI | 链接和术语引用不等于取得整篇文章、规范正文、产品界面或外部本体公理的再授权；若未来引用原图、较长段落或代码，需要逐件核对。 |

阅读站点会把 Markdown 转为 HTML，并复制 `examples/` 的可下载代码、数据和 `requirements.txt`；构建器也已预留对纳入 Git 的 `figures/*.html` 与 `images/*.svg` 的复制，但当前尚无此类跟踪文件。新增原创图时，要分别登记可编辑 HTML 源、展示用 SVG、字体和任何外部素材的权利与拟议许可，不能因 HTML 文件使用代码语法就把图示内容自动归入 Apache 范围。发布时应让站点入口能看到两种许可及其范围；由书稿转换出的 HTML 沿用对应 Markdown 的许可，下载文件沿用源文件的许可。网站布局、样式及构建脚本按其源文件归入 Apache 范围。PDF/EPUB 若以后由相同书稿生成，应保留署名、许可范围和第三方例外说明。

## 权利方需要作出的三项决定

1. **署名与权利归属**：公开使用的作者名或笔名、版权主体，以及单位、出版社、共同作者或其他贡献者是否有相关权利。仅有 Git 提交者名称不能证明权利归属。
2. **两种许可及文件划界**：是否接受上述 CC BY-SA 4.0（Markdown）和 Apache-2.0（独立代码与机器可读样例）的范围；若希望合成数据另用许可，应在首次公开前明示到具体文件类型。
3. **素材来源**：确认拟公开的案例原始材料、代码、图表和 Word 派生内容是否均可公开并按相应许可授权；无法确认的项目先列出具体文件、替换或排除。

得到这些决定后，再决定是保留 MIT，还是改为两种许可，并同步许可全文、范围说明、README、站点入口及贡献指南。最终检查须覆盖拟发布提交、完整 Git 历史、生成的 HTML/下载文件、本地链接和实验复现；记录“发现了什么”和“未能证实什么”。[GitHub 官方说明](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/licensing-a-repository)强调：公开仓库若不选择许可，不等于授予通常意义上的复制、修改和再分发权利；本仓库当前已有 MIT 文件，但许可选择仍不能代替素材权利核查。
