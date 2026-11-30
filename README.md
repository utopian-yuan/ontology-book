# 本体工程：从业务语义到可信智能系统

本书是一份中文本体工程书稿与合成实验仓库，目前处于**作者自测初稿、重构已通过本地验收**阶段。全书按 **7 个部分、24 章、2 个实战项目、6 个附录**组织；这表示目录、文件结构、固定合成实验和本地站点构建已通过检查，不表示全书已完成专家审校、外部试读、素材权利核查或真实企业验收。

## 阅读入口

- [完整目录](book/目录.md)：章节、项目、附录及三级小节导航。
- [书稿清单](book/manifest.json)：7 个部分及各项正文路径、状态、迁移来源和交付物。
- [实验清单](examples/manifest.json)：实验归属、合成数据声明、运行命令和预期结果。
- [全书核验入口](examples/verify_all.py)：检查新结构、目录标题、本地链接及固定合成实验。
- [独立结构检查](scripts/check_book_structure.py)：只检查书稿结构、清单、标题与本地链接。
- [如何使用本书](book/00-如何使用本书.md)：首次阅读与最小实验路径。

### 当前结构

| 部分 | 内容 |
| --- | --- |
| 1．理解问题 | 第 1—4 章：问题、核心概念、项目范围与本体工程生命周期。 |
| 2．建立模型 | 第 5—10 章：术语、概念模型、身份、时间、规则与复用。 |
| 3．形式化与验证 | 第 11—15 章：RDF、RDFS/OWL、SPARQL、推理与校验、质量评价。 |
| 4．知识与智能应用 | 第 16—20 章：知识接入、存储与服务、RAG、Agent、应用模式。 |
| 5．工程化与治理 | 第 21—24 章：架构、治理、生产化与行业迁移。 |
| 6．实战项目 | 实战项目 A：从小型案例走完本体工程闭环；实战项目 B：从业务文档构建可追溯的知识系统。 |
| 7．附录 | 附录 A—F：术语、建模规范、检查清单、参考答案、复现指南、资料索引。 |

详细分工以[完整目录](book/目录.md)为准，不在此复制 24 章全文。全书方向与发布门槛见[写作与开源方案](写作与开源方案.md)，执行状态与历史演进见[写作计划](BOOK_PLAN.md)，旧→新映射见[仓库重构计划](仓库重构计划.md)。

## 主要材料

- [前言](book/00-前言.md)、[后记](book/99-后记.md)与[附录 A—F](book/目录.md#附录)。
- [实战项目 A](book/06-实战项目/A-从小型案例走完本体工程闭环.md)及[示例入口](examples/projects/project-a/README.md)：复核前章机制，串接来源、查询、引用与模拟动作。
- [实战项目 B](book/06-实战项目/B-从业务文档构建可追溯的知识系统.md)：项目骨架与边界说明，尚无独立数据集或实现。
- [第 24 章：行业迁移与复用方法](book/05-工程化与治理/24-行业迁移与复用方法.md)：核电与智能办公的未实施设计，不是行业验收。
- [贯穿案例数据说明](examples/shared/case/README.md)：完全虚构的设备检修与项目协作样本。
- [形式化实验](examples/03-formalization/README.md)、[来源接入实验](examples/04-applications/ch16-ingest/README.md)、[RAG 实验](examples/04-applications/ch18-rag/README.md)、[动作模拟](examples/04-applications/ch19-agent/README.md)。
- [资料核查记录](references/research-notes.md)、[外部审校包](references/external-review-packet.md)、[发布核查记录](references/publication-readiness.md)与[许可范围方案](references/license-scope-proposal.md)。

## 安装与快速验证

在 Python 3.12 环境中运行；若系统没有 `python3.12` 命令，先按[附录 E](book/07-附录/E-实验环境与复现指南.md)核对解释器路径，再替换第一行：

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements-ontology.txt
.venv/bin/python scripts/check_book_structure.py
.venv/bin/python examples/verify_all.py --check
```

结构检查确认清单、章节编号、目录标题和本地链接；总入口还会运行书稿固定的合成实验，[实验清单](examples/manifest.json)用于登记归属、命令和预期结果，当前不驱动总入口调度。2026-11-30 已重跑并保存[全量结果](examples/results.json)：24 章、2 个项目、6 个附录、17 组实验、304 个目录标题、66 份 Markdown、零本地断链，固定合成实验全部通过。命令从仓库根目录执行。

## 合成数据与安全边界

所有固定实验只使用作者编写的合成数据，在本地内存、临时数据库或仓库内已审阅文件上运行，不连接真实业务系统。案例中的身份、压力读数、规程状态、日期、审核、可见范围和审批均为教学输入；脚本通过只证明这些固定输入上的局部结果。

现有实验不验证真实企业资料、外部数据库同步、第三方本体公理导入、真实登录权限、事务与并发、外部系统写入、大模型生成效果、GraphRAG 部署、核电设施或办公租户。查询、SHACL、引用指针和模拟审批通过，都不能替代来源真实性、领域确认或业务授权。复现范围见[附录 E](book/07-附录/E-实验环境与复现指南.md)。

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

本仓库当前使用 [MIT License](LICENSE)，版权主体与条件以许可全文为准。第三方规范、论文、产品资料和外部素材仍保留各自权利；仓库许可不能覆盖未经授权复制的内容。更细的正文／代码双许可建议见[许可范围方案](references/license-scope-proposal.md)，该建议尚未采用。
