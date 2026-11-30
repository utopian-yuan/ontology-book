# 第 12 章　RDFS 与 OWL：表达类、关系和语义约束

> 状态：迁移初稿

第 11 章把案例记录映射为 RDF 三元组。本章从同一份[概念模型 v0.1](../../examples/shared/case/conceptual-model-v0.1.md)和实例图出发，用 RDFS 与 OWL 明确类、属性及它们之间的语义承诺。重点不是重新生成数据，而是说明哪些定义可以由指定推理器检验，哪些业务要求仍应由查询、形状或应用规则承担。

这里的关键词是**可解释的承诺**，不是“更智能”。同一个体可以在不同语义承诺下获得不同类型或关系；新增每条公理都要说明理由、预期后果和反例。引入本体定义的价值将在后续的复用、推理、质量检查和跨系统场景中检验，不能仅凭文件能够解析就宣称业务正确。

## 12.1　在需要处加入 OWL 语义

### 12.1.1　类层级和逆关系是明确的语义承诺

[OWL 2 文档概览](https://www.w3.org/TR/owl-overview/)说明 OWL 能用形式化语义表达类、属性与个体间的知识。我们的最小本体有两个用于第 14—15 章观察的例子：

```turtle
ob:Equipment rdfs:subClassOf ob:Asset .
ob:targetsAsset owl:inverseOf ob:hasWorkOrder .
```

如果 `EQ-17` 是设备，在考虑相应类层级语义时，可得到它也是资产；如果 `WO-04` 针对 `EQ-17`，在考虑逆属性语义时，可得到 `EQ-17` 关联 `WO-04`。这些结论由明确前提得到，不能推广成“OWL 自动理解了检修业务”。本章的查询刻意不启用蕴含；第 14—15 章将分别检查展开前后哪些三元组出现。

本体还写了一些 `rdfs:domain` 与 `rdfs:range`，用于说明关系两端的预期类型。要警惕它们的语义：它们可能**推导类型**，不是自动拒收错误输入的表单约束。若工单误指向部件 `CMP-17`，`targetsAsset` 的值域可能反过来让推理器把它推作设备。第 14—15 章会用这个失败样例说明，为何数据校验需要单独的形状与清楚的推理配置。

### 12.1.2　表达力与运行配置要匹配问题

OWL 有不同语义与可用构造，[OWL 2 Profiles](https://www.w3.org/TR/owl2-profiles/)又定义了可由不同类型工具处理的子集。我们的教学实验使用 OWL-RL 前向展开，因其足以展示类层级、逆属性和某些 RDFS/OWL 规则；这不是说 OWL-RL 能表达或解决全部业务规则，也不是对全部 OWL 2 特性的兼容性测试。所选库、版本、输入图与配置均写在[实验说明](../../examples/03-formalization/README.md)中。

将“每张工单必须有且仅有一个目标设备”直接写成 OWL 数量公理，并期待缺字段时报错，是初学者常见误区。[OWL 2 Primer](https://www.w3.org/TR/owl2-primer/)提醒 OWL 并非字段必填校验语言，缺少信息常被视为未知。若要对当前发布的数据集检查缺少目标的工单，应明确数据范围并使用 SHACL 或应用校验；第 14—15 章会实际运行它。模型的形式化程度应由目标能力问题决定，不能为了炫示表达力堆叠公理。

## 12.2　表示选择与本章边界

RDF/OWL 提供标准化的标识、图数据和语义表达方式，适合本书展示共享术语、查询和蕴含。但不是所有企业问题都要把原始系统改造成 RDF 存储。一种实现是在关系数据库保留主数据，用映射生成图视图；另一种是在图服务中存取实例，保留来源系统作为事实责任方；也可以先用普通数据库和文档化术语解决一个有限问题。具体选择要比较查询要求、已有技术栈、数据更新频率、维护责任和退出成本，而不是从展示形式决定。

本章的限制也很明确：教学图中只有 64 条显式事实三元组；顶层提问日期和区间约定没有进入图，固定 CQ-02 的日期又独立写在查询里；`ApprovedRevision` 类型由映射脚本按状态派生；没有证明源数据真实、规程内容正确或动作获准执行。它的作用是把前几章的业务定义落到可加载、可查询、可核对的最小实现。来源编号反例只检查投影丢失的节点信息，关系路径反例只检查错误断言的局部推理后果；下一章会系统地在同一批文件上运行 OWL-RL 蕴含和 SHACL 校验，看它们与普通查询到底有何不同。

请尝试以下练习：

1. 打开 `cq01.rq`，把项目改为一个不存在的 IRI。解释空结果的含义，并指出它不能证明什么。
2. 在不修改预期答案的前提下，把 `cq02.rq` 的状态条件去掉。预想 `r3` 是否会出现，再根据查询中仍然必需的生效日检查自己的判断。
3. 在 `records.json` 中给 `EQ-18` 增加一份适用修订版，重新生成 `data.ttl`。先手工确定新预期，再更新答案文件、运行基线与查询。不要通过修改预期让错误代码“通过”。
4. 对照[参数化查询结果](../../examples/03-formalization/ch13-sparql/cq02-parameter-results.json)，解释为何向旧 `cq02.rq` 传入 `asset` 和 `onDate` 仍得到 `r2`。若换用远端 SPARQL 服务，你会怎样明确传入设备 IRI 和日期，并避免把本地 `initBindings` 当成 SPARQL 语法？
5. 对照[快照语境反事实](../../examples/03-formalization/ch13-sparql/snapshot-context-gap-results.json)，解释只改 `records.json` 顶层的 `snapshot_date` 时，为什么 JSON 基线会变、RDF 图与固定查询却不变。若要把这一问句做成可复用服务，写出源版本、提问日期和查询模板至少应如何一起传递或记录。
6. 运行[关系路径对照](../../examples/03-formalization/ch14-validation/check_relation_path.py)。为何属性路径找到 `CMP-17` 不意味着应该把它写成 `inProject` 直连？误加直连后，为什么推理前的 CQ-01 仍是两台，OWL-RL 展开后却多出一个组件？若业务确需“项目涉及的部件”清单，应补哪些语义与来源条件？
7. 运行[来源编号投影对照](../../examples/03-formalization/ch11-rdf/check_record_id_projection.py)。说明原 CQ-01、`SELECT DISTINCT ?id` 和 `SELECT ?asset ?id` 分别保留或丢失了什么；两个 IRI 与同一个 `recordId` 能否直接证明“同一台”或“两台”？若要给跨源设备清单做稳定链接，至少还须保存哪些标识与审核依据？

### 本章资料

- [W3C：RDF 1.1 Concepts](https://www.w3.org/TR/rdf-concepts/) 与 [RDF 1.1 Turtle](https://www.w3.org/TR/turtle/)：实验采用的稳定 RDF 数据模型和文本语法。
- [W3C：OWL 2 Overview](https://www.w3.org/TR/owl-overview/)、[OWL 2 Primer](https://www.w3.org/TR/owl2-primer/) 与 [OWL 2 Profiles](https://www.w3.org/TR/owl2-profiles/)：语义与选用子集的边界。
- [W3C：SPARQL 1.1 Query Language](https://www.w3.org/TR/sparql11-query/)：五条查询及独立属性路径对照的标准依据。
- [W3C：RDF Schema 1.1](https://www.w3.org/TR/rdf-schema/#ch_domain)：错误直连被推为设备类型时使用的 `rdfs:domain` 语义。
- [RDFLib 7.6.0 `Graph.query` 文档](https://rdflib.readthedocs.io/en/7.6.0/apidocs/rdflib.graph/)与[项目发布页](https://pypi.org/project/rdflib/)：本书选用的 Python 实验库及本地变量绑定接口。
- [OpenRefine：Reconciling](https://openrefine.org/docs/manual/reconciling)：跨源实体协调与标识符核验的实践参照；本书没有依赖或运行它。
- [W3C：RDF 1.2 Concepts](https://www.w3.org/TR/rdf12-concepts/)、[RDF 1.2 Turtle](https://www.w3.org/TR/rdf12-turtle/) 与 [SPARQL 1.2 Query Language](https://www.w3.org/TR/sparql12-query/)：本章核查的仍在推进中的新规范，不作为当前实验已实现能力。

## 12.3　OWL 类表达式与限制

存在量词、全称量词、基数限制和枚举可以表达更精细的类语义，但每增加一个公理都会扩大推理后果，必须用正例和反例验证。

## 12.4　OWL 轮廓与表达能力

EL、QL、RL 和完整 OWL 2 DL 在表达力与推理成本之间取舍。选型时应优先选择能够回答问题且推理器可承受的轮廓。

## 12.5　从概念模型到 OWL 本体

建立命名空间，声明类与属性，添加公理和限制，编写注释与文档，并运行一致性和预期推理测试。

## 12.6　本章产物与练习

本章产物是可加载、可推理的 OWL 本体。练习要求读者为关系方向、函数属性和基数限制分别构造通过与失败案例。
