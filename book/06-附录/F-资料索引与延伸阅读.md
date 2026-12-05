# 附录 F　资料索引与延伸阅读

## F.1　资料索引与许可状态

[资料核查记录](../../references/research-notes.md)按原始规范、开源项目、产品文档和中文讨论登记来源及局限；具体章节也在文末或相邻段落给出链接。正式引用时应回到所列原文，并检查产品或草案是否已有新版本。第三方链接只用于阅读，不代表其正文、图片或代码已获转载许可。

仓库的正文、案例和实验为本书新写；署名与第三方素材的复核范围见[发布核查记录](../../references/publication-readiness.md)。原始 Word 选题稿不属于公开材料。当前附录不把建议中的许可方案写成已生效许可。

## F.2　本体工程方法

- **第一次划定范围。** Noy 和 McGuinness 的 *Ontology Development 101* 在 Step 1 先问用途、范围和使用者，Step 2 再考察可复用的现有本体。可拿第 3 章的一道合同问题对照阅读，记下哪项区别会改变名单，以及哪项资料虽在合同里出现、却与问题无关。[Stanford 原文 PDF](https://protege.stanford.edu/publications/ontology_development/ontology101.pdf#page=5)
- **把项目拆成可以交接的活动。** 先在 LOT 的方法图上找到需求、实现、发布和维护，再看欧盟电子采购本体如何安排领域专家确认与候选发布。回到第 4 章，分别指出预约政策、来源记录和服务台回读由谁提供。两份材料可以对照通用活动与具体项目的分工。[LOT 方法](https://lot.linkeddata.es/) · [欧洲联盟出版局的 ePO 方法](https://docs.ted.europa.eu/epo-home/methodology2024.html)
- **多个既有模型怎样一起使用。** 文集 *Ontology Engineering in a Networked World* 的方法章介绍 NeOn Methodology。读第 10 章时，可从书目中找出“复用非本体资源”“复用本体资源”“评价”等不同议题，再查自己正在做的那一种。词表给了一个名称、外部模型贡献一条分类公理，这两种复用对本地答案的影响不同。[文集目录](https://link.springer.com/book/10.1007/978-3-642-24794-1) · [NeOn 方法章](https://link.springer.com/chapter/10.1007/978-3-642-24794-1_2)

## F.3　RDF、OWL、SPARQL 与 SHACL 标准

查 W3C 标准时，先从书里选一句需要验证的话，再去读相应小节。同一份工单可以提出下面四种问题，每一种都有不同的查阅入口。

| 想弄清的问题 | 打开原文后看哪里 |
| --- | --- |
| 哪条陈述确实记在图里？ | 《RDF 1.1 Concepts》§3.1 解释三元组的三个位置。拿第 11 章的一行，圈出主语、谓语和宾语，再看语言标签究竟附在哪个值上。[RDF 三元组](https://www.w3.org/TR/2014/REC-rdf11-concepts-20140225/#section-triples) |
| 哪个类型可以推出？存在条件还缺什么才能指名具体对象？ | 先沿 RDFS 的子类关系往上读，再读 OWL 2 Primer §5.2 的属性限制。用第 2 章的文件负责人对照“存在一人”和“可以说出姓名”这两个问句。[RDFS 子类](https://www.w3.org/TR/2014/REC-rdf-schema-20140225/#ch_subclassof) · [OWL 属性限制](https://www.w3.org/TR/2012/REC-owl2-primer-20121211/#Property_Restrictions) |
| 哪些变量在查询的这一步有值？ | 拿第 13 章一个图模式，先在纸上列候选绑定，再读 SPARQL 1.1 的基本图模式和可选匹配。若可选的一段配不上，检查原来的哪行仍应保留。[基本图模式](https://www.w3.org/TR/2013/REC-sparql11-query-20130321/#BasicGraphPatterns) · [可选匹配](https://www.w3.org/TR/2013/REC-sparql11-query-20130321/#optionals) |
| 为什么缺少一个值会出现在校验报告里？ | 第 14 章先给出焦点节点和属性路径。再读 SHACL §4.2.1，数沿路径找到的值节点，与形状规定的下限比较。换了焦点或数据图，要重新计数。[SHACL 最少值数](https://www.w3.org/TR/2017/REC-shacl-20170720/#MinCountConstraintComponent) |

## F.4　知识图谱、数据治理与智能应用

- **从词表条目回到原始字段。** 做第 5 章练习时，先在 Argo 的 R03 集合说明里寻找数据文件的变量命名约定，再进 TEMP 第 3 版核对观测对象、温标与替代标签。碰到同名字段时，这两页分别回答“文件如何用这个词”和“这个词指什么”。[R03 集合说明](https://vocab.nerc.ac.uk/collection/R03/current/) · [TEMP 第 3 版](https://vocab.nerc.ac.uk/collection/R03/current/TEMP/3/)
- **身份、上下文与来源。** Hogan 等人的 *Knowledge Graphs* 在线版可按主题查阅 Identity 和 Context。需要描述谁生成、使用或修订了一份材料时，另看 W3C PROV-O 的起步词汇，用实体、活动和参与者逐项复述第 16 章的一条来源记录。此处也可作为主数据和实体解析的阅读起点。[Knowledge Graphs](https://kgbook.org/) · [PROV-O 起步词汇](https://www.w3.org/TR/2013/REC-prov-o-20130430/#description-starting-point-terms)
- **检索、生成与引用评价。** Lewis 等人的 RAG 原论文解释检索器与生成模型怎样配合。ALCE 论文可用于继续追问生成句与引用之间的支持关系。GraphRAG 的维护者另有查询模式说明。读第 18 章时，先确认自己比较的是候选片段、生成句还是引文，再选择原文对照。[RAG 原论文](https://proceedings.neurips.cc/paper/2020/hash/6b493230205f780e1bc26945df7481e5-Abstract.html) · [ALCE 原论文](https://aclanthology.org/2023.emnlp-main.398/) · [GraphRAG 查询文档](https://microsoft.github.io/graphrag/query/overview/)
- **操作回执与上线观察。** 第 19 章的模拟 Agent 收到回执时，可查 RFC 9110 对 HTTP 202 的定义，分清受理与处理完成。第 23 章另问发布是否影响使用者，Google 的 SRE Workbook 给出候选与对照的比较方法。把一次请求的结果和一段观察期内的测量分开记录。[HTTP 202](https://www.rfc-editor.org/rfc/rfc9110.html#section-15.3.3) · [Canarying Releases](https://sre.google/workbook/canarying-releases/)
