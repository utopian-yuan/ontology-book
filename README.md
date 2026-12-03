# 本体工程：从业务语义到可信智能系统

本书面向有基本软件开发或数据建模经验的读者。读完本书，你应能判断一个企业问题是否值得引入本体，为它建立能回答问题的最小模型，并用来源、预期答案和反例检查这个模型。

例如，检修人员问“3 月 5 日这台泵适用哪一版规程？”你可以先用一张表按设备、批准状态和生效日期筛选。如果已经能稳定答对，就有理由先用这张表。若另一个系统把“最新上传”也叫作“当前有效”，才需要进一步约定修订版的身份和“有效”的含义。书中的章节实验允许你只改一个条件，看答案会怎样变。

## 阅读入口

- 第一次读，可以按自己的问题选章节，也可以从一条只需 Python 标准库的查询开始。[如何使用本书](book/00-如何使用本书.md)
- 五篇正文共 24 章，随后是附录 A—F 和后言。[完整目录](book/目录.md)
- 五篇正文已按章修订并经网页版 ChatGPT 复审，现供作者和外部读者审阅。[逐章审读记录](references/editorial-audit.md)
- 查章节状态、实验输入、运行命令和预期结果。[书稿清单](book/manifest.json) · [实验清单](examples/manifest.json)

### 当前结构

| 部分 | 内容 |
| --- | --- |
| 1．理解问题 | 第 1—4 章：问题、核心概念、项目范围与本体工程生命周期。 |
| 2．建立模型 | 第 5—10 章：术语、概念模型、身份、时间、规则与复用。 |
| 3．形式化与验证 | 第 11—15 章：RDF、RDFS/OWL、SPARQL、推理与校验、质量评价。 |
| 4．知识与智能应用 | 第 16—20 章：知识接入、存储与服务、RAG、Agent、应用模式。 |
| 5．工程化与治理 | 第 21—24 章：架构、治理、生产化与行业迁移。 |
| 附录 | A—F 收录术语、建模规范、检查清单、练习参考答案、复现指南和资料索引。 |

## 章节案例与实验

- **设备检修。** 用同一组虚构设备和规程比较普通查询、OWL 推理和 SHACL 校验。每项实验都给出自己的输入和预期，可以按需选做。[样本与五道问题](examples/shared/case/README.md) · [形式化实验](examples/03-formalization/README.md)
- **公告更正。** 第 13 章用广州中医药大学的两份公开采购公告解释一个查询错误。只取最新公告，会漏掉原公告中仍适用的联合体条款。[按日期查条款的案例复盘](examples/03-formalization/ch13-sparql/notice-versions/README.md)
- **来源与应用。** 沿一条合成审核记录检查文档来源、检索片段及模拟审批，也可以直接查看保存的结果。[来源接入](examples/04-applications/ch16-ingest/README.md) · [RAG 实验](examples/04-applications/ch18-rag/README.md) · [动作模拟](examples/04-applications/ch19-agent/README.md) · [设备检修实验复盘](examples/shared/maintenance-review/设备检修实验复盘.md)
- 第 24 章用核电和智能办公两份设计说明讨论哪些概念可以复用、哪些假设需要重新核实。[行业迁移与复用方法](book/05-工程化与治理/24-行业迁移与复用方法.md)

## 安装与快速验证

在 Python 3.12 环境中运行；若系统没有 `python3.12` 命令，先按[附录 E](book/06-附录/E-实验环境与复现指南.md)核对解释器路径，再替换第一行：

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python scripts/check_book_structure.py
.venv/bin/python examples/verify_all.py --check
```

结构检查核对清单、目录和本地链接。全书核验还会重跑固定实验，包括广州采购包两个观察日的条款查询，并逐项比对保存的结果。[结构检查](scripts/check_book_structure.py) · [全书核验入口](examples/verify_all.py) · [全量结果](examples/results.json)

## 数据来源与复现范围

广州案例的公告日期、条款和采购包编号来自公开原文。两个观察日和复核单中的工作安排由作者设定。设备检修、审核、检索和模拟动作使用作者编写的合成数据。安装依赖后，这些例子均可用随书文件离线复算。

检修样本能用来核对查询答案、类的推导和违反约束的记录。第 18 章比较九段教学语料上的检索结果，第 19 章的任务写入内存。这些结果都可以回到对应的输入文件核查。各项实验的复现范围见[附录 E](book/06-附录/E-实验环境与复现指南.md)。

## 本地阅读站点与 PDF

安装 Pandoc 后运行：

```bash
.venv/bin/python scripts/build_site.py
```

输出位于已忽略的 `site/`。构建器只从 Git 已跟踪文件生成页面并检查本地链接；站点构建通过不等于内容审校或公开部署。根目录的 Word 选题稿含本地出版资料，已被忽略规则排除，不得纳入公开提交。

PDF 使用同一份 Markdown、书稿清单和 `book/assets/` 图片，通过 Pandoc + XeLaTeX 自动生成，不单独维护 PDF 源文件。macOS 可安装 `pandoc` 与 Homebrew 的 `texlive`、`poppler`；Ubuntu 需安装 `pandoc`、`texlive-xetex`、`texlive-lang-chinese`、`texlive-latex-extra`、`texlive-fonts-recommended`、`fonts-noto-cjk` 和 `poppler-utils`。SVG 图片还需要 `rsvg-convert`。

```bash
.venv/bin/python scripts/build_pdf.py
```

输出为已忽略的 `dist/ontology-book.pdf`。构建器按清单合并章节，生成目录和分页，将正文中的本地文件链接转为 GitHub 源码链接，并在编译后检查 PDF 文件头与页数。字体与环境差异可能影响排版；首次生成后应查看目录、代码块、表格、图片和页眉页脚。GitHub Actions 会构建 PDF 并上传为 `ontology-book-pdf` Artifact。

## 许可

本仓库当前使用 [MIT License](LICENSE)，版权主体与条件以许可全文为准。第三方规范、论文、产品资料和外部素材仍保留各自权利。资料来源、审校进度和拟议的双许可分别记在仓库中。[资料核查记录](references/research-notes.md) · [外部审校包](references/external-review-packet.md) · [发布核查记录](references/publication-readiness.md) · [许可范围方案](references/license-scope-proposal.md)
