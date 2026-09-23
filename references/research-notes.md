# 本体驱动智能资料核查记录

> 首轮核查：2026-09-23。本文记录资料的用途与局限，供后续章节追溯；它本身不证明书稿中的案例或实验已经运行。

## 原始资料与项目实践

| 编号 | 资料 | 本阶段可用的依据 | 写作边界 |
| --- | --- | --- | --- |
| S01 | [Stanford, Ontology Development 101](https://protege.stanford.edu/publications/ontology_development/ontology101.pdf) | 先界定领域、用途、用户和能力问题；迭代建模；审视已有本体 | 是入门方法指南，工具与部分技术背景已有年代，不能用来说明 2026 年的产品能力 |
| S02 | [EDM Council, FIBO ONTOLOGY_GUIDE](https://github.com/edmcouncil/fibo/blob/master/ONTOLOGY_GUIDE.md) | 用例与能力问题约束本体元素和变更；术语定义与质量门 | FIBO 的规则属于该项目的工程实践，不是所有本体的强制标准 |
| S03 | [MIRO ontology reporting guidelines](https://github.com/owlcs/miro/blob/master/miro.md) | 报告范围、能力问题、测试、评估和使用实例 | 是报告规范的项目文本；后续引用具体条目时复核其版本与适用性 |
| S04 | [W3C OWL 2 Primer](https://www.w3.org/TR/owl2-primer/) | 逻辑表达与推理示例 | 定义能力不等于当前案例已运行推理器 |
| S05 | [W3C SHACL](https://www.w3.org/TR/shacl/) | 数据图约束与校验结果 | 校验结果本身不等于业务事实真实或动作获准 |
| S06 | [OpenSPG GitHub README](https://github.com/OpenSPG/openspg/blob/master/README.md) | 属性图结构与语义增强结合的项目路线 | 项目主张和功能需与代码、版本及运行证据分别核实 |
| S07 | [CQ4OE GitHub benchmark](https://github.com/oeg-upm/cq4oe-benchmark) | 研究者把能力问题映射到术语和公理，并保留标注与评审记录 | 作为较新的研究线索；本书不直接沿用其指标或宣称模型效果 |
| S08 | [W3C RDF 1.1 Concepts and Abstract Syntax](https://www.w3.org/TR/rdf-concepts/) | RDF 图、三元组和节点类型的规范定义 | RDF 图存在不等于图中每条关系都已有本体语义 |
| S09 | [W3C OWL 2 Document Overview](https://www.w3.org/TR/owl-overview/) | OWL 2 文档组成、语义和 RDF 映射入口 | 不把某种 OWL 表示方式说成所有知识图谱的唯一实现 |
| S10 | [bojieli/ai-agent-book](https://github.com/bojieli/ai-agent-book)及其[学习建议](https://github.com/bojieli/ai-agent-book/blob/main/docs/zh-CN/LEARNING.md) | 2026-09-23 再核对开源正文、章级实验入口，以及把正文与实验分开、按读者目标给出路径的组织方式；本书据此补一份独立的中文阅读与动手指南 | 只借鉴出版与教学组织；本书的能力问题、阅读路径、命令、输出和解释自行编写，不复制其正文、图或案例，且只维护中文 |
| S11 | [W3C RDF Schema 1.1](https://www.w3.org/TR/rdf-schema/) | `rdf:type`、`rdfs:subClassOf`、`rdfs:domain` 与 `rdfs:range` 的语义 | `domain/range` 的蕴含效果不等于表单或数据库式拒收校验 |
| S12 | [W3C SPARQL 1.1 Query Language](https://www.w3.org/TR/sparql11-query/) | RDF 图模式匹配；查询可有零、一或多个解，`ORDER BY` 只排序不消除候选 | 第 7 章的修订版重叠反事实是本书自造数据；查询结果的真实性还受数据、来源和推理配置影响 |
| S13 | [OBO Relations Ontology](https://github.com/oborel/obo-relations) | 展示关系本体有明确领域、定义和维护边界 | 其关系主要服务生物医学；本书不把“部件安装于设备”直接断言为它的某个关系 |
| S14 | [W3C Time Ontology in OWL](https://www.w3.org/TR/owl-time/) | 2026-09-23 复核页面仍标为 2022-11-15 候选推荐草案；可参考其时间点、区间与关系词汇 | 尚非最终推荐规范；第 5 章用 Python 日期区间演示两种时间提问，未导入或运行 OWL-Time，也不把本书的记录时间字段说成该本体自动提供的语义 |
| S15 | [W3C PROV-O](https://www.w3.org/TR/prov-o/) | 来源实体、活动和代理人概念 | 第 9 章只直接使用部分词汇描述合成来源和虚构审核；无真实身份、外部系统或整份公理导入 |
| S16 | [Martin Fowler, Bitemporal History](https://martinfowler.com/articles/bitemporal-history.html) | 区分实际历史与记录历史的工程视角，特别是迟到更正导致“当时所知”与“今天回看”不同 | 作者文章是设计参考；主案例快照没有双时间历史，第 5 章另写的两段记录史完全是作者假设，不可作为真实审计证据 |
| S17 | [W3C RDF 1.1 Turtle](https://www.w3.org/TR/turtle/) | 本书 `.ttl` 文件所用的稳定文本语法 | 只使用 RDF 1.1 语法；不声称采用 RDF 1.2 新构造 |
| S18 | [W3C OWL 2 Profiles](https://www.w3.org/TR/owl2-profiles/) | OWL-RL 的范围与基于规则的实现方向 | 本书只核对两个具体蕴含，不声称覆盖整个 OWL 2 语义 |
| S19 | [RDFLib 7.6.0](https://pypi.org/project/rdflib/) | RDF 解析、序列化及 SPARQL 的实验库 | 五题仅在固定 Python 与库版本的合成数据上运行 |
| S20 | [OWL-RL 7.6.2](https://pypi.org/project/owlrl/) | 前向展开实验库 | 推理输出可能随图、公理和库版本变化；不将输出当作事实真实性证明 |
| S21 | [pySHACL 0.40.1](https://pypi.org/project/pyshacl/) | SHACL Core 数据校验和验证报告的实验库 | 四个基础情形使用 `inference=none`；配置对照另以相同输入比较 `none` 与 `rdfs`，均不证明业务事实真实 |
| S22 | [W3C RDF 1.2 Concepts](https://www.w3.org/TR/rdf12-concepts/)、[RDF 1.2 Turtle](https://www.w3.org/TR/rdf12-turtle/)、[SPARQL 1.2 Query](https://www.w3.org/TR/sparql12-query/) 与 [SHACL 1.2 Core](https://www.w3.org/TR/shacl12-core/) | 2026-09-23 逐份核查第 2 章版本表：RDF 1.2 Concepts 为 2026-04-07 候选推荐快照；Turtle、SPARQL Query、SHACL Core 分别是 2026-09-14、09-21、09-18 的工作草案 | 同为 1.2 的文档成熟度不同；当前实验分别使用 RDF/Turtle/SPARQL 1.1、2017 年 SHACL 和 OWL 2 的已发布构造，不把 1.2 草案当成已实现能力 |
| S23 | [W3C OWL 2 Structural Specification](https://www.w3.org/TR/owl2-syntax/#Imports) | 核对本体 IRI、版本 IRI、`owl:imports` 的直接和传递导入语义，以及离线重定向的许可 | 第 8 章保留五文件源码拆分，另用三份原创本地文档和显式目录映射演示导入闭包；示例 IRI 无远端分发，未导入第三方本体 |
| S24 | [FIBO Ontology Guide](https://github.com/edmcouncil/fibo/blob/master/ONTOLOGY_GUIDE.md) | 用例与能力问题追踪、定义、模块和发布元数据的工程参考 | FIBO 对外部本体的取舍是其项目标准，不泛化为所有本体项目的要求 |
| S25 | [Ontology Development Kit](https://github.com/INCATools/ontology-development-kit) | 查看本体生命周期中的质量检查、发布和动态导入组织 | 仅作工程参考；本书没有安装或运行 ODK |
| S26 | [ROBOT extract](https://robot.obolibrary.org/extract) | 区分外部本体模块抽取方式和简单的本地文件拆分 | 没有在本案例运行 ROBOT，也没有宣称保留外部本体的全部蕴含 |
| S27 | [W3C PROV-O](https://www.w3.org/TR/prov-o/) | 区分来源实体、生成活动和代理人，思考事实来源记录的结构 | 第 9 章的 JSON 审核账本经本地脚本投影为引用部分 PROV-O 术语的旁路图；未完成第三方本体公理导入或 PROV 约束验证 |
| S28 | [W3C R2RML](https://www.w3.org/TR/r2rml/) | 关系数据库到 RDF 的定制映射标准；第 9 章据其逻辑表、主语映射和谓词—宾语映射概念对照代码 | 已运行从 CSV 重建的临时 SQLite 行到候选三元组的 Python 映射；未运行 R2RML 或连接外部业务数据库 |
| S29 | [W3C Model for Tabular Data and Metadata on the Web](https://www.w3.org/TR/tabular-data-model/) | 对源行位置及行级元数据的表达作规范对照 | 案例只用文件哈希与行号，未实现 CSVW 元数据格式 |
| S30 | [Microsoft GraphRAG v3.1.2 default dataflow](https://github.com/microsoft/graphrag/blob/v3.1.2/docs/index/default_dataflow.md) | 查阅开源图谱抽取中源文本单元与抽取对象的关联方式；2026-09-23 对照发布标签文本 | 仅作工程对照；未运行 GraphRAG，也不引用其效果数字 |
| S31 | [Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks](https://arxiv.org/abs/2005.11401) | 核对 RAG 原始研究中检索记忆与生成模型的组合 | 第 10 章只测检索片段选择与引用指针，没有复现论文训练、模型或生成结论 |
| S32 | [Microsoft GraphRAG v3.1.2 Query Engine](https://github.com/microsoft/graphrag/blob/v3.1.2/docs/query/overview.md) | 2026-09-23 对照本地、全局、DRIFT 和基础检索的不同问题类型 | GraphRAG 项目中的知识图谱不自动等于本书 RDF/OWL 本体；未运行其系统。已固定阅读版本，未来产品能力仍需按使用版本复核 |
| S33 | [Palantir Action types 概述](https://www.palantir.com/docs/foundry/action-types/overview) | 查看产品如何把可执行动作与业务对象组织在一起 | 产品机制不能直接归为 W3C OWL 推理或本书示例已实现能力 |
| S34 | [Palantir Action types 权限](https://www.palantir.com/docs/foundry/action-types/permissions/) 与 [Action log](https://www.palantir.com/docs/foundry/action-types/action-log) | 对照动作提交条件、对象权限和成功动作日志 | 其产品权限模型可能更新；本书只运行无真实认证的本地模拟 |
| S35 | [Microsoft Agent Governance Toolkit 的 action-bound approval 设计记录](https://github.com/microsoft/agent-governance-toolkit/blob/main/docs/adr/0030-action-bound-approval-protocol.md) | 审批绑定具体动作参数、时效和策略版本的工程参考 | 它是项目设计文件；本书 SHA-256 模拟没有身份认证、签名或并发事务 |
| S36 | [Apache Jena Fuseki](https://jena.apache.org/documentation/fuseki2/) 与 [TDB2](https://jena.apache.org/documentation/tdb2/) | 2026-09-23 对照 SPARQL 服务与持久 RDF 存储的候选能力 | 本书未部署，不能比较性能、权限配置或推理与校验行为 |
| S37 | [Neo4j 属性图概念](https://neo4j.com/docs/getting-started/appendix/graphdb-concepts/) | 2026-09-23 核查节点、定向关系、标签和属性的产品数据模型 | 不将属性图标签或边默认视为 OWL 公理或 SHACL 校验 |
| S38 | [Palantir Ontologies Overview](https://www.palantir.com/docs/foundry/ontologies/ontologies-overview) | 2026-09-23 核查该产品 Ontology 中对象、链接、动作等资源的官方定义；其共享本体示例还说明私有项目来源数据集不会因引用到共享项目就自动对另一组织可见 | 产品操作模型与 W3C RDF/OWL 并非同一概念集合；共享模型与共享数据要分别核对，且本书未接入实测 |
| S39 | [RDFLib 文档](https://rdflib.readthedocs.io/) | 核对本书所用库的解析、图和 SPARQL 能力 | 只对本地固定依赖与小样本实验负责，不延伸成平台级保证 |
| S40 | [W3C Data Quality Vocabulary](https://www.w3.org/TR/vocab-dqv/) | 用质量维度、指标与测量条件组织第 13 章的评估思路 | 页面状态是 W3C Working Group Note，不提供适用于所有业务的强制指标清单；本书未把质量表编码成 DQV 图 |
| S41 | [OBO Foundry 版本原则](https://obofoundry.org/principles/fp-004-versioning.html) | 核查正式版本、不可变发布物和可解析版本 IRI 的社区要求 | 这是 OBO 社区原则；本书示例 IRI 尚未发布，不能声称符合该原则 |
| S42 | [IAEA，Knowledge Management for Nuclear Industry Operating Organizations](https://www.iaea.org/publications/7515/knowledge-management-for-nuclear-industry-operating-organizations)，IAEA-TECDOC-1510（2006） | 核电运营组织知识管理的基本要素与实施问题 | 用于界定知识保存与组织责任的重要性；不提供本书教学模型在任何核设施的适用性证明 |
| S43 | [IAEA，Guide to Knowledge Management Strategies and Approaches in Nuclear Energy Organizations and Facilities](https://www.iaea.org/publications/14698/guide-to-knowledge-management-strategies-and-approaches-in-nuclear-energy-organizations-and-facilities)，NG-G-6.1（**2022 正式出版**） | 核查知识流失、战略知识管理和组织目标的背景 | 预印本索引标注 2021，正式出版页与建议引文标注 2022；书稿按正式出版页，且不从中推出具体系统设计 |
| S44 | [IAEA Nuclear Knowledge Portal](https://nkp.iaea.org/) | 核查 INIS 多语种词表用于核能文献主题描述和语义检索 | 词表不自动提供某核设施的设备、规程适用性或授权关系本体 |
| S45 | [Microsoft Graph 权限概览](https://learn.microsoft.com/en-us/graph/permissions-overview) | 核对委托访问、仅应用访问和资源权限的差别，作为办公迁移的一个产品例子 | 产品权限随接口与租户设置变化；未接入真实租户，更不代表其他办公产品相同 |
| S46 | [W3C RDF 1.2 Concepts](https://www.w3.org/TR/rdf12-concepts/) 与 [SPARQL 1.2 Query](https://www.w3.org/TR/sparql12-query/) | 2026-09-23 核对后记中规范演化的页面状态 | RDF 1.2 Concepts 页面标示候选推荐快照；本书实验不依赖新构造，发布前需复核状态 |
| S47 | [W3C SHACL 1.2 Core](https://www.w3.org/TR/shacl12-core/) | 2026-09-23 页面为 **2026-09-18 Working Draft**，用来区分最新草案与本书实验的基准 | 工作草案并非 Recommendation；本书形状实验依据 [2017 SHACL Recommendation](https://www.w3.org/TR/shacl/) 已有的构造，不声称支持 1.2 新特性 |
| S48 | [Python 3.12 `sqlite3` 文档](https://docs.python.org/3.12/library/sqlite3.html) | 核对内存数据库、参数占位符和行读取的标准库用法 | 示例只有两行合成快照，无真实数据库事务或同步证明 |
| S49 | [ALCE, Enabling Large Language Models to Generate Text with Citations](https://aclanthology.org/2023.emnlp-main.398/) | 将回答正确性与引用质量作为不同评估维度 | 论文任务与语料不是本书案例；第 10 章仅做原创引用指针检查，没有复现 ALCE 或生成结果 |
| S50 | [Correctness is not Faithfulness in RAG Attributions](https://arxiv.org/abs/2412.18004) | 区分引用内容能否支持声明与模型是否真正依赖该内容 | 本书没有运行生成模型或因果归因实验，不采用该研究的效果比例作为本书结论 |
| S51 | [ARES: An Automated Evaluation Framework for Retrieval-Augmented Generation Systems](https://aclanthology.org/2024.naacl-long.20/) | 对照上下文相关、答案忠于上下文、答案相关三种评估问题，以及人工标注校正的重要性 | 本书未运行 ARES；六个引用样例的人工判断没有独立标注者复核 |
| S52 | [Jena 推理支持](https://jena.apache.org/documentation/inference/) 与 [Jena SHACL](https://jena.apache.org/documentation/shacl/) | 2026-09-23 核对推理器需要选择和配置、Fuseki 的 SHACL 端点需显式配置 | 不能从部署 Fuseki/TDB2 推出本书 `owlrl` 与 `pyshacl` 的结果自动复现；写入是否受校验阻挡须查实际管线 |
| S53 | [OpenSPG 中文 README](https://github.com/OpenSPG/openspg/blob/master/README_cn.md) | 2026-09-23 核对其属性图语义增强定位，以及 Schema、构建与规则推理组件的项目说明 | README 是项目声明；未运行该框架，不能宣称 OWL-RL、SHACL、撤回或权限契约已经等价实现 |
| S54 | [Fuseki Main 数据访问控制](https://jena.apache.org/documentation/fuseki2/fuseki-data-access-control) | 2026-09-23 核对服务器、数据集、端点和图级 ACL 的官方说明；文档限定图级控制目前只适用于只读数据集 | 不从图端点权限推断文档库的访问权；真实用户、更新接口和来源可见性仍需端到端测试 |
| S55 | [IAEA，Information Technology for Nuclear Power Plant Configuration Management](https://www.iaea.org/publications/8438/information-technology-for-nuclear-power-plant-configuration-management)，IAEA-TECDOC-1651（2010） | 区分组织知识管理与配置管理；核对其资料保存、检索和软件支持范围 | 第 15 章据此提出记录资料修订版与配置基线的设计问题；本书没有验证任何设施的配置或文件适用性 |
| S56 | [IAEA，A Taxonomy for the Decommissioning of Nuclear Facilities](https://www.iaea.org/publications/15456/a-taxonomy-for-the-decommissioning-of-nuclear-facilities)，[附录案例原文](https://www-pub.iaea.org/MTCD/Publications/PDF/TE-2029web.pdf)，IAEA-TECDOC-2029（2023） | INIS 文献与退役分类的术语匹配案例明确记录了“词面相同、概念不同”和专家复核的必要性；报告也区分分类体系与按具体需要建立的本体 | 研究对象是退役知识组织，不是具体在役设施适用性或操作授权；本书只借其术语映射反例 |
| S57 | [Microsoft Graph 权限概览](https://learn.microsoft.com/en-us/graph/permissions-overview) | 2026-09-23 再核对委托权限受用户可见范围约束，而应用权限以应用身份运行，且某些资源/API有额外范围或角色条件 | 不能把后台应用读到的数据直接展示给当前提问者；未测试任何租户，也不推断其他办公平台的权限机制 |
| S58 | [腾讯会议：智能录制全新升级](https://meeting.tencent.com/news/lzgb20260315.html)（2026-03-16） | 官方产品说明举例：纪要时间戳可返回录制片段，启发本书把候选决定与可回看的上下文关联 | 是产品说明，未独立实测；时间戳不证明发言归属、决定确认或任务授权，功能也可能变化 |
| S59 | [4Minitz GitHub 仓库](https://github.com/4minitz/4minitz) | 开源会议纪要工具 README 把议程、纪要、行动项和未完成事项分开列出，可作为第 15 章对象划分的工程对照 | 仅检查项目说明，未运行或审计其身份、权限、数据模型和同步行为；不作为本书迁移效果证据 |
| S60 | [BYOKG-RAG，EMNLP 2025](https://aclanthology.org/2025.emnlp-main.1417/) 与[作者开源工具库](https://github.com/awslabs/graphrag-toolkit) | 原论文将实体链接错误列为图问答检索的一项挑战，启发第 10 章检查片段实体 ID 错标 | 本书只对九段自写片段做内存反事实，未运行 BYOKG-RAG 或复现论文实验与效果 |
| S61 | [EKRAG，KnowledgeNLP 2025](https://aclanthology.org/2025.knowledgenlp-1.13/) | 企业文档问答研究把检索策略与生成答案的正确性、相关性、忠实性分别评价 | 其文档和判据不同于本书案例；本书没有运行生成模型或该基准 |
| S62 | [GraphRAG-Bench 官方 GitHub 仓库](https://github.com/GraphRAG-Bench/GraphRAG-Benchmark) | 对照建图、检索与生成等环节的分层评价以及不同任务类型 | 项目说明和排行榜不是本书方法的性能证据；未下载数据或运行其框架 |
| S63 | [W3C PROV-O Recommendation](https://www.w3.org/TR/prov-o/) | 2026-09-23 核对 `Entity`、`Activity`、`Agent`、`used`、`wasAssociatedWith`、`wasGeneratedBy`、`wasDerivedFrom` 与 `wasInvalidatedBy` 的方向及含义 | 第 9 章只将本书合成审核账本投影到这些术语；“曾从来源派生”不等于候选为真，“发布失效”不等于设备真实状态变更 |
| S64 | [W3C RDF 1.1 Semantics：Reification](https://www.w3.org/TR/rdf11-mt/#reification) | 核对 `rdf:Statement`、`rdf:subject`、`rdf:predicate`、`rdf:object` 描述三元组而不蕴含该三元组本身 | 来源图可保留 `CL-004` 错误候选而不把它加入领域事实图；脚本检查十一条候选业务三元组均未被直接断言 |
| S65 | [W3C PROV 命名空间说明](https://www.w3.org/ns/prov)与[W3C/ns 官方 GitHub 源文件](https://github.com/w3c/ns/blob/main/prov-o.ttl) | 核对 `http://www.w3.org/ns/prov#` 词汇 IRI 与官方 Turtle 发布物的存在 | 本书没有复制该源文件或运行 `owl:imports`，仅在原创示例中引用选定术语 IRI |
| S66 | [W3C RDF 1.1 Concepts：Datasets](https://www.w3.org/TR/rdf-concepts/#section-dataset) 与 [SPARQL 1.1 Query：Querying the Dataset](https://www.w3.org/TR/sparql11-query/#queryDataset) | 核对默认图/命名图的结构与 `GRAPH` 固定图名、变量图名的查询范围；第 12 章用旧与当前审核快照复现实验 | 标准定义数据组织和查询行为，不为图名赋予权限；本书未运行联网 RDF 服务或跨用户授权 |
| S67 | [Apache Jena Fuseki Main 数据访问控制](https://jena.apache.org/documentation/fuseki2/fuseki-data-access-control)与[服务配置](https://jena.apache.org/documentation/fuseki2/fuseki-configuration.html) | 核对服务器、数据集、端点及图级 ACL 的产品机制，图级控制目前限只读数据集，默认图也可由服务配置改变 | 第 12 章只作架构对照；未部署 Fuseki、设置 ACL 或证明文档库的访问权 |
| S68 | [W3C RDF 1.2 Concepts](https://www.w3.org/TR/rdf12-concepts/)与[RDF 1.2 Turtle](https://www.w3.org/TR/rdf12-turtle/) | 2026-09-23 复核：前者为候选推荐快照，明确三元组项和 `rdf:reifies` 可描述未断言命题；后者 2026-09-14 仍是工作草案 | 第 9 章仅解释与 RDF 1.1 重述的关系，没有运行 1.2 语法；未来迁移需实测解析、查询与旧数据 |
| S69 | [Palantir Object Permissioning Overview](https://www.palantir.com/docs/foundry/object-permissioning/overview) | 对照产品文档中本体模式资源与实际对象、链接的权限层次 | 它是产品机制，不等于 W3C RDF/OWL 自带权限；本书没有接入或验收产品 |
| S70 | [W3C rdf-concepts GitHub 仓库](https://github.com/w3c/rdf-concepts) | 查阅 RDF 1.2 草案维护与公开议题的来源，提醒标准细节仍在讨论 | GitHub 讨论是修订线索；技术断言以 S68 的最新已发布规范文本为准 |
| S71 | [Microsoft GraphRAG v3.1.2：Bring Your Own Graph](https://github.com/microsoft/graphrag/blob/v3.1.2/docs/index/byog.md) 与 [Query Engine](https://github.com/microsoft/graphrag/blob/v3.1.2/docs/query/overview.md) | 2026-09-23 核查现有图接入所需的实体、关系、可选文本单元、社区报告工作流，以及 Local／DRIFT／Basic 查询所需的文本单元和嵌入；[项目发布页](https://github.com/microsoft/graphrag/releases)当日以 v3.1.2 为最新发布标签 | 第 10 章的 RDF/OWL 到索引表映射只是本书设计草案；未生成 Parquet、运行 GraphRAG 或验证权限、撤回及效果。标签便于回查此处论断，不代表所有部署版本都一样 |
| S72 | [Ollama 本地聊天 API](https://docs.ollama.com/api/chat)、[结构化输出](https://docs.ollama.com/capabilities/structured-outputs)、[模型清单](https://docs.ollama.com/api/tags)与[安装入门](https://docs.ollama.com/quickstart) | 2026-09-23 核对本地 `/api/chat` 的 `stream=false`、JSON Schema `format`、返回内容和 token／耗时字段，以及 `/api/tags` 的模型 digest | 第 10 章只准备并校验十条提示计划；当前主机无 Ollama 命令或本地服务，尚未运行真实模型，API 文档及模型版本发布前需复核 |
| S73 | [Keet 与 Khan：能力问题类型研究](https://arxiv.org/html/2412.13688v1) | 2026-09-23 核对能力问题有范围界定、内容验证和关系分析等不同目的，可涉及术语层或实例层；第 3 章因此明确五题的实例答案目标与额外的 MQ-01 模型目标 | 第 3、13 章只借问题目的区分审查原创案例；不复制论文题库，不声称五题覆盖其全部类型或运行论文评估 |
| S74 | [Lippolis 等：能力问题核验困难预印本](https://arxiv.org/html/2606.24619v1) | 2026-09-23 核对自然语言能力问题的歧义与复杂性会影响人判断“本体是否建模了问题”的研究背景；提醒第 3 章先澄清“资产”“当前”“适用”的范围 | 这是 2026 年预印本，实验对象和工具均不同于本书；不把其参与者结果当作本书用户测试 |
| S75 | [OOPS! 官方 GitHub 仓库](https://github.com/oeg-upm/OOPS) | 核对该项目把自身定位为 RDF/OWL 本体陷阱扫描器，示例报告包含“缺少互斥声明”等提示 | 本书未安装或运行 OOPS!；扫描提示不自动证明某一领域术语应互斥，更不能证明五题回答或来源真实 |
| S76 | [W3C SHACL Recommendation](https://www.w3.org/TR/shacl/) | 2026-09-23 复核 Core 约束与第 5—6 节的 SHACL-SPARQL 扩展是不同能力；本书目前的形状只作逐记录检查 | 新增的修订版重叠检查是独立 SPARQL SELECT，不是 SHACL-SPARQL 约束或已部署的发布门禁 |
| S77 | [W3C SPARQL 1.1 Query Language](https://www.w3.org/TR/sparql11-query/) | 2026-09-23 核对 `OPTIONAL`、`BOUND`、`FILTER` 与比较操作的查询写法，用于半开日期区间的独立审计查询 | 规范的运算符表不能被本书解读成任意引擎对 `xsd:date` 均有同样比较行为；当前结果只在锁定的 RDFLib 7.6.0 上与 Python 日期计算交叉核对 |
| S78 | [Microsoft Agent Governance Toolkit 的动作绑定审批 ADR](https://github.com/microsoft/agent-governance-toolkit/blob/main/docs/adr/0030-action-bound-approval-protocol.md)与[Palantir Action 权限说明](https://www.palantir.com/docs/foundry/action-types/permissions) | 2026-09-23 复核：前者把审批绑定到具体请求，并要求执行点重新检查授权；后者区分动作可见、编辑和提交条件。第 11 章据此追问“摘要没变而当前资料变了”时怎么办 | ADR 是项目设计记录，Palantir 文档只描述其产品；二者都不替本书证明跨记录规程唯一、真实身份认证或生产审批。候选重查规则由本书合成案例单独定义并测试 |
| S79 | [XTDB 官方时间模型](https://docs.xtdb.com/about/time-in-xtdb.html)与[XTDB GitHub 仓库](https://github.com/xtdb/xtdb) | 2026-09-23 核对产品明确分开由数据库维护的系统时间和由业务确定的有效时间，并可查询两种历史；作为第 5 章“两个日期参数”的工程对照 | 本书没有安装或运行 XTDB；教学 `recorded_from` 等字段由作者手写，不能等同数据库维护的事务时间、不可变日志或权限完备的审计记录 |
| S80 | [W3C RDF Schema 1.1](https://www.w3.org/TR/rdf-schema/#ch_range)、[W3C SHACL Core](https://www.w3.org/TR/shacl/#ClassConstraintComponent)与[pySHACL 项目说明](https://github.com/RDFLib/pySHACL) | 2026-09-23 复核 `rdfs:range` 的类型蕴含、`sh:class` 的类型约束及工具的 `inference` 参数；同一错误工单的本地对照结果存于[配置报告](../examples/ontology/validation-mode-results.json) | 这是固定本体、样本、形状及 pySHACL 0.40.1 的配置敏感性演示；推理后符合形状不等于工单真的指向设备，也不代表其他处理器和形状行为相同 |
| S81 | [W3C OWL 2 Primer：个体相等性](https://www.w3.org/TR/owl2-primer/)与[OWL 2 Profiles：OWL-RL 相等规则](https://www.w3.org/TR/owl2-profiles/) | 2026-09-23 复核不同名称不默认指向不同个体；`owl:sameAs` 使相等个体的信息相互适用，OWL-RL 给出对三元组主语、谓词、宾语的替换规则 | 第 9 章只在三张独立的合成内存图上比较固定对象关系；错误链接造成查询污染，但未声明 `owl:differentFrom` 或互斥公理，不能称为已检测出逻辑矛盾 |
| S82 | [Knowledge Graphs：身份与链接预测](https://kgbook.org/) | 身份章节区分持久标识与外部身份链接；链接预测章节区分相似性线索、候选和置信身份链接，帮助设计第 9 章的同名反例 | 书中讨论一般知识图谱方法，本书没有运行实体链接模型；合成 JSON 的审核决定不由该书或程序自动证明 |
| S83 | [OpenRefine：Reconciling 官方手册](https://openrefine.org/docs/manual/reconciling) | 2026-09-23 核对候选、分数、判断状态和匹配动作分开的对账工作流；手册提醒直接用标识符也可能发生误匹配 | 本书没有安装或运行 OpenRefine，不以其分数阈值认定设备同一，也不把手册当成企业审核制度 |
| S84 | [BIPM：《国际单位制手册》](https://www.bipm.org/en/publications/si-brochure) | 2026-09-23 核对官方页面已更新 2026 年版；SI 前缀 `M=10⁶`、`k=10³`，因此压力示例 `2.5 MPa = 2500 kPa = 2 500 000 Pa` | 这只证明单位换算关系，不证明教学读数来自真实仪表、设计压力与出口表压是同一业务属性，或同值记录出自同一次观测 |
| S85 | [QUDT 官方概览](https://qudt.org/pages/QUDToverviewPage.html)与[qudt-public-repo](https://github.com/qudt/qudt-public-repo) | 2026-09-23 核查其数量、量种、单位与数量值的词汇组织，作为第 4 章物理量建模可复用候选 | 本书只链接并归纳，不下载、复制、导入 QUDT 文件，也未证明现有主案例与其类或单位 IRI 兼容；实际复用须固定版本并核对许可与具体词义 |
| S86 | [W3C SOSA/SSN 2017 推荐规范](https://www.w3.org/TR/vocab-ssn/)与[2023 Edition 工作草案](https://www.w3.org/TR/vocab-ssn-2023/) | 2026-09-23 实时核对：2017 推荐规范区分观测、被观测对象、属性、结果和时间；2023 Edition 页面当日标为 Working Draft，最新 Recommendation 仍指向 2017 版 | 第 4 章只借其观测上下文作设计对照，没有在本地导入或运行 SOSA/SSN；不把 2026 年工作草案说成已生效推荐规范 |
| S87 | [W3C OWL 2 结构规范：本体与版本 IRI、导入](https://www.w3.org/TR/owl2-syntax/#Ontology_IRI_and_Version_IRI) | 2026-09-23 复核：同一对本体 IRI／版本 IRI 不应标识不同本体，但规范无全网强制机制；离线目录可把导入 IRI 重定向到本地文档，导入闭包不得不审查地混入同一系列的不同版本 | 第 8 章的摘要锁定是本书额外工程检查，并非 OWL 要求的签名或来源证明；反例只改本地原创文件，不说明真实发布源已漂移 |
| S88 | [ODK 官方文档](https://incatools.github.io/ontology-development-kit/)与[GitHub 仓库](https://github.com/INCATools/ontology-development-kit) | 2026-09-23 核对项目将动态导入、质量控制和发布组织为生命周期工作流；版本与导入需要工程化管理 | 本书没有安装或运行 ODK，不把本地摘要检查说成 ODK 自带保证，也不借其发布流程证明自己的本体兼容性 |
| S89 | [Hogan 等：《Knowledge Graphs》在线版](https://kgbook.org/) | 2026-09-23 对照其序言：全书用贯穿案例和图示帮助新读者理解复杂机制；启发本书把第 14 章长段落改为沿来源、查询、片段、提案和结果反查的表，后续绘制原创案例图 | 借鉴的是教学组织，不转用该书受版权保护的文字、图或案例；本书表格与合成故事独立创作 |
| S90 | [Azure AI Search：Document-level access control](https://learn.microsoft.com/en-us/azure/search/search-document-level-access-overview) | 2026-09-23 核对文档级过滤需在索引与查询中带权限信息，切片索引需投影来源权限元数据；官方区分字符串安全过滤与处于预览期的原生身份权限方案 | 只作当前产品机制与设计问题对照；本书未运行 Azure、未使用 Entra 身份，也不把预览能力说成稳定通用规范 |
| S91 | [Onyx 搜索流水线源码](https://github.com/onyx-dot-app/onyx/blob/main/backend/onyx/context/search/pipeline.py) | 2026-09-23 阅读 `_build_index_filters`：项目将用户 ACL 列入搜索过滤条件，并检查用户指定文档集的可见性 | `main` 源码会变化；未部署或运行 Onyx，也不能从片段代码推断其所有检索路径、缓存和撤权行为都已验证 |
| S92 | [OWLunit 项目与测试类型说明](https://github.com/luigi-asprino/owl-unit) | 2026-09-23 核对该开源项目把能力问题验证、蕴含验证和错误激发测试分别列出；CQ 测试可核查查询 IRI 与给定数据上的预期答案 | 本书未安装或运行 OWLunit；第 7 章使用原创脚本做更小的本地反事实，不把工具说明当成自身测试结果 |
| S93 | [OBO Foundry 文本定义原则](https://obofoundry.org/principles/fp-006-textual-definitions.html) | 2026-09-23 核对其社区原则：文本定义与逻辑定义应尽量一致，并把边界例子、编辑说明与核心定义分开；第 13 章据此追问 `ApprovedRevision` 的“已批准”由哪层实现 | OBO 原则面向其社区本体且规定英文定义；本书中文 `skos:definition` 并未按 OBO 格式或审核流程认证，不能从 26/26 覆盖推出语义吻合 |
| S94 | [W3C SHACL Recommendation：class-based targets](https://www.w3.org/TR/shacl/#targetClass) | 2026-09-23 复核 `sh:targetClass` 以数据图中属于目标类的节点构成焦点；第 13 章删除显式 `ApprovedRevision` 类型后，当前形状漏检的机制据此解释 | 本地结果只针对 `inference="none"`、本书当前形状和 pySHACL 0.40.1；规范不替作者定义 `approved` 状态、真实审批或源数据完整性 |
| S95 | [Palantir Action submission criteria](https://www.palantir.com/docs/foundry/action-types/submission-criteria) | 2026-09-23 核对：产品文档以飞机当时的运行状态为例，说明动作提交时会评价对象及用户条件；促使第 11 章另检验执行前来源声明的当前审核状态 | 是该产品的配置机制，不等于本书 Python 模拟已具备事务、权威数据读取或真实身份；本书 `CL-003` 撤回规则由合成审核账本定义 |
| S96 | [AWS Builders' Library：Making retries safe with idempotent APIs](https://aws.amazon.com/builders-library/making-retries-safe-with-idempotent-APIs/) | 2026-09-23 核对同一请求标识符的语义等价重试、迟到请求和“同键不同意图”问题；第 11 章据此更明确地区分历史回执与当前业务依据 | AWS 文章讲分布式 API 设计，不证明本书内存字典具有持久化、外部副作用去重或端到端恰好一次语义 |
| S97 | [IAEA-TECDOC-1651 原文第 2 节](https://www-pub.iaea.org/MTCD/Publications/PDF/te_1651_web.pdf) | 2026-09-23 核对其配置管理说明分别讨论设计要求、物理设施与设施配置文件信息，以及这些要素需要相互一致；第 15 章据此拆开三类来源与声明 | 报告没有发布本书的本体类、字段或迁移验收表；三列表是作者面向只读教学试点的设计转译，尚无目标设施核验 |
| S98 | [4Minitz 开源用户手册](https://github.com/4minitz/4minitz/blob/develop/doc/user/usermanual.md) | 2026-09-23 核对其信息项与行动项、定稿后向填写的责任人发送行动项邮件、版本历史和会议系列角色说明；第 15 章借此把“纪要定稿”也列为可能有外部影响的动作 | 仅读到项目手册，未部署或测试邮件发送、权限和失败路径；不能推断收件人接受任务，更不能把其机制套到其他办公平台 |
| S99 | [Microsoft Agent Governance Toolkit 的动作绑定审批 ADR](https://github.com/microsoft/agent-governance-toolkit/blob/main/docs/adr/0030-action-bound-approval-protocol.md) | 2026-09-23 再核对其 `ActionBinding` 由操作、目标、参数等构成，并要求执行点重算摘要；据此反查本书 `proposal.json`、`simulate.py` 与 `run_pipeline.py`，确认 `K03` 只用于可读片段选择，不在本书动作摘要内 | ADR 是外部项目的协议设计，不能为本书补出未实现的文本版本绑定；“片段变化不会触发本模拟器重新审批”是对本书代码字段与调用路径的判断，不是该 ADR 对所有系统的结论 |
| S100 | [Hogan 等：《Knowledge Graphs》在线版](https://kgbook.org/)与[Palantir Ontologies Overview](https://www.palantir.com/docs/foundry/ontologies/ontologies-overview) | 2026-09-23 复核：前者把知识图谱描述为可叠加模式、身份、上下文、本体或规则的数据图；后者在具体产品的 Ontology 资源中列出对象、链接和动作类型。第 1 章据此拒绝“知识图谱恒为静态、本体恒含执行”的固定包含关系 | 学术书与产品文档谈的是不同层次；这项比较不证明任何知识图谱都有规则，也不证明 OWL 本体自带动作服务。本书未复制其图示或产品样例 |
| S101 | [Alharbi 等：能力问题生成方法对照，2026 年修订版](https://arxiv.org/abs/2507.02989) | 2026-09-23 核对作者在文化遗产需求上比较人工、模式和大模型起草的问句，并报告大模型可用于初始征集，但受模型影响、通常还要修订；页面标明修订版获 ESWC 2026 接收 | 研究场景并非本书检修案例；不借其结果宣称某模型已为本书生成或验证 CQ，也不外推接受度与成本数字 |
| S102 | [CQ4OE 开源基准](https://github.com/oeg-upm/cq4oe-benchmark) | 2026-09-23 核对项目把 CQ 到类/属性预测与 CQ 到整套 OWL 本体生成分为两个任务，发布带问句—术语/公理对应关系的人工审查数据；第 3 章借此区分产物层次 | 这是研究基准及其当前仓库，不是通用本体工程标准；本书未运行它的模型、复核其全部标注或将评分用作案例质量结论 |
| S103 | [Lippolis 等：大模型辅助本体评估研究](https://arxiv.org/html/2507.14552)与[OE-Assist 项目仓库](https://github.com/dersuchendee/OE-Assist) | 2026-09-23 核对论文方法、19 位知识工程人员的辅助核验结果与讨论：错误建议会降低该实验中的人工准确性，正确建议有帮助，但整体准确率未有统计显著净提升；第 13 章据此设计逐项证据审查 | 研究的本体、模型与参与者不是本书案例；本书没有运行 OE-Assist 或任何模型评估。逐项反证步骤是作者的教学设计，不是论文原有协议或在本书上验证过的效果 |
| S104 | [W3C 多元关系工作组说明](https://www.w3.org/TR/swbp-n-aryRelations/) | 2026-09-23 核对其“关系有附加属性时引入关系实例”的模式，以及它将这种关系实例与描述 RDF 陈述的 `rdf:Statement` 区分；第 8 章据此设计设备与日期必须配对的原创反例 | 2006 年 Working Group Note 为信息性资料，并非 W3C Recommendation；文中医疗和购物例子没有转用，本书 `pat:` 扩展也未进入主案例或经领域审定 |
| S105 | [MovieLabs OMC 关系与 Context 技术说明](https://github.com/MovieLabs/OMC/blob/main/OMC-JSON/Docs/Tech-Notes/RelationshipContext.md) | 2026-09-23 核对该开源项目以 Context 承载关系发生的业务情境，作为第 8 章的跨领域工程对照 | 该项目服务影视生产，`main` 文档可能变；本书没有复制、导入其模式，也未用其术语确定检修规程的真实生效规则 |
| S106 | [W3C OWL 2 Primer：Class Disjointness](https://www.w3.org/TR/owl2-primer/#Class_Disjointness)与[OWL 2 Profiles：规则 `cax-dw`](https://www.w3.org/TR/owl2-profiles/#Reasoning_in_OWL_2_RL_and_RDF_Graphs) | 2026-09-23 核对：互斥类需要明确声明；若同一个体属于两类，OWL 2 RL 规则给出逻辑冲突。第 7 章用本书的错误目标和临时公理做四组对照 | 规范说明逻辑条件，不证明 `Component` 与 `Equipment` 在真实业务中必须互斥；本书不将该公理写入主本体 |
| S107 | [RDFLib/OWL-RL 项目源码](https://github.com/RDFLib/OWL-RL/blob/master/owlrl/OWLRL.py)与[错误消息处理源码](https://github.com/RDFLib/OWL-RL/blob/master/owlrl/Closure.py) | 对照本地固定的 OWL-RL 7.6.2 安装源码：`cax-dw` 调用 `add_error`，闭包把诊断写成图中的实现特定错误节点；本地四组实验只在“错误目标＋临时互斥公理”得到一条指向 `CMP-17` 的诊断 | GitHub `master` 会变；本书的具体输出以锁定依赖和本地运行记录为准。诊断数为零不等于完成全部一致性检查，脚本退出码也不是业务验收 |
| S108 | [W3C Organization Ontology](https://www.w3.org/TR/vocab-org/) | 2026-09-23 核对其组织关系中直接 `org:memberOf` 与可附任期等限定信息的 `org:Membership`，以及独立于任职者存在的 `org:Post` 和角色 `org:Role`；第 4 章据此校对人员、岗位、任职关系的概念区别 | 该推荐规范处理组织结构和成员关系，不定义本书的工单分配、改派事件或企业审批权限；本书未导入 ORG 词汇或运行其公理 |
| S109 | [Guarino 与 Welty：《An Overview of OntoClean》](https://www.loa.istc.cnr.it/wp-content/uploads/2020/03/OverviewOntoClean-compresso.pdf) | 2026-09-23 核对其反刚性角色与身份标准的分析；第 4 章借“人可能不再承担某职责而身份不变”检查错误分类 | 论文的元属性分析不是“所有角色必须建独立节点”的 RDF/OWL 语法规则；本书没有对全套类层级执行 OntoClean 审计 |
| S110 | [W3C OWL 2 Primer](https://www.w3.org/TR/owl2-primer/)与[RDF Schema 1.1](https://www.w3.org/TR/rdf-schema/) | 2026-09-23 核对：`owl:equivalentClass` 要求两类实例相同，相当于双向子类；`rdfs:subClassOf` 只把子类实例推为父类实例。第 8 章据此比较无映射、单向子类与等价的固定反例 | 规范给出逻辑语义，不判断 `MaintenanceEvent` 与 PROV 词汇在真实领域是否匹配；本书的结果来自独立内存图与固定 OWL-RL 实现 |
| S111 | [W3C PROV-O：`prov:Activity`](https://www.w3.org/TR/prov-o/) | 2026-09-23 核对其正式定义：在一段时间内作用于实体或与实体一起发生的活动，可包含使用、处理、变更、生成等；第 8 章据此修正原来过窄的信息处理解释 | `prov:Activity` 不只指来源审核；物理检修也可能符合其广义定义。但此点不自动批准本地类的子类或等价映射，第 9 章只在来源旁路图直接使用少量 PROV-O IRI |
| S112 | [PROV-to-BFO 开源映射项目](https://github.com/BFO-Mappings/PROV-to-BFO)与[Mee Foundation 的 PROV-O 对齐说明](https://github.com/MeeFoundation/tpod-ontologies) | 2026-09-23 查看项目原文：前者区分 subsumption 与 equivalence，使用独立映射文件和理由注释；后者明确选较窄的 `rdfs:subClassOf` 对齐 `prov:Agent`，而非等价声明。第 8 章将其作为映射强度的工程对照 | 两个仓库各有自己的领域和假设，`main` 内容会变；没有复制其图或公理，也不能由它们推出本书检修类应如何映射 |
| S113 | [W3C SPARQL 1.1 Query](https://www.w3.org/TR/sparql11-query/)与[SPARQL 1.1 Entailment Regimes](https://www.w3.org/TR/sparql11-entailment/) | 2026-09-23 核对：基础图模式按简单蕴含的子图匹配定义，扩展的蕴含机制可改变可得答案。第 2、7 章据此明确区分“先将推导三元组物化到被查询图”与“配置查询处理器采用特定蕴含机制” | 本书只运行前一种本地流程，未配置或测试 SPARQL 端点的 OWL 蕴含机制；资产查询的具体输出来自固定 RDFLib/OWL-RL 实验，不由规范直接保证 |
| S114 | [BrickSchema 的 `brick-owl-dl` 开源原型](https://github.com/BrickSchema/brick-owl-dl) | 2026-09-23 查看原仓库 README：示例先在 RDFLib 图上运行 OWL-RL `DeductiveClosure.expand`，再以 `G.query` 查询扩展图，并提及可导出供不支持推理的查询器使用 | 原型年代、领域与公理不同，只作为实现顺序的工程对照；本书没有复制其模型或断言，示例结果由自己的合成数据与锁定依赖验证 |
| S115 | [W3C SHACL：Validation](https://www.w3.org/TR/shacl/#validation)、[Apache Jena SHACL 文档](https://jena.apache.org/documentation/shacl/)与[Jena 内存事务文档](https://jena.apache.org/documentation/rdf/datasets.html) | 2026-09-23 核对：SHACL 定义数据图对形状图的校验与报告；Fuseki 的 SHACL 端点需要显式配置，文档示例先上传再请求报告；同页另描述 Java API 的提交前校验示例。第 12 章据此区分“能校验”与“写入必经门禁”，并用本书合成样本复现两种调用时序 | Jena 页面指向 `Shacl02_validateTransaction` 的源码链接本次返回 404，故只引用官方页面的描述，未检查该示例的具体实现；事务文档描述另一种内存数据集能力。本书未运行 Jena、事务或并发测试，也不由规范推断产品默认拦截写入 |
| S116 | [OpenSPG KAG 原仓库中文说明](https://github.com/OpenSPG/KAG/blob/master/README_cn.md) | 2026-09-23 查看项目方对知识与 Chunk 互索引、Schema 约束构建、符号规则与文本检索混合求解的描述；第 10 章将其与 Microsoft GraphRAG 的具体索引机制并列为不同设计路线 | README 的“优于 SOTA”“降低噪声”等效果是项目方主张，本书未运行 KAG、下载其基准或复现比较；只引用组件和设计方向，`master` 后续会变 |

## 中文实践讨论

| 编号 | 资料 | 启发 | 核查状态 |
| --- | --- | --- | --- |
| C01 | [知乎：知识图谱建模实践与语义解耦](https://zhuanlan.zhihu.com/p/679864565) | 提醒讨论“属性还是关系”“概念与实例如何区分”等实际建模分歧 | 此前只见搜索结果；2026-09-23 已读到原文，进一步用于 C31 的数量值选题。作者经验只作选题线索，技术事实回到原项目和规范核验 |
| C02 | [公众号讨论：从补知识到沉淀能力](https://mp.weixin.qq.com/s/9BHRPviU7R3Th5A7tesKIQ) | 提醒从企业实际问题和持续维护出发 | 原公众号页在本轮未稳定打开；只作讨论线索，不引用未核实的具体结论 |
| C03 | [知乎：本体与企业 Agent 协同](https://zhuanlan.zhihu.com/p/2040838480280999305) | 反映中文讨论中把语义、规则、动作放在一起的产品叙事 | 属作者观点，不能据此断定 OWL、知识图谱、工作流和权限体系是同一机制 |
| C04 | [知乎：详细的知识图谱构建流程](https://zhuanlan.zhihu.com/p/44123660) | 对照中文工程实践中“梳理业务、编辑本体、消歧归一”的写法，提醒第 8—9 章重视真实数据责任 | 可读的作者实践文章；只作讨论线索，技术机制以规范和实验核对 |
| C05 | 微信公众号“本体复用/模块化”及“本体推理/大模型”相关检索 | 继续寻找中文实践中可反驳的建模取舍，而非只看工具或营销叙事 | 截至 2026-09-23，定向搜索仍未找到可稳定打开、可核对原文且切题的文章；不以搜索摘要承载技术结论 |
| C06 | [知乎：详细的知识图谱构建流程](https://zhuanlan.zhihu.com/p/44123660) | 第 9 章参考其中对实体消歧和归一化困难的实践讨论 | 作者经验用于提问；具体身份判断和技术机制回到本书案例、规范与审核证据 |
| C07 | [知乎：本体作为工业 Agent 的“语义罗盘”](https://zhuanlan.zhihu.com/p/2075285374008669029) | 第 10 章核查中文实践文章中的评测口径 | 文中若干百分比明示为 PoC 验收目标而非实测；本书不把目标改写成效果证据 |
| C08 | [知乎：本体论 vs 语义层](https://zhuanlan.zhihu.com/p/2043381232004814555) | 提醒第 11—12 章区分标准语义模型与产品型企业操作模型 | 作者的产品比较是讨论线索；以 W3C 规范及各产品原始文档核对具体机制 |
| C09 | [知乎：元数据治理实战](https://zhuanlan.zhihu.com/p/2052327576211927420) | 提醒第 13 章加入“陌生读者能否仅凭模型理解业务”的人工评估视角 | 作者经验不是本书已完成的用户测试；书中术语目前仍待业务专家审校 |
| C10 | [知乎：WorkBuddy 与企业微信场景讨论](https://zhuanlan.zhihu.com/p/2075645171220403105) | 2026-09-23 重读原文：它把“提取待办、负责人和截止时间”与后续“同步给负责人”写为先后请求，促使第 15 章拆开信息抽取与会触达他人的动作 | 是产品场景叙述，未给出决定确认、责任人接受、权限继承或失败回执的可复核机制，不作为本书迁移可行性证据 |
| C11 | 知乎、微信公众号“核电知识管理／会议纪要权限”相关检索 | 寻找中文语境里的数据责任、版本和权限反例 | 本轮没有获得切题且可稳定核验的公众号原文；核电背景改以 IAEA 正式出版物为依据 |
| C12 | [知乎：企业本体大模型——什么是本体推理](https://zhuanlan.zhihu.com/p/2050618010667325350) | 文章把检索、工具调用、候选核查和动态路径规划放在一个“推理强度”叙事里；促使第 2、10 章明确区分机制 | 已读到原文；其案例、专用模型必要性及优越性属于作者主张，未见可供本书复核的同条件对照，不作为实测结论 |
| C13 | [知乎：Zilliz 的 RAG 引用评估讨论](https://zhuanlan.zhihu.com/p/2052398287517438329) | 以引用 ID、文本版本和声明支持三个层次组织第 10 章的原创反例 | 已读到原文；其中的工程建议不是本书已实现的语义校验，技术判断再以 S49—S51 与本地实验核对 |
| C14 | 微信公众号“本体/GraphRAG/引用评测”定向检索；[腾讯云开发者社区所载公众号文章](https://developer.cloud.tencent.com/article/2394236) | 继续找中文项目中可复核的来源与版本失效案例 | 找到标注“分享自微信公众号”的转载页，但未核到可稳定打开的原始公众号全文和独立实验；不以转载摘要作技术结论 |
| C15 | [知乎：本体论与语义层的渐进建设讨论](https://zhuanlan.zhihu.com/p/2036086756450227587)；微信公众号“TextQL：本体 vs 语义层”定向检索 | 提醒第 12 章先问业务目标和验证周期，再缩小技术候选集 | 知乎文章是作者观点；公众号原页本轮打开失败，仅见转载摘要，均不作为产品性能或准确率证据 |
| C16 | 知乎、微信公众号“核电本体术语映射／会议纪要任务确认与权限”定向检索 | 继续寻找跨语境同名异义、会议候选误写入和来源回看场景 | 本轮仍未取得可稳定核验的切题公众号原文；领域术语、权限和时间戳机制分别以 S55—S58 的原始出版物与官方说明为依据，中文作者讨论仅作选题线索 |
| C17 | [知乎：RAG 文档切片、混合检索与权限过滤讨论](https://zhuanlan.zhihu.com/p/2065830575689283100) | 提醒第 10 章把片段元数据和权限放进检索质量问题，而不只评价模型答案 | 原文可读，但其切片长度、召回数量等是作者建议，不能当成本书的通用参数或已验证效果；技术结论仍由原始研究和本地实验支撑 |
| C18 | [知乎：SAG 项目作者的事件—实体索引讨论](https://zhuanlan.zhihu.com/p/2051011747641925786) | 提醒区分服务检索的轻量实体索引和承诺明确公理、约束与身份规则的本体 | 原文可读，性能数字属项目方自述，本书未运行其代码或复现对照；不把这种索引等同于 RDF/OWL 本体 |
| C19 | 微信公众号“GraphRAG 图谱质量／实体链接／检索评估”定向检索 | 寻找能核对原文的中文工程反例 | 截至 2026-09-23 未取得稳定可打开的切题公众号原文；未用搜索摘要支持任何技术断言 |
| C20 | 知乎、微信公众号“PROV-O／来源溯源／本体复用”定向检索 | 寻找中文实践中将候选、审核和当前发布事实混为一谈的反例 | 本轮未取得可稳定核验、且细节足以支持该投影设计的原文；术语方向和重述语义改以 S63—S65 的原始资料核对 |
| C21 | [知乎：企业级语义层构建指南](https://zhuanlan.zhihu.com/p/2043707208085590467)与[本体论 vs 语义层](https://zhuanlan.zhihu.com/p/2043381232004814555) | 中文产业讨论提醒第 12 章把指标口径统一与对象、关系、动作的目标拆开，而非只按“语义层”一词选产品 | 两文均由相关厂商账号发布，包含产品主张；只作为选题与提问线索，不采用“更快、效果更好”等未经本书实测的比较结论 |
| C22 | 微信公众号“企业本体／命名图权限／语义层架构”定向检索 | 寻找可核对的中文工程实践和权限反例 | 截至 2026-09-23 未取得稳定可打开、细节足以支撑本章实现断言的原文；命名图与访问控制结论回到 S66—S67 核对 |
| C23 | [知乎：知识库分层编排与 GraphRAG 讨论](https://zhuanlan.zhihu.com/p/2050613582593779556)；微信公众号“BYOG／GraphRAG／本体”定向检索 | 该文把 GraphRAG 的图与社区摘要作为检索组织方式讨论，促使第 10 章追问“有本体图”到“可用检索索引”之间还缺哪些输入 | 知乎文章是作者的架构观点，不能证明某系统性能或导入兼容性；本轮公众号定向搜索无结果，具体接入条件只依 S71 官方文档 |
| C24 | [知乎：RAG 引用评估讨论](https://zhuanlan.zhihu.com/p/2052398287517438329)；微信公众号“Ollama／RAG／引用评测”定向检索 | 中文工程讨论再次提示检索命中、生成回答和引用支持应分层复核，促使第 10 章为可选生成运行单设人工判读表 | 知乎文章属厂商工程观点，本书不用其效果数字；本轮公众号定向检索仍无可核对的切题原文，模型 API 条件以 S72 官方文档核实 |
| C25 | [中文本体质量方法综述](https://www.53ai.com/news/knowledgegraph/2026011673529.html)；知乎和微信公众号“本体质量／能力问题／版本治理”定向检索 | 中文二手讨论把结构指标、陷阱扫描和应用能力问题并列，提醒第 13 章防止单项通过冒充整体质量 | 该综述的工具效果数字及项目描述未由本书逐项复现；本轮知乎与公众号定向检索未取得可核对的切题原文，技术机制回到 S73—S75 与本地反例 |
| C26 | 知乎和微信公众号“本体／规程／时间区间重叠／SHACL”定向检索 | 寻找中文工程实践中可复核的跨修订版区间规则与反例 | 截至 2026-09-23 未取得切题且可稳定核验的原文；第 7 章的区间规则是本书合成案例约定，技术写法以 S76—S77 和本地交叉计算核对 |
| C27 | [知乎：企业级 AI 工作台的四层架构](https://zhuanlan.zhihu.com/p/2049808103441536942)；知乎及微信公众号“Agent 工具调用／审批／版本冲突”定向检索 | 原文把本体层设想为确定性校验和身份映射边界，促使第 11 章追问提案获批后当前数据是否仍支持它 | 知乎文章是厂商账号提出的产品架构观点，不证明其运行时、身份或审批已按文实现；相关公众号检索未取得可稳定核验的切题原文。本文结论以 S78 官方材料及书中反事实运行结果为依据 |
| C28 | [知乎：Memory 架构与双时态讨论](https://zhuanlan.zhihu.com/p/2028424572404279163)；微信公众号“时态数据库／有效时间／事务时间”定向检索 | 搜索结果把事后纠错与双时间表达联系起来，提醒第 5 章让读者实际比较“当时所知”和“事后回看” | 知乎原页本轮返回 403，只见搜索结果片段；公众号未取得可稳定核验的切题原文，均不承载技术结论。概念依据回到 S16、S79，结果以本书合成实验复核 |
| C29 | 知乎、微信公众号“类与实例／RDFS 子类／OWL 与 SHACL 校验”定向检索；[W3C Data Shapes 工作仓库](https://github.com/w3c/data-shapes) | 复查第 2 章是否把“类层级”“实例装配”和“显式断言”混在一起，并确认 SHACL 1.2 仍在工作组仓库持续推进 | 本轮未取得可稳定核验的切题中文原文，未以搜索摘要承载技术定义；分类与验证概念以 S08—S11、S22 及 W3C 正式页面为依据。工作仓库显示开发活动，不替代发布的规范文本 |
| C30 | [知乎：详细的知识图谱构建流程](https://zhuanlan.zhihu.com/p/44123660)；知乎与微信公众号“实体消歧／跨系统身份／`owl:sameAs`”定向检索 | 中文实践讨论促使本轮把第 4、9 章的“同名不合并”从原则扩展为可运行的错误链接反例 | 知乎文章只作为问题线索；本轮没有找到可稳定核验且切题的公众号原文，不以搜索摘要作技术依据。身份语义回到 S81，工作流对照 S82—S83，结果由本地脚本验证 |
| C31 | [知乎：本体结构与语义解耦的建模实践](https://zhuanlan.zhihu.com/p/679864565)；知乎、微信公众号“单位／量纲／测量／QUDT／本体”定向检索 | 中文实践文章的属性类型表提醒检查第 4 章原先只讲属性与关系，却漏掉工程量的单位和观测上下文；因此新增独立压力反例 | 该文围绕 OpenSPG 的建模经验，不提供本书压力示例的计量或转换依据；本轮没有可稳定核验且切题的公众号原文。技术依据只取 S84—S86 与本地实验 |
| C32 | 知乎、微信公众号“OWL 导入／本体版本 IRI／依赖锁定”定向检索 | 检查中文实践是否有可复核的同版本异内容案例 | 本轮搜索多返回软件配置版本或其他义项的“本体”，未取得稳定可读且与 OWL 版本语义切题的原文；第 8 章结论以 S87 的正式规范、S88 的项目文档和本地反例为据 |
| C33 | 知乎、微信公众号“RDF 1.2 三元组项／重述／断言”和“SHACL／OWL 校验”定向检索 | 检查中文讨论是否容易把“候选被描述”写成“事实已断言”，据此用 `CL-004` 作为第 2 章的辨析练习 | 搜索多返回 RDF 入门或厂商方案叙事，未取得可稳定打开且直接解释新旧重述语义的公众号原文；知乎相关文章仅作问题线索。技术结论以 S22、S64、S68 的 W3C 原始文本及本地候选/发布图核对 |
| C34 | [知乎：企业知识库 RAG 为什么必须做权限控制](https://zhuanlan.zhihu.com/p/2057851004574503747)；微信公众号“RAG／文档权限／召回”定向检索 | 可读的中文厂商文章提出切片继承来源权限、检索时先限制可见范围；促使第 10 章把权限顺序和图答案越界分别做成合成反例 | 文章是作者的工程主张，不据此采信产品效果或通用实现保证；本轮未取得可稳定核验且切题的公众号原文。机制对照 S90—S91，本书结论只限本地固定片段和预置可见范围 |
| C35 | 知乎、微信公众号“本体能力问题／CQ／术语层／实例层／验证”定向检索 | 检查中文工程讨论是否有可复核的实例答案与模型能力分层案例 | 截至 2026-09-23 未取得稳定可读且直接切题的原文；第 3、7 章的技术说明以 S73—S74、S92 和本地公理删除反事实为据，未把搜索摘要写成证据 |
| C36 | [知乎：葡萄城《活字格元数据治理实战》](https://zhuanlan.zhihu.com/p/2052327576211927420)；微信公众号“本体／枚举状态／类型映射／SHACL”定向检索 | 可读原文把枚举取值说明及名称一致性列为其产品治理建议，促使第 13 章检查 `approved` 状态与 `ApprovedRevision` 显式类型是否一致 | 文章是厂商经验，具体效果和投入数字未经本书复现；公众号未找到稳定可核且切题的原文。目标选择机制以 S94 的 W3C 规范、本地结果和案例约定为依据 |
| C37 | [知乎：企业级 AI 工作台的四层架构](https://zhuanlan.zhihu.com/p/2049808103441536942)；知乎、微信公众号“Agent 审批后执行／再次校验／证据撤回”定向检索 | 再次检查中文实践是否有“审批时有证据，执行时证据已撤回”的可复现案例；可读知乎原文只提供把本体与执行层分开的架构问题线索 | 未找到能稳定核验且直接证明该时序反例的原创公众号或知乎实例，未用搜索摘要填补证据；审批再核验参考 S78，提交条件参考 S95，重试语义参考 S96，具体结果只由本书合成实验支持 |
| C38 | 知乎、微信公众号“核电配置／文件适用性”和“会议纪要待办／确认／通知”定向检索；[可读知乎办公文章](https://zhuanlan.zhihu.com/p/2075645171220403105) | 中文产品讨论提供“先提取、后同步”的提问线索；搜索中另一篇会议硬件营销文声称可自动生成待办，原页打开失败，未采用其中结论 | 未取得可稳定打开且切题的原始公众号技术案例；核电三类配置证据以 S97 的 IAEA 原文、纪要定稿副作用以 S98 的项目手册核对，不由营销文字推断实际效果 |
| C39 | [知乎：为什么智能体单独可用、协同失效？](https://zhuanlan.zhihu.com/p/2040838480280999305)及微信公众号“本体／知识图谱／业务动作”定向检索 | 搜索摘要出现“知识图谱静态关联、本体包含流程执行”的产品叙述，提醒第 1 章解释术语范围随语境变化 | 本轮知乎原文和先前公众号链接未能稳定打开，未引用其具体论证或效果；概念比较以 S100 的书籍与产品原始文档为据 |
| C40 | 知乎、微信公众号“本体工程／大模型生成能力问题／人工审核”定向检索 | 检查中文工程叙述是否提供可复查的 CQ 起草、修订和业务确认实例 | 本轮结果多为泛化的 Agent 或产品叙事，未取得稳定可读且直接切题的原始公众号或知乎案例；第 3 章的新判断只依 S101—S102 与本书构造的反例，不借搜索摘要证明模型效果 |
| C41 | 知乎、微信公众号“OWL／SHACL／推理／一致性／校验”定向检索 | 检查中文行业叙述是否把 OWL 互斥推理与 SHACL 输入校验混为同一质量关口，形成第 7 章的读者问题 | 本轮未取得可稳定打开且足以支持具体技术断言的切题原文；互斥规则依据 S106、库的报告方式依据 S107、四组结果依据本地实验，不用搜索摘要证明其效果 |
| C42 | 知乎、微信公众号“本体／人员／岗位／角色／任职”及 GitHub 组织本体定向检索 | 复查“岗位”“业务角色”“工单负责人”是否常被混称，形成第 4 章的三层比较与改派练习 | 中文平台未取得可稳定核验且切题的原始建模案例；GitHub 实践仓库可作问题线索，但本章技术判断仅依据 S108—S109 与本书明确标出的合成反例，不从搜索摘要推定行业做法 |
| C43 | 知乎、微信公众号“本体学习路线／RDF／OWL／SPARQL／SHACL”及 GitHub 开源教材定向检索 | 检查新读者会否需要从一组业务问题逐步走向形式化工具，形成独立导读的选题 | 中文平台检索未取得可稳定核验、又能证明某种路线有效的原始学习实验；导读只记录本书已写章节与已运行的合成命令，不把搜索摘要或别的教程当成教学效果证明 |
| C44 | 知乎、微信公众号“本体等价类／子类／PROV-O 映射”及 GitHub 映射项目定向检索 | 检查中文材料是否能给第 8 章映射方向反例提供可回查的原始案例，并比较开源项目如何区分两种公理 | 本轮未取得稳定可读且直接切题的知乎或公众号原始案例；第 8 章的技术判断取自 S110—S111 的 W3C 文本和本书的固定实验，GitHub 项目只作 S112 所述实践对照，不把搜索摘要当证据 |
| C45 | 知乎、微信公众号“SPARQL 查询／OWL 推理／SHACL 校验顺序”及 GitHub 实现定向检索 | 检查中文读者可能把三项机制读成固定流水线的原因，寻找可核验的工程例子 | 中文平台本轮未取得稳定可读且直接说明该配置区别的原始资料；第 2、7 章的定义依据 S113，物化后查询的跨项目对照只用 S114 原仓库，实际答案以本书代码为准 |
| C46 | 知乎、微信公众号“SHACL 写入校验／事务／本体”定向检索；[OpenSPG 原仓库说明](https://github.com/OpenSPG/openspg/blob/master/README.md) | 检查第 12 章是否该把“产品列有校验或规则组件”与“全部写入受校验门禁”拆开；OpenSPG 原仓库仍只用于核对项目组件范围 | 未找到稳定可读、直接给出事务级写入门禁证据的中文原始案例；本章的机制判断依据 S115 和本地时序实验，不把社区介绍或产品主张当成部署保证 |
| C47 | 知乎、微信公众号“本体／GraphRAG／自带知识图谱／检索评估”定向检索；[知乎知识库分层文章原文](https://zhuanlan.zhihu.com/p/2050613582593779556)及[KAG 原仓库](https://github.com/OpenSPG/KAG/blob/master/README_cn.md) | 2026-09-23 读到知乎原文：它把朴素检索与可加元数据过滤、重排的路径区分，提示第 10 章不能把一个弱词面排序代表整个文本检索；本书另做自己的排序敏感性反例 | 知乎是作者架构观点，不证明特定产品性能；未取得可独立复核的切题公众号原文。GraphRAG 输入依 S71，KAG 组件依 S116，排序结果依本书代码。ID／日期加权是作者看过基线后的探索，不能充当独立性能评测 |

## 本阶段的可核查判断

1. 第 3 章采用“用途与范围 → 能力问题 → 术语候选 → 验收样例”的写法，主要根据 S01、S02 和 S03。具体案例和判断表由本书独立编写。
2. 主案例的 JSON 数据完全合成；关于规程生效、工单关闭等判断是案例约定，未声称为行业标准。
3. 对中文实践文章提到的建模问题保留讨论价值，同时让规范、项目文档和可运行实验承担技术结论的证据责任。
4. 当前已经运行第 4 章独立的合成压力数据对照，演示单位、观测时点和记录角色的区别；第 6—8 章的 JSON/RDF 对照、SPARQL、两条 OWL-RL 蕴含、四种 SHACL 情形、同一错误样本的两种推理配置对照、修订版重叠反事实、本地模块等价检查及三份原创本体的离线导入闭包检查；第 9 章又运行了合成文件哈希、来源锚点、审核状态和撤回后的事实图检查，并把十一条候选、十二次审核及历史发布/失效投影为引用部分 PROV-O 词汇的旁路图，另用独立图复现了同名候选、预置审核链接与错误 `sameAs` 的查询污染；第 10 章在固定九段合成文本上运行了原始与事后 ID／日期加权两种词面排序的敏感性对照、图辅助片段选择、实体链接反事实、两份预置可见范围反例与六个引用指针样例，并只核对十条可选模型调用的提示计划；第 11 章运行了十二种纯本地动作情形，其中审批后来源撤回阻止新动作、成功后来源撤回不改变旧请求回执；第 12 章在内存 RDF 数据集中区分早期、当前与来源命名图，示范宽查询范围会同时返回旧错项与当前项，并对照先写后验与候选先验的内存结果；第 13 章检查了 26 条中文定义、运行修订版状态—类型映射五种内存对照与一个不写回文件的公理变更反事实，并对五题的已测范围与待补反例作作者人工审查。第 14 章是总复核入口，第 15 章只有两份未实施的迁移卡。**第三方本体公理**导入、真实来源可信度、身份权限、事务并发、大模型生成效果与真实业务动作尚无运行证据。
5. 第 8 章另已运行同版本异内容的离线反例：本体头、文件长度和显式三元组数量相同，改写一条子类公理后原有蕴含消失；本书的摘要锁定会拒绝这份改写文件。这个检查只说明本地文件与已审查清单一致，不能替代发布者真实性、许可或新版本语义审查。
