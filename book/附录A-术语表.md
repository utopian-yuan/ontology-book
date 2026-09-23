# 附录 A　术语表

下表是本书使用的工作定义。业务术语仍以[案例概念模型](../examples/case/conceptual-model-v0.1.md)和[26 条机器可读定义](../examples/ontology/ontology.ttl)为准；标准术语可沿链接核对原文。它不是核电或任何企业的正式数据字典。

| 中文术语 | 常见英文 | 本书中的含义与边界 |
| --- | --- | --- |
| 本体 | ontology | 对领域中的类、关系和约束等含义作明确、可共享的建模承诺；不等于存了事实的任意图。见[第 1 章](01-本体驱动智能解决什么问题.md)。 |
| 领域 | domain | 模型拟描述的问题范围；应与用途、用户和资料边界一起说明。 |
| 能力问题 | competency question | 用自然语言写出模型和数据应能回答的问题；要有查询时点和可核对的预期。见[第 3 章](03-从业务需求到本体设计任务.md)。 |
| 类 | class | 一组满足某种概念定义的个体，例如案例的 `Equipment`；不是数据库表的自动同义词。 |
| 个体 | individual | 有自己身份的对象，例如 `EQ-17`。 |
| 组织岗位 | organizational post | 组织结构中可独立于当前任职者存在的职位；本书主样本尚无岗位实例。参见 [W3C Organization Ontology](https://www.w3.org/TR/vocab-org/) 的 `org:Post`，本书未导入该词汇。 |
| 任务分配 | task assignment | 在某个记录范围或时间内，将具体任务关联到承担者；`WO-04 → PER-01` 只代表主样本快照，不自动表达历史或审批权。见[第 4 章](04-对象、身份、属性与关系建模.md)。 |
| 标识符 | identifier | 用来稳定指认对象的值或 IRI；显示名称变化不应自动改变身份。 |
| IRI | Internationalized Resource Identifier | RDF 中指认资源的标识形式；本书 `example.org` IRI 是教学占位，并无实际发布服务。 |
| 三元组 | RDF triple | 主语、谓语、宾语构成的一条 RDF 声明。见 [RDF 1.1 Concepts](https://www.w3.org/TR/rdf-concepts/)。 |
| RDF 图 | RDF graph | 三元组的集合；图中有边不说明边已被外部审核。 |
| RDFS | RDF Schema | 为类层级、属性定义域和值域等提供基础语义的 RDF 词汇。 |
| OWL | Web Ontology Language | 表达更丰富逻辑语义的 W3C 本体语言；其公理通常用于蕴含或一致性推理。见 [OWL 2 Primer](https://www.w3.org/TR/owl2-primer/)。 |
| 开放世界假设 | open-world assumption | 未知的声明不自动判为假；图里没有规程记录不能推出现实中无规程。 |
| SPARQL | SPARQL Query Language | 查询 RDF 图的语言；查询自身不核实来源事实。 |
| SHACL | Shapes Constraint Language | 用形状约束检查指定数据图；通过不等于数据在现实中真实。 |
| 显式断言 | asserted triple | 直接出现在所查 RDF 图中的三元组；它不同于只由公理推出的蕴含结论，且仍须核对图范围与来源才能判断是否为当前获批事实。见[第 2 章](02-本体的核心概念与技术地图.md)。 |
| 逻辑蕴含 | entailment | 在指定形式语义下，由公理和事实支持的逻辑结论；本书主案例验证两条指定 OWL-RL 结果，另在第 8 章的导入小例中验证一条。中文产品讨论中的“本体推理”还可能指检索、工具编排或模型规划，见[第 2 章](02-本体的核心概念与技术地图.md#reasoning-meanings)。 |
| 导入闭包 | import closure | 某 OWL 本体自身及经直接或传递导入取得的全部本体；`owl:imports` 声明本身不等于目标文档已经装入当前 RDF 图。见 [OWL 2 结构规范](https://www.w3.org/TR/owl2-syntax/#Imports)及[第 8 章](08-本体复用设计模式与模块化.md)。 |
| 定义域和值域 | domain and range | RDF/RDFS 中可产生类型蕴含的属性声明；它们不是默认拒收校验。 |
| 逆属性 | inverse property | 关系的反向语义声明；例如工单指向设备，可推出设备有该工单。 |
| 形状 | shape | SHACL 中用于选中焦点节点并提出约束的结构。 |
| 焦点节点 | focus node | 一次 SHACL 校验针对的具体数据节点。 |
| 业务有效时间 | valid time | 某事实被主张适用于业务世界的时间；本书案例用起日包含、止日不包含。 |
| 记录时间 | transaction/record time | 系统何时得知或记录一项声明；不能与业务有效时间合并。 |
| 文档身份与修订版 | document and revision | 持续的文档与一次具体修订分别有身份；状态和生效期附在具体版本上。 |
| 来源 | provenance | 声明与原始资料、生成过程或审核人的关系；本书用原创审核账本及引用部分 PROV-O 词汇的旁路图演示，不宣称完整 PROV 兼容。 |
| 候选声明 | candidate claim | 从源行或文档片段提出、尚未获得当前发布资格的具体主语—谓语—宾语陈述；`rdf:Statement` 对它的描述不蕴含该业务三元组。见[第 9 章](09-从文档和数据库构建可信知识.md)。 |
| 发布声明 | published assertion | 经过本例审核后进入某次发布视图的声明；旁路来源图把其生成与失效历史记录为 PROV 实体关系，当前领域事实另存。 |
| 撤回 | retraction | 某条先前接受的声明不再进入当前发布视图；历史仍应可追溯。 |
| 检索增强生成 | retrieval-augmented generation, RAG | 结合外部检索与生成模型回答问题的路径；本书只运行检索片段选择和引用指针检查，不运行生成。 |
| 引用指针 | citation pointer | 把回答声明指向一个片段 ID 与其文本快照的记录；ID 和指纹有效不代表原文足以支持声明，见[第 10 章](10-本体与大模型RAG的协作.md)。 |
| 证据片段 | evidence chunk | 能回到资料位置的文本片段；相关不等于正确、获准或足以支持回答。 |
| 业务行动 | action | 改变业务系统状态的操作，如创建任务；要有独立的权限、审批与回执。 |
| 幂等键 | idempotency key | 用于把重试识别为同一逻辑动作的标识；仍须结合参数和事务处理。 |
| 人工复核 | human review | 由有权人员检查候选结论或行动；不能用程序里的“approved”字符串冒充真实签字。 |
| 质量度量 | quality metric | 对明确维度和范围的测量；“26/26 有定义”只测存在性，不测定义正确性。 |

术语选用和翻译可能随审稿修改。若使用者所在组织对“设备”“资产”“规程”等词有不同正式定义，应先记录差异和适用场景，再决定映射，不能以本表覆盖业务制度。
