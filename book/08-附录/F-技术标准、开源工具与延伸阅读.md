# 附录 F　技术标准、开源工具与延伸阅读

## F.1　沿问题读第一份材料

读技术资料，可以先把书合上，写出一句你最想核实的话。比如“没有查到一条记录，能否断定它没有发生？”请带着这个问题去看定义、工具实际做了什么和业务负责人作过什么约定。三处的根据各有用途。

| 问题 | 回书里 | 原始材料 |
| --- | --- | --- |
| 本体的定义怎样演变 | [第 1 章](../01-理解问题/01-从信息孤岛到可计算语义.md) | [本体的定义](https://tomgruber.org/writing/ontolingua-kaj-1993/) · [A Translation Approach to Portable Ontology Specifications](https://doi.org/10.1006/knac.1993.1008) |
| 框架与专家知识怎样进入计算机 | [第 1 章](../01-理解问题/01-从信息孤岛到可计算语义.md) | [A Framework for Representing Knowledge](https://courses.media.mit.edu/2004spring/mas966/Minsky%201974%20Framework%20for%20knowledge.pdf) · [The Art of Artificial Intelligence](https://ijcai.org/proceedings/1977/231) |
| 一份作品与手里这一册如何区分 | [第 1 章](../01-理解问题/01-从信息孤岛到可计算语义.md) | [《BIBFRAME 2.0 模型概览》](https://www.loc.gov/bibframe/docs/bibframe2-model.html) |
| 一个范围怎样改成可回答的问题 | [第 3 章](../01-理解问题/03-用业务问题定义项目范围.md) | [《Ontology Development 101》第 3 节，步骤一](https://protege.stanford.edu/publications/ontology_development/ontology101.pdf#page=5) · [《本体能力问题的类型与特征》定义 2、3](https://arxiv.org/html/2412.13688v1#S3.SS2) |
| 如何组织开发和领域确认 | [第 4 章](../01-理解问题/04-本体工程的生命周期与整体架构.md) | [LOT 方法](https://lot.linkeddata.es/) · [《电子采购本体方法》](https://docs.ted.europa.eu/epo-home/methodology2024.html) |
| 两种名称能否作同一语言的首选标签 | [第 6 章](../02-建立模型/06-术语体系与概念定义.md) | [SKOS 参考规范第 5.4 节](https://www.w3.org/TR/skos-reference/#labels) · [S14 勘误](https://www.w3.org/2006/07/SWD/SKOS/reference/20090811-errata) |
| 两个名字指同一个体时有何后果 | [第 8 章](../02-建立模型/08-身份、标识与实体消歧.md) | [OWL 2 结构规范第 9.6.1 节](https://www.w3.org/TR/owl2-syntax/#Individual_Equality) · [OWL 2 RL 相等规则](https://www.w3.org/TR/owl2-profiles/#Reasoning_in_OWL_2_RL_and_RDF_Graphs_using_Rules) |
| 导入时要核哪些依赖 | [第 11 章](../02-建立模型/11-本体复用、设计模式与模块化.md) | [OWL 2 结构规范第 3.4 节](https://www.w3.org/TR/owl2-syntax/#Imports) |

表 F-1　先找能承担这句话的资料

[资料核查记录](../../references/research-notes.md)保留原始链接和历次查阅范围。日期不同的规范草案、工具版本、产品说明与实测结果分别记录。本册自编文字和图表按[仓库许可](../../LICENSE)使用。《本体驱动智能》另见[企业进阶篇使用说明](../practice/LICENSE.md)。所引公告、标准、论文、产品和外部项目沿用各自的权利与使用条件。

## F.2　建模方法和技术标准

- **第一次划定范围。** Noy 和 McGuinness 的 *Ontology Development 101* 在 Step 1 先问用途、范围和使用者，Step 2 再考察可复用的现有本体。可拿第 3 章的一道合同问题对照阅读，记下哪项区别会改变名单，以及哪项资料虽在合同里出现、却与问题无关。[Stanford 原文 PDF](https://protege.stanford.edu/publications/ontology_development/ontology101.pdf#page=5)
- **把项目拆成可以交接的活动。** 先在 LOT 的方法图上找到需求、实现、发布和维护，再看欧盟电子采购本体如何安排领域专家确认与候选发布。回到第 4 章，分别指出预约政策、来源记录和服务台回读由谁提供。两份材料可以对照通用活动与具体项目的分工。[LOT 方法](https://lot.linkeddata.es/) · [欧洲联盟出版局的 ePO 方法](https://docs.ted.europa.eu/epo-home/methodology2024.html)
- **多个既有模型怎样一起使用。** 文集 *Ontology Engineering in a Networked World* 的方法章介绍 NeOn Methodology。读第 11 章时，可从书目中找出“复用非本体资源”“复用本体资源”“评价”等不同议题，再查自己正在做的那一种。词表给了一个名称、外部模型贡献一条分类公理，这两种复用对本地答案的影响不同。[文集目录](https://link.springer.com/book/10.1007/978-3-642-24794-1) · [NeOn 方法章](https://link.springer.com/chapter/10.1007/978-3-642-24794-1_2)

| 所问的问题 | 回书里 | 查原节 |
| --- | --- | --- |
| 什么能出现在三元组的三个位置 | [第 12 章](../03-形式化与验证/12-RDF：用三元组表达知识.md) | [RDF 1.1 §3.1 三元组](https://www.w3.org/TR/rdf11-concepts/#section-triples) · [RDF 1.1 §3.3，字面量与值](https://www.w3.org/TR/2014/REC-rdf11-concepts-20140225/#section-Graph-Literal) |
| 图名与数据集怎么写 | [第 12 章](../03-形式化与验证/12-RDF：用三元组表达知识.md) | [RDF 1.1 数据集](https://www.w3.org/TR/rdf11-concepts/#section-dataset) · [TriG](https://www.w3.org/TR/trig/) |
| 定义域、值域和存在限制能推出什么 | [第 13 章](../03-形式化与验证/13-RDFS与OWL：赋予本体形式语义.md) | [RDFS 定义域与值域](https://www.w3.org/TR/rdf-schema/#ch_domain) · [OWL 2 直接语义 §2.2.3，类表达式](https://www.w3.org/TR/owl2-direct-semantics/#Class_Expressions) |
| 为什么得到重复行和未绑定变量 | [第 14 章](../03-形式化与验证/14-SPARQL：查询知识与发现关系.md) | [投影与重复解](https://www.w3.org/TR/sparql11-query/#modDistinct) · [可选图模式](https://www.w3.org/TR/sparql11-query/#optionals) |
| 谁受检，哪项值不符合要求 | [第 15 章](../03-形式化与验证/15-语义推理与数据校验.md) | [W3C SHACL 目标与焦点节点](https://www.w3.org/TR/shacl/#targets) · [SHACL §3.6.2，校验结果](https://www.w3.org/TR/2017/REC-shacl-20170720/#results-validation-result) |
| 哪些分母不能混用 | [第 17 章](../03-形式化与验证/17-本体测试与质量评价.md) | [Manning、Raghavan 与 Schütze，检索结果集的评价](https://www-nlp.stanford.edu/IR-book/html/htmledition/evaluation-of-unranked-retrieval-sets-1.html) |

表 F-2　把同一条事实带到不同的规范中

**2026 年 12 月修订　先核版本，再决定采用哪种写法**

标准数字化项目可从[国家标准信息页](https://openstd.samr.gov.cn/bzgk/std/newGbInfo?hcno=25590A00B58C94EE8F675D1A6B01DD5F)核对 GB/T 48000.3—2026 的名称及实施日期，再按第 11 章复核条文身份。企业的审批人、执行权限和追责路径要另据业务制度建模。

原版实验沿用 [RDF 1.1](https://www.w3.org/TR/rdf11-concepts/)、[SPARQL 1.1](https://www.w3.org/TR/sparql11-query/) 和 [SHACL 2017](https://www.w3.org/TR/2017/REC-shacl-20170720/)。本分支的[两份扫描实验](../../examples/practice/双份扫描.md)将下列文档作为版本对照。前三项选取部分语法实测，第四项只作规范阅读。

1. [RDF 1.2 Concepts，2026-11-16 候选推荐草案](https://www.w3.org/TR/2026/CRD-rdf12-concepts-20261116/)　查三元组项在数据模型中的位置。
2. [Turtle 1.2，2026-12-18 工作草案](https://www.w3.org/TR/2026/WD-rdf12-turtle-20261218/)　比较只重述和同时断言的写法。
3. [SPARQL 1.2，2026-12-22 工作草案](https://www.w3.org/TR/2026/WD-sparql12-query-20261222/)　对照三元组项的类型检查和分量提取函数。
4. [SHACL 1.2 Core，2026-12-17 工作草案](https://www.w3.org/TR/2026/WD-shacl12-core-20261217/)　区分已有来源的质量、至少有一个来源和应交清单的完整性。

## F.3　从材料读到知识服务

| 遇到的问题 | 回书里 | 可对照的原始资料 |
| --- | --- | --- |
| 一份公告改了什么，什么没改 | [第 14 章](../03-形式化与验证/14-SPARQL：查询知识与发现关系.md) | [原招标公告](https://www.ccgp.gov.cn/cggg/dfgg/gkzb/202509/t20250910_25328363.htm) · [更正公告](https://www.ccgp.gov.cn/cggg/dfgg/gzgg/202509/t20250930_25469288.htm) |
| 谁在何时生成或使用了材料 | [第 18 章](../04-企业知识工程/18-企业知识体系与知识获取.md) | [W3C PROV-O 的基础术语与关系](https://www.w3.org/TR/prov-o/#description-starting-point-terms) |
| 一段文字怎样指回原文 | [第 19 章](../04-企业知识工程/19-企业文档解析与结构化处理.md) | [Web Annotation §4.2.4，文本引用选择器](https://www.w3.org/TR/2017/REC-annotation-model-20170223/#text-quote-selector) · [文本位置选择器](https://www.w3.org/TR/annotation-model/#text-position-selector) |
| 整页与逐格识别为何不同 | [第 19 章](../04-企业知识工程/19-企业文档解析与结构化处理.md) | [Tesseract 页面分割模式](https://tesseract-ocr.github.io/tessdoc/ImproveQuality.html#page-segmentation-method) · [简体中文识别数据](https://github.com/tesseract-ocr/tessdata_fast) |
| 按序列标记抽取是什么思路 | [第 20 章](../04-企业知识工程/20-本体驱动的知识抽取.md) | [Conditional Random Fields](https://repository.upenn.edu/bitstreams/4905e2c0-e9d5-4961-804b-973de8bdfc7c/download) |
| 表的空值与关联怎样映射 | [第 21 章](../04-企业知识工程/21-数据映射、实体对齐与知识融合.md) | [W3C R2RML 的逻辑表和三元组映射](https://www.w3.org/TR/r2rml/#logical-tables) · [R2RML 空值与生成 RDF 项](https://www.w3.org/TR/r2rml/#generated-rdf-term) · [R2RML 引用对象映射](https://www.w3.org/TR/r2rml/#foreign-key) |
| 属性图与 RDF 图各怎样表示关系 | [第 23 章](../04-企业知识工程/23-知识图谱的存储、查询与服务化.md) | [RDF 1.1 Concepts，三元组与图](https://www.w3.org/TR/rdf11-concepts/#section-rdf-graph) · [Neo4j 图模型说明](https://neo4j.com/docs/getting-started/appendix/graphdb-concepts/) |
| 索引是否实际使用，事务何时可见 | [第 23 章](../04-企业知识工程/23-知识图谱的存储、查询与服务化.md) | [SQLite EXPLAIN QUERY PLAN](https://www.sqlite.org/eqp.html) · [Apache Jena TDB 事务说明](https://jena.apache.org/documentation/tdb/tdb_transactions.html) |

表 F-3　原文位置、映射与读取范围

第 14 章的公告用于检验真实公开文本中的日期与适用范围。第 4、36 章及其后续各章使用的澄川材料另见[原件目录](../../examples/bids/README.md)。每件的文号、版次、日期、首次可查时间和模拟签认只对该练习有效。两套材料不能互证。

## F.4　从引用查到工具回执

| 遇到的问题 | 回书里 | 从哪里读起 |
| --- | --- | --- |
| 检索器与生成器怎样配合 | [第 25 章](../05-本体与人工智能/25-本体驱动的检索增强生成.md) | [Lewis 等人的 RAG 原论文](https://proceedings.neurips.cc/paper/2020/hash/6b493230205f780e1bc26945df7481e5-Abstract.html) · [Lewis 等，RAG §2.1—2.3](https://papers.nips.cc/paper_files/paper/2020/file/6b493230205f780e1bc26945df7481e5-Paper.pdf#page=3) |
| 双编码检索与图上汇总各解决什么问题 | [第 26 章](../05-本体与人工智能/26-知识图谱增强的检索与推理.md) | [Karpukhin 等，Dense Passage Retrieval，§3](https://aclanthology.org/2020.emnlp-main.550/) · [From Local to Global](https://arxiv.org/abs/2404.16130) |
| 图谱辅助检索有哪些实现选择 | [第 26 章](../05-本体与人工智能/26-知识图谱增强的检索与推理.md) | [GraphRAG 全局查询说明](https://microsoft.github.io/graphrag/query/global_search/) · [GraphRAG 局部查询说明](https://microsoft.github.io/graphrag/query/local_search/) · [KAG 论文](https://arxiv.org/abs/2409.13731) |
| 列出工具后如何调用，错误怎样返回 | [第 29 章](../05-本体与人工智能/29-Agent运行时怎样使用本体.md) | [MCP 2025-06-18，工具发现与调用](https://modelcontextprotocol.io/specification/2025-06-18/server/tools) · [MCP 2025-11-25 变更说明](https://modelcontextprotocol.io/specification/2025-11-25/changelog) |
| 数据如何接入，怎样追到来源 | [第 31 章](../06-企业架构与治理/31-深入理解PalantirOntology、Foundry与AIP.md) | [Data Connection](https://www.palantir.com/docs/foundry/data-connection/overview) · [Data Lineage](https://www.palantir.com/docs/foundry/data-lineage/overview) |
| 对象和动作分别说明什么 | [第 31 章](../06-企业架构与治理/31-深入理解PalantirOntology、Foundry与AIP.md) | [对象类型](https://www.palantir.com/docs/foundry/object-link-types/object-types-overview) · [Action Types](https://www.palantir.com/docs/foundry/action-types/overview) |
| 如何回查审批与外部处理结果 | [第 32 章](../06-企业架构与治理/32-国内企业的本体建设与系统集成.md) | [获取审批实例详情](https://open.feishu.cn/document/server-docs/approval-v4/instance/get) · [禅道二次开发手册，创建 Bug](https://www.zentao.net/book/api/post-bugs-2192.html?fullScreen=zentao) |

表 F-4　论文描述的方法、实现文档和随书算例分开核对

本书的 MCP 独立小例按 2025-06-18 版核对。对照 2025-11-25 的工具说明时，把两个版本处理错误的约定分开。再找 [RFC 9110 §15.3.3](https://www.rfc-editor.org/rfc/rfc9110.html#section-15.3.3)，看 202 Accepted 能证明哪一步。协议层能收到答复，仍要查目标端保存的对象和办理结果。

## F.5　开源工具与可核范围

| 读者要做什么 | 工具与固定输入 | 回书里做什么 |
| --- | --- | --- |
| 读图与查询 | [RDFLib](https://rdflib.readthedocs.io/) 7.6.0、graph 目录 | 第 12、14 章，比较三元组与每行结果 |
| 检查推理 | [OWL-RL](https://owl-rl.readthedocs.io/) 7.6.2 | 第 13 章，分开原图和推出的边 |
| 检查受检节点 | [pySHACL](https://github.com/RDFLib/pySHACL) 0.40.1 | 第 15 章，更改目标再读验证报告 |
| 取字和格位 | [Tesseract](https://tesseract-ocr.github.io/tessdoc/ImproveQuality.html) 5.5.5 与独立中文数据 | 第 19 章，核词框和整格 |
| 查接入顺序 | 第 31、32 章的公开产品文档与教学回执 | 按 2026 年 12 月核对的文档情形读，现场配置另查 |

表 F-5　复验时先核版本，再看实现差异

工具项目主页用于查找说明与源码，运行版本以[依赖清单](../../requirements.txt)与[实验记录](../../examples/results.json)为准。论文提供方法的根据，书里的小例不复现原论文的评测成绩。若查的是一条新业务规则，应回到本单位有权作出决定的人和当次材料。

[回到附录 E](E-实验环境与开源工程复现指南.md) · [后言](../99-后记.md)
