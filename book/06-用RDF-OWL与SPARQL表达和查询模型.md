# 第 6 章　用 RDF、OWL 与 SPARQL 表达和查询模型

> 状态：正文与实验初稿，2026-09-24。此章使用固定版本的 RDFLib 7.6.0、OWL-RL 7.6.2 和 pySHACL 0.40.1；五条能力问题只对不启用蕴含的实例图作 SPARQL 查询，并用隔离内存图检验来源 ID 投影和错误关系断言的后果。系统的推理与校验机制在第 7 章展开。

前五章一直把“主泵 `EQ-17` 属于项目 `PRJ-01`”“规程修订版 `PROC-07@r2` 适用于设备 `EQ-17`”写成人能审查的文字。这一步很重要，但若要让多个程序稳定使用同一组概念，还需要机器可读的表示与查询。本章从[概念模型 v0.1](../examples/case/conceptual-model-v0.1.md)出发，建立一份小型 RDF 数据图、一份独立的本体文件和五条 SPARQL 查询。读者将看到：原始 JSON 经显式映射后，如何得到与第 3 章普通数据脚本一致的答案。

这里的关键词是**一致**，不是“更智能”。如果普通 JSON 已能答对，RDF/SPARQL 得到相同结果只是证明映射与查询没有改变这五题的答案。引入语义定义的价值将在后续的复用、推理、质量检查和跨系统场景中检验，不能提前从这次小实验宣称。

## 6.1　把概念变成能交换的数据图

### 6.1.1　IRI、三元组与标签

