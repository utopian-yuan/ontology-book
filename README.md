# 本体工程：从业务语义到可信智能系统

本书面向第一次学习本体、能够读懂表格和业务记录的读者。前两章从订单和工单起步，有开发经验的读者也可以沿随书查询与程序验证自己的判断。读完本书，你应能判断一个企业问题是否值得引入本体，为它建立能回答问题的最小模型，并用来源、预期答案和反例检查这个模型。

例如，检修人员问“3 月 5 日这台泵适用哪一版规程？”你可以先用一张表按设备、批准状态和生效日期筛选。如果已经能稳定答对，就有理由先用这张表。若另一个系统把“最新上传”也叫作“当前有效”，才需要进一步约定修订版的身份和“有效”的含义。书中的章节实验允许你只改一个条件，看答案会怎样变。

## 从哪里开始读

拿到《本体工程-阅读与练习包.zip》后，先完整解压，打开其中的 `ontology-book` 文件夹。直接阅读排印版可打开 `dist/ontology-book.pdf`。想边读边对照数据，打开 `site/index.html`，从目录进入章节即可查看随书网页和本地材料。要批注或改写正文，打开 `dist/本体工程-全书可编辑稿.docx`。`dist` 中也有各章独立的 PDF 和 Word 文件，便于只读或批注其中一章。随书练习在解压目录的 `examples` 文件夹，第一次运行时可照附录 E 确认所在目录。

[全书目录](book/目录.md)收录五篇、24 章及六个附录。按章阅读可以从[第 1 章　从信息孤岛到可计算语义](book/01-理解问题/01-从信息孤岛到可计算语义.md)开始。希望边读边操作，可以打开[如何使用本书](book/00-如何使用本书.md)，按问题找到对应的输入、命令和预期答案。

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
- 第 24 章用公开文件和办公流程的设计说明讨论复用条件。章末可以直接运行 `python examples/05-engineering/ch24-migration/check24.py`，再把文化馆新版目录的单位从 kB 改成 KiB，核对它为什么从命中变为超限。[行业迁移与复用方法](book/05-工程化与治理/24-行业迁移与复用方法.md)

## 运行第一个实验

在仓库根目录打开终端，使用自己准备好的 Python 3.12 环境。下面的查询只用标准库，可以直接运行。

```bash
python examples/shared/case/answer_baseline.py --explain-cq02 --check
```

先看查询日期，再比较三个候选修订版：为什么已经截止的 `r1` 和尚未获批且缺少生效日的 `r3` 都被排除，只有 `PROC-07@r2` 入选？可以对照[逐条判定记录](examples/shared/case/cq02-explanation.json)查看。之后要运行 RDF、SPARQL、OWL 和 SHACL 实验，再安装随书依赖。

```bash
python -m pip install -r requirements.txt
python examples/verify_all.py --check
```

全书核验会重跑固定实验并与[保存的结果](examples/results.json)比较。只检查书稿目录、清单和本地链接，可运行 `python scripts/check_book_structure.py`。[各章实验入口](book/06-附录/E-实验环境与复现指南.md)

## 数据来源与复现范围

广州案例的公告日期、条款和采购包编号来自公开原文。两个观察日和复核单中的工作安排由作者设定。设备检修、审核、检索和模拟动作使用作者编写的合成数据。安装依赖后，这些例子均可用随书文件离线复算。

检修样本能用来核对查询答案、类的推导和违反约束的记录。第 18 章比较九段教学语料上的检索结果，第 19 章的任务写入内存。这些结果都可以回到对应的输入文件核查。各项实验的复现范围见[附录 E](book/06-附录/E-实验环境与复现指南.md)。

## 本地阅读站点与 PDF

生成网页需要 Pandoc。在仓库根目录运行下列命令，然后打开 `site/index.html`。

```bash
python scripts/build_site.py
```

PDF 还需要 XeLaTeX、可用的中文字体、Poppler 和 `rsvg-convert`。准备好这些工具后运行下列命令，打开 `dist/ontology-book.pdf` 即可阅读含目录、插图和附录的整本书。

```bash
python scripts/build_pdf.py
```

## 许可

本仓库当前使用 [MIT License](LICENSE)，版权主体与条件以许可全文为准。第三方规范、论文、产品资料和外部素材仍保留各自权利。资料来源、审校进度和拟议的双许可分别记在仓库中。[资料核查记录](references/research-notes.md) · [外部审校包](references/external-review-packet.md) · [发布核查记录](references/publication-readiness.md) · [许可范围方案](references/license-scope-proposal.md)