[RDF 1.1 概念规范](https://www.w3.org/TR/rdf-concepts/)把 RDF 图定义为主语、谓词、宾语三元组的集合。我们在教学中为每个案例对象分配 `https://example.org/ontology-book/` 命名空间中的 IRI。例如设备 `EQ-17` 对应 `https://example.org/ontology-book/EQ-17`。`example.org` 是示例域名，这里只用于演示标识，不表示该 URL 上有真实服务。可读的 `ob:EQ-17` 是前缀缩写；它与完整 IRI 指向同一个标识。

用 [Turtle 语法](https://www.w3.org/TR/turtle/)写，项目关系可简化为：

```turtle
@prefix ob: <https://example.org/ontology-book/> .

ob:EQ-17 a ob:Equipment ;
    ob:inProject ob:PRJ-01 ;
    ob:recordId "EQ-17" .
```

这里 `a` 是 `rdf:type` 的缩写；分号表示同一主语还有下一组谓词和宾语。`ob:EQ-17` 是 IRI，`"EQ-17"` 是字符串字面量。前者用于图中的对象身份，后者保留源记录的 ID 供显示或核对。若设备改名，IRI 的身份不应仅因显示名变化而重建。

一个常见错误是把文字标签当成节点身份。例如两个设备都叫“主泵 A”，若用名称拼 IRI，它们可能意外合并；如果同一设备在文档系统叫“1# 主泵”，又可能被错误拆开。本章的 IRI 由案例 ID 生成，真实项目仍需制定 ID 分配和对齐规则，正如第 4 章所述。RDF 的三元组格式不会替我们核对现实身份。

截至 2026-09，[RDF 1.2 概念](https://www.w3.org/TR/rdf12-concepts/)处于 W3C 候选推荐阶段，[RDF 1.2 Turtle](https://www.w3.org/TR/rdf12-turtle/)仍是工作草案。前者引入“三元组项”，可在另一条语句里描述一个尚未断言的命题；这与第 9 章必须区分“候选被描述”和“事实已发布”的问题相关，**不是第 9 章已采用的实现**。本书当前实验仍使用 RDF 1.1 的稳定三元组、Turtle 和声明重述词汇，不依赖 RDF 1.2 新语法；后续若迁移，要重新核对解析器、查询、推理、来源图身份及旧数据。这是“关注最新材料”与“让读者今天能复现”之间的选择。

### 6.1.2　把本体定义与实例数据分开

仓库里的 [ontology.ttl](../examples/ontology/ontology.ttl)描述“项目”“设备”“规程修订版”“工单”等类及关系。例如它说明 `ob:Equipment` 是 `ob:Asset` 的下位类，`ob:targetsAsset` 是从工单指向设备的关系。它没有把 `WO-04` 的状态或 `EQ-17` 的名称定义成所有设备、工单的通则。

属性名中的 `Asset` 也不能替代正式定义：当前 `targetsAsset` 和 `appliesToAsset` 的 `rdfs:range` 都是 `Equipment`，中文标签分别是“工单针对设备”和“适用于设备”。源 JSON 的 `asset_id`、`assets[]` 仍是输入字段名。第 4 章已把字段、显式类型和资产上位类分开；将来若真要把规程适用范围扩到部件或其他资产，须重审关系定义、映射、查询和校验，而不是只改英文名字。

[data.ttl](../examples/ontology/data.ttl)则保存从案例 JSON 映射出的**个体事实**。它显式写 `EQ-17` 是设备、位于 `PRJ-01`，`WO-04` 针对 `EQ-17`、分配给 `PER-01`，并分别保留规程三个修订版的审批状态与日期。把定义和个体拆成两个文件，便于分别讨论“模型变了”与“记录变了”；这不表示它们在系统运行时永远不能合并查询。

[build_graph.py](../examples/ontology/build_graph.py)是主案例的 JSON 到 RDF 映射脚本。它拒绝非合成案例标记，检查引用的项目、设备、组件、人员 ID 是否出现在输入中，并输出 64 条显式三元组。`--check` 模式重新构造图，与仓库中的 `data.ttl` 按三元组集合比较，只核对**当前映射规则的输出**是否同步，不修改文件。

运行：

```bash
.venv/bin/python examples/ontology/build_graph.py --check
```

在本书固定环境中得到 `RDF mapping matches JSON: 64 triples`。这里的 64 是实例图的显式三元组数，不包含本体定义、推理后新增的三元组，也不是现实企业数据规模。若修改了 JSON，先运行不带 `--check` 的脚本生成新图，再审查映射和答案变化。

映射脚本做了三项值得讨论的选择。第一，它把源 `assets[]` 的两条设备记录显式标为 `Equipment`，没有从字段名机械生成 `Asset` 类型；在第 7 章加载类层级后才可推出它们属于 `Asset`。第二，它把 `document_revisions[].document_id` 提升为规程对象 `PROC-07`，再用 `revisionOf` 连接三个修订版，让图同时保留规程与修订版身份。但当前 CQ-02 只返回修订版的 `recordId`，并不检查这条归属关系；[只删一条关系的反例](../examples/ontology/revision-link-gap-results.json)中五题仍为 5/5。第三，它根据 `status == "approved"` 为修订版添加 `ApprovedRevision` 类型，同时保留原始状态字符串。这是本书为展示分类与校验作的映射，不意味着真实审批事实已由源系统审查。若源数据把状态写错，两处表示可能一起错；需要来源治理而非只看图是否可解析。

还要检查**哪些输入没有进入图**。`records.json` 顶层的 `snapshot_date` 是本书固定五题采用的提问日期，`date_policy` 写着区间端点约定；`case_id` 和 `synthetic` 也属于案例层信息。当前脚本把 `synthetic` 当作输入门槛，但没有把这些顶层字段生成 RDF 三元组。修订版记录中非空的 `effective_from`、`effective_until` 等日期则会进入图。因而“64 条与重新映射结果一致”不等于“JSON 每个字段都已无损保存”，更不等于查询会自动沿用 JSON 顶层的提问日期。

## 6.2　在需要处加入 OWL 语义

### 6.2.1　类层级和逆关系是明确的语义承诺

[OWL 2 文档概览](https://www.w3.org/TR/owl-overview/)说明 OWL 能用形式化语义表达类、属性与个体间的知识。我们的最小本体有两个用于第 7 章观察的例子：

```turtle
ob:Equipment rdfs:subClassOf ob:Asset .
ob:targetsAsset owl:inverseOf ob:hasWorkOrder .
```

如果 `EQ-17` 是设备，在考虑相应类层级语义时，可得到它也是资产；如果 `WO-04` 针对 `EQ-17`，在考虑逆属性语义时，可得到 `EQ-17` 关联 `WO-04`。这些结论由明确前提得到，不能推广成“OWL 自动理解了检修业务”。本章的查询刻意不启用蕴含；第 7 章将分别检查展开前后哪些三元组出现。

本体还写了一些 `rdfs:domain` 与 `rdfs:range`，用于说明关系两端的预期类型。要警惕它们的语义：它们可能**推导类型**，不是自动拒收错误输入的表单约束。若工单误指向部件 `CMP-17`，`targetsAsset` 的值域可能反过来让推理器把它推作设备。第 7 章会用这个失败样例说明，为何数据校验需要单独的形状与清楚的推理配置。

### 6.2.2　表达力与运行配置要匹配问题

OWL 有不同语义与可用构造，[OWL 2 Profiles](https://www.w3.org/TR/owl2-profiles/)又定义了可由不同类型工具处理的子集。我们的教学实验使用 OWL-RL 前向展开，因其足以展示类层级、逆属性和某些 RDFS/OWL 规则；这不是说 OWL-RL 能表达或解决全部业务规则，也不是对全部 OWL 2 特性的兼容性测试。所选库、版本、输入图与配置均写在[实验说明](../examples/ontology/README.md)中。

将“每张工单必须有且仅有一个目标设备”直接写成 OWL 数量公理，并期待缺字段时报错，是初学者常见误区。[OWL 2 Primer](https://www.w3.org/TR/owl2-primer/)提醒 OWL 并非字段必填校验语言，缺少信息常被视为未知。若要对当前发布的数据集检查缺少目标的工单，应明确数据范围并使用 SHACL 或应用校验；第 7 章会实际运行它。模型的形式化程度应由目标能力问题决定，不能为了炫示表达力堆叠公理。

## 6.3　用 SPARQL 回答五个能力问题

### 6.3.1　读懂一个最简单的图模式

[SPARQL 1.1 查询语言规范](https://www.w3.org/TR/sparql11-query/)定义了对 RDF 图作模式匹配、过滤等操作。CQ-01 的查询在[queries/cq01.rq](../examples/ontology/queries/cq01.rq)中，核心是找同时满足“是设备”和“位于 `PRJ-01`”的节点，再取它的源记录 ID：

```sparql
PREFIX ob: <https://example.org/ontology-book/>
SELECT ?id WHERE {
  ?asset a ob:Equipment ;
         ob:inProject ob:PRJ-01 ;
         ob:recordId ?id .
}
ORDER BY ?id
```

它返回 `EQ-17`、`EQ-18`。`CMP-17` 不会出现，因为当前实例图把它写成 `Component`，且“安装于设备”与“位于项目”是两条不同关系。这也说明，概念模型中区分类和关系的决定，最后会直接影响查询答案。

还要留意这条查询**只投影 `?id`，没有返回匹配到的节点 `?asset`**。在本书单一来源、每台设备恰有一个不同 `recordId` 的固定样本中，这样做便于与 JSON 基线比较；它不是跨源身份查询。运行[来源编号与节点 IRI 的隔离对照](../examples/ontology/check_record_id_projection.py)：

```bash
.venv/bin/python examples/ontology/check_record_id_projection.py --check
```

脚本只在内存副本里增加另一个来源命名空间的设备节点 `https://example.org/source-b/equipment/EQ-17`，给它同一个项目关系和字面量 `recordId "EQ-17"`。原样 CQ-01 于是返回 `EQ-17`、`EQ-17`、`EQ-18`；若改成 `SELECT DISTINCT ?id`，只剩 `EQ-17`、`EQ-18`，**重复行消失，但来源冲突没有解决**。把投影改为 `SELECT ?asset ?id`，才能同时看到 `ob:EQ-17` 与新节点两个不同 IRI 共用一个局部编号。[逐项结果](../examples/ontology/record-id-projection-results.json)保留了三种输出，主图仍是原来的 64 条三元组。[SPARQL 1.1](https://www.w3.org/TR/sparql11-query/#mod-projection)说明投影会丢弃未选变量，[`DISTINCT`](https://www.w3.org/TR/sparql11-query/#mod-distinct)只处理结果行重复。

这也**不能反向断定它们是两台现实设备**：[OWL 2 Primer](https://www.w3.org/TR/owl2-primer/#IndividualEquality)明确不假定不同名称必指不同个体。两个 IRI 可能是同一设备的跨源称呼，也可能是两个来源分别复用 `EQ-17`；本实验没有足够证据决定。接入真实系统时，应同时保留节点 IRI、编号的分配方与作用域、来源记录和有效时间，再按第 4 章的身份规则及第 9 章的审核流程核对；不能仅凭同一个字面量写 `owl:sameAs`，也不能靠 `DISTINCT` 当作已完成对齐。[OpenRefine 的协调文档](https://openrefine.org/docs/manual/reconciling)也把匹配结果交给人复核，并指出“直接把现有值用作标识符”不会向目标服务核验该 ID 是否存在；这里引用的是其工具行为与审核启示，不表示本书运行了 OpenRefine。

若问题换成“当前样本中，哪些组件安装在 `PRJ-01` 的设备上”，可以沿两条已有关系作一次查询，而不新增领域事实。[SPARQL 1.1 属性路径](https://www.w3.org/TR/sparql11-query/#propertypaths)用 `/` 连接依次经过的谓词；在此图上，`?component ob:installedOn/ob:inProject ob:PRJ-01` 找到 `CMP-17`。这只能说明**按当前两条记录可导航到它**，并不等于图里已有 `CMP-17 ob:inProject ob:PRJ-01`，更不能确认该组件在真实企业已进入项目任务范围。安装关系和项目范围若随时间变化，查询还要取得同一业务时点的两条有效记录。

运行[关系路径与错误直连对照](../examples/ontology/check_relation_path.py)：

```bash
.venv/bin/python examples/ontology/check_relation_path.py --check
```

在原图上，路径查到 `CMP-17`，直接查组件的 `inProject` 却为空；即使先运行本书锁定的 OWL-RL，CQ-01 仍只有两台设备。脚本随后**只在内存副本**误加 `CMP-17 ob:inProject ob:PRJ-01`：未推理时 CQ-01 仍按显式设备类型返回两台；展开后多出 `CMP-17`。原因是当前本体把 `inProject` 的 `rdfs:domain` 定为 `Equipment`；[RDF Schema 1.1](https://www.w3.org/TR/rdf-schema/#ch_domain)规定使用这个谓词的主语会被推为该类。[逐项结果](../examples/ontology/relation-path-results.json)显示 `CMP-17` 因错误直连得到设备类型，并被原样的 CQ-01 查出。这里没有声明 `Component` 与 `Equipment` 互斥，因而不能把它写成已发现逻辑冲突；问题是作者设定的类型边界和能力问题被错误断言污染。查询路径、受控发布的新关系、推理后的类型是三种不同产物，不能为方便导航就混写成同一条边。

CQ-03 的查询要求工单是 `WorkOrder`、目标为 `EQ-17`、状态为 `open`，并从负责人节点取人员 ID。第 3 章已经说明，在当前样本中 `open` 暂作为“未关闭”的操作化定义；若加入更多状态，查询和预期样例都要改变。SPARQL 能忠实执行写下的条件，但不会自己判断新状态属于哪一组。

### 6.3.2　用日期与状态排除“修订号最新”的错误答案

CQ-02 的[实际查询](../examples/ontology/queries/cq02.rq)要求修订版适用于 `EQ-17`、状态为 `approved`、有生效日，并对 2026-03-05 作区间比较。它把截止日作为可选字段，若没有截止日，按本案例约定暂不排除；若有截止日，查询日必须早于它。

```sparql
PREFIX ob: <https://example.org/ontology-book/>
PREFIX xsd: <http://www.w3.org/2001/XMLSchema#>
SELECT ?id WHERE {
  ?revision a ob:ProcedureRevision ;
            ob:appliesToAsset ob:EQ-17 ;
            ob:status "approved" ;
            ob:effectiveFrom ?start ;
            ob:recordId ?id .
  OPTIONAL { ?revision ob:effectiveUntil ?end . }
  FILTER (?start <= "2026-03-05"^^xsd:date)
  FILTER (!BOUND(?end) || "2026-03-05"^^xsd:date < ?end)
}
ORDER BY ?id
```

结果只有 `PROC-07@r2`。`r1` 的截止日已到，`r3` 仍是草稿。这里的比较是 SPARQL 对显式日期字面量的查询行为，不是 OWL 推理。对 `r2` 而言，“没有截止日”只指**本次选定图没有该三元组**，不能据此断言受控规程永久有效；第 12 章用[只补一条截止日的隔离反例](../examples/full_case/pipeline-results.json)检验这一点。若数据出现两个已批准且同时生效的修订版，查询会把两者都返回；它不会偷偷挑编号大的版本。后续应由校验规则或业务负责人处理重叠是否允许的问题。

这条查询还暗含另一项**单条记录的输入前提**：源 JSON 为每个修订版只留一个 `effective_until` 字段，但 RDF 图允许同一修订版出现多个不同的截止日。运行[双截止日独立对照](../examples/ontology/check_cq02_endpoint_multivalue.py)可观察：在 `r2` 上同时写 3 月 4 日与 3 月 10 日，3 月 5 日查询仍只返回一次 `r2`，较早的绑定被过滤、较晚的绑定留下；若写 3 月 10 日与 3 月 20 日，原样查询返回两行相同的 `r2`。两组日期均晚于 `r2` 的 3 月 1 日生效起日，因此该反例不依赖起止日倒置。本书现有 SHACL 形状在两种输入上都通过。[SPARQL 1.1 的 OPTIONAL 示例](https://www.w3.org/TR/sparql11-query/#optionals)表明一个可选模式可产生多组绑定，[`DISTINCT` 说明](https://www.w3.org/TR/sparql11-query/#mod-distinct)则区分原样与去重结果。给查询加 `DISTINCT` 只能隐藏重复行，不能判定两个截止日哪个有效。

对照脚本还**仅在内存中的形状副本**为已标为 `ApprovedRevision` 的记录增加 `effectiveUntil sh:maxCount 1`：两个双日期输入各报一条数量违规，原主图仍通过。[SHACL 的最大数量约束](https://www.w3.org/TR/shacl/#MaxCountConstraintComponent)支持这种检查方式，但这条候选规则尚未经业务责任人确认，也没有写入本书发布的 `shapes.ttl`。它只检查所选图中该属性的值数；日期先后、跨修订版区间重叠、来源真实性和审批有效性仍是其他问题。[保存的逐项结果](../examples/ontology/cq02-endpoint-multivalue-results.json)与主案例文件分离。

这条查询为**固定验收快照**而写，设备和日期都是查询文本中的常量。第 3 章已经发现固定答案可能掩盖写死实现；这里也一样：调用方即使另传 `EQ-18` 或 2026-02-28，旧查询仍只会问 `EQ-17` 在 2026-03-05 的情况。为展示可复用的问句模板，[参数化版本](../examples/ontology/queries/cq02-parameterized.rq)把设备写为 `?asset`，查询日写为 `?onDate`；[对照脚本](../examples/ontology/check_cq02_parameters.py)使用 RDFLib 7.6.0 的 `Graph.query(initBindings=...)` 给这两个变量绑定 IRI 与 `xsd:date` 字面量。运行：

```bash
.venv/bin/python examples/ontology/check_cq02_parameters.py --check
```

| 提问设备、日期 | 人工预期与 JSON 基线 | 原固定查询即使收到新绑定 | 参数化查询 |
| --- | --- | --- | --- |
| `EQ-17`，2026-03-05 | `r2` | `r2` | `r2` |
| `EQ-18`，2026-03-05 | 空 | `r2` | 空 |
| `EQ-17`，2026-02-28 | `r1` | `r2` | `r1` |

完整 ID 与输入在[保存结果](../examples/ontology/cq02-parameter-results.json)中。这三次只换查询参数，始终查询同一份 64 条显式三元组的图，没有重写 `data.ttl`，也没有启用推理。原固定查询根本未引用 `?asset` 和 `?onDate`，所以传入这两个绑定不会改变它的含义；新查询才实际使用它们。[RDFLib 7.6.0 的 API](https://rdflib.readthedocs.io/en/7.6.0/apidocs/rdflib.graph/)说明了 `initBindings`，但这只是**本地库调用方式**；对标准 SPARQL 查询或远端端点传值时，可按 [SPARQL 1.1 的 `VALUES` 语法](https://www.w3.org/TR/sparql11-query/#inline-data)构造等价输入，并在目标引擎重跑预期。三例只检验设备和日期两个参数，不能证明其他状态、来源或时间历史都正确。

另一个反事实专门检验**源文件中的提问日期会不会自行传到图和查询**。[脚本](../examples/ontology/check_snapshot_context_gap.py)只在内存副本中把顶层 `snapshot_date` 从 2026-03-05 改为 2026-02-28，实体和修订版记录一字不改：

```bash
.venv/bin/python examples/ontology/check_snapshot_context_gap.py --check
```

[保存的逐项结果](../examples/ontology/snapshot-context-gap-results.json)显示，普通 JSON 基线因读取新日期，从 `PROC-07@r2` 变为 `PROC-07@r1`；两次映射出的 RDF 图却仍是同一组 64 条三元组，固定 `cq02.rq` 也仍返回 `r2`。只有把 2026-02-28 **明确绑定给**参数化查询的 `?onDate`，RDF 路径才返回 `r1`。脚本不改源文件或 `data.ttl`，也不运行蕴含。本例的映射没有携带顶层日期，固定查询又明确询问 3 月 5 日，所以它不会随源文件的提问日期自动改变；RDF 本身可以表示这类元数据。实际发布时，应明确提问日期由谁传入、属于哪版输入，并决定是否把案例或数据集层元数据另行发布；即使把日期写入图，查询仍须明确读取它。

CQ-04 只查询哪些修订版记录把 `EQ-18` 列为适用对象，当前结果为空。它只说明实例图中没有匹配三元组；查询本身不检验状态和有效期。[独立内存对照](../examples/case/cq04-scope-results.json)中加入指向 `EQ-18` 的草稿版后，CQ-04 由空变为该版，2026-03-05 的参数化 CQ-02 却仍为空。缺少记录不能从空结果升级为“现实中没有规程”，存在指向关系也不能升级为“当天有效”；这一点在从 JSON 换成 RDF 后没有变。CQ-05 则匹配事件类型、设备、部件和发生日期，得到 `EVT-04`；它不产生复核工单。

截至本书核查时，[SPARQL 1.2 查询语言](https://www.w3.org/TR/sparql12-query/)仍是 W3C 工作草案；本实验使用已发布的 SPARQL 1.1 功能与 RDFLib 7.6.0。若后续加入 1.2 的新功能，必须重新检查标准状态与运行库支持。

### 6.3.3　把五题结果与普通数据基线逐项比对

运行：

```bash
.venv/bin/python examples/ontology/run_queries.py --check
```

脚本加载 `data.ttl`，**不加载本体文件，也不启用推理**，运行五个 `.rq` 文件，再与[人工预期答案](../examples/case/expected-answers.json)逐项比较。本章编写时，五题全部一致：项目设备为 `EQ-17`、`EQ-18`；当前规程版为 `PROC-07@r2`；未关闭工单为 `WO-04`、负责人 `PER-01`；`EQ-18` 的适用规程记录为空；更换事件为 `EVT-04`。[实验说明](../examples/ontology/README.md)也给出一条运行全部检查的命令。第 7 章另用**同一条资产类型查询**比较 OWL-RL 展开前后的内存图，说明查询能看到哪些类型取决于所查图及推理配置；那项对照不改变本节五题的输入。

这一步只验证“当前 JSON → RDF 映射 → SPARQL 查询”的教学链条对五题保留了预期答案。若真实数据来自三个系统，还需要实体对齐、来源与版本检查。若查询正确但源记录错了，实验仍会给出错误的业务结论。第 9 章处理来源和质量；第 10 章才在相同数据和任务条件下比较应用效果。

## 6.4　表示选择与本章边界

RDF/OWL 提供标准化的标识、图数据和语义表达方式，适合本书展示共享术语、查询和蕴含。但不是所有企业问题都要把原始系统改造成 RDF 存储。一种实现是在关系数据库保留主数据，用映射生成图视图；另一种是在图服务中存取实例，保留来源系统作为事实责任方；也可以先用普通数据库和文档化术语解决一个有限问题。具体选择要比较查询要求、已有技术栈、数据更新频率、维护责任和退出成本，而不是从展示形式决定。

本章的限制也很明确：教学图中只有 64 条显式事实三元组；顶层提问日期和区间约定没有进入图，固定 CQ-02 的日期又独立写在查询里；`ApprovedRevision` 类型由映射脚本按状态派生；没有证明源数据真实、规程内容正确或动作获准执行。它的作用是把前几章的业务定义落到可加载、可查询、可核对的最小实现。来源编号反例只检查投影丢失的节点信息，关系路径反例只检查错误断言的局部推理后果；下一章会系统地在同一批文件上运行 OWL-RL 蕴含和 SHACL 校验，看它们与普通查询到底有何不同。

请尝试以下练习：

1. 打开 `cq01.rq`，把项目改为一个不存在的 IRI。解释空结果的含义，并指出它不能证明什么。
2. 在不修改预期答案的前提下，把 `cq02.rq` 的状态条件去掉。预想 `r3` 是否会出现，再根据查询中仍然必需的生效日检查自己的判断。
3. 在 `records.json` 中给 `EQ-18` 增加一份适用修订版，重新生成 `data.ttl`。先手工确定新预期，再更新答案文件、运行基线与查询。不要通过修改预期让错误代码“通过”。
4. 对照[参数化查询结果](../examples/ontology/cq02-parameter-results.json)，解释为何向旧 `cq02.rq` 传入 `asset` 和 `onDate` 仍得到 `r2`。若换用远端 SPARQL 服务，你会怎样明确传入设备 IRI 和日期，并避免把本地 `initBindings` 当成 SPARQL 语法？
5. 对照[快照语境反事实](../examples/ontology/snapshot-context-gap-results.json)，解释只改 `records.json` 顶层的 `snapshot_date` 时，为什么 JSON 基线会变、RDF 图与固定查询却不变。若要把这一问句做成可复用服务，写出源版本、提问日期和查询模板至少应如何一起传递或记录。
6. 运行[关系路径对照](../examples/ontology/check_relation_path.py)。为何属性路径找到 `CMP-17` 不意味着应该把它写成 `inProject` 直连？误加直连后，为什么推理前的 CQ-01 仍是两台，OWL-RL 展开后却多出一个组件？若业务确需“项目涉及的部件”清单，应补哪些语义与来源条件？
7. 运行[来源编号投影对照](../examples/ontology/check_record_id_projection.py)。说明原 CQ-01、`SELECT DISTINCT ?id` 和 `SELECT ?asset ?id` 分别保留或丢失了什么；两个 IRI 与同一个 `recordId` 能否直接证明“同一台”或“两台”？若要给跨源设备清单做稳定链接，至少还须保存哪些标识与审核依据？

### 本章资料

- [W3C：RDF 1.1 Concepts](https://www.w3.org/TR/rdf-concepts/) 与 [RDF 1.1 Turtle](https://www.w3.org/TR/turtle/)：实验采用的稳定 RDF 数据模型和文本语法。
- [W3C：OWL 2 Overview](https://www.w3.org/TR/owl-overview/)、[OWL 2 Primer](https://www.w3.org/TR/owl2-primer/) 与 [OWL 2 Profiles](https://www.w3.org/TR/owl2-profiles/)：语义与选用子集的边界。
- [W3C：SPARQL 1.1 Query Language](https://www.w3.org/TR/sparql11-query/)：五条查询及独立属性路径对照的标准依据。
- [W3C：RDF Schema 1.1](https://www.w3.org/TR/rdf-schema/#ch_domain)：错误直连被推为设备类型时使用的 `rdfs:domain` 语义。
- [RDFLib 7.6.0 `Graph.query` 文档](https://rdflib.readthedocs.io/en/7.6.0/apidocs/rdflib.graph/)与[项目发布页](https://pypi.org/project/rdflib/)：本书选用的 Python 实验库及本地变量绑定接口。
- [OpenRefine：Reconciling](https://openrefine.org/docs/manual/reconciling)：跨源实体协调与标识符核验的实践参照；本书没有依赖或运行它。
- [W3C：RDF 1.2 Concepts](https://www.w3.org/TR/rdf12-concepts/)、[RDF 1.2 Turtle](https://www.w3.org/TR/rdf12-turtle/) 与 [SPARQL 1.2 Query Language](https://www.w3.org/TR/sparql12-query/)：本章核查的仍在推进中的新规范，不作为当前实验已实现能力。
