# 第 13 章　SPARQL：查询知识与发现关系

> 状态：迁移初稿

第 11—12 章建立了 RDF 实例图和本体定义。本章从同一份[概念模型 v0.1](../../examples/shared/case/conceptual-model-v0.1.md)出发，用 SPARQL 把第 3 章的五道能力问题写成可运行查询。查询能够匹配图中显式记录，但不会自动获得语义蕴含、来源审核或业务授权；本章会分别说明这些边界。

这里的关键词是**与业务问句一致**，不是“查询越复杂越可靠”。普通 JSON 与 SPARQL 得到相同答案，只说明这两条指定实现没有改变固定样本的结果；参数变化、空结果、证据范围和权限仍需单独检查。引入本体的价值不能从五题全部通过中自动推出。

## 13.1　用 SPARQL 回答五个能力问题

### 13.1.1　读懂一个最简单的图模式

[SPARQL 1.1 查询语言规范](https://www.w3.org/TR/sparql11-query/)定义了对 RDF 图作模式匹配、过滤等操作。CQ-01 的查询在[queries/cq01.rq](../../examples/03-formalization/ch13-sparql/queries/cq01.rq)中，核心是找同时满足“是设备”和“位于 `PRJ-01`”的节点，再取它的源记录 ID：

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

还要留意这条查询**只投影 `?id`，没有返回匹配到的节点 `?asset`**。在本书单一来源、每台设备恰有一个不同 `recordId` 的固定样本中，这样做便于与 JSON 基线比较；它不是跨源身份查询。运行[来源编号与节点 IRI 的隔离对照](../../examples/03-formalization/ch11-rdf/check_record_id_projection.py)：

```bash
.venv/bin/python examples/03-formalization/ch11-rdf/check_record_id_projection.py --check
```

脚本只在内存副本里增加另一个来源命名空间的设备节点 `https://example.org/source-b/equipment/EQ-17`，给它同一个项目关系和字面量 `recordId "EQ-17"`。原样 CQ-01 于是返回 `EQ-17`、`EQ-17`、`EQ-18`；若改成 `SELECT DISTINCT ?id`，只剩 `EQ-17`、`EQ-18`，**重复行消失，但来源冲突没有解决**。把投影改为 `SELECT ?asset ?id`，才能同时看到 `ob:EQ-17` 与新节点两个不同 IRI 共用一个局部编号。[逐项结果](../../examples/03-formalization/ch11-rdf/record-id-projection-results.json)保留了三种输出，主图仍是原来的 64 条三元组。[SPARQL 1.1](https://www.w3.org/TR/sparql11-query/#mod-projection)说明投影会丢弃未选变量，[`DISTINCT`](https://www.w3.org/TR/sparql11-query/#mod-distinct)只处理结果行重复。

这也**不能反向断定它们是两台现实设备**：[OWL 2 Primer](https://www.w3.org/TR/owl2-primer/#IndividualEquality)明确不假定不同名称必指不同个体。两个 IRI 可能是同一设备的跨源称呼，也可能是两个来源分别复用 `EQ-17`；本实验没有足够证据决定。接入真实系统时，应同时保留节点 IRI、编号的分配方与作用域、来源记录和有效时间，再按第 6—7 章的身份规则及第 16 章的审核流程核对；不能仅凭同一个字面量写 `owl:sameAs`，也不能靠 `DISTINCT` 当作已完成对齐。[OpenRefine 的协调文档](https://openrefine.org/docs/manual/reconciling)也把匹配结果交给人复核，并指出“直接把现有值用作标识符”不会向目标服务核验该 ID 是否存在；这里引用的是其工具行为与审核启示，不表示本书运行了 OpenRefine。

若问题换成“当前样本中，哪些组件安装在 `PRJ-01` 的设备上”，可以沿两条已有关系作一次查询，而不新增领域事实。[SPARQL 1.1 属性路径](https://www.w3.org/TR/sparql11-query/#propertypaths)用 `/` 连接依次经过的谓词；在此图上，`?component ob:installedOn/ob:inProject ob:PRJ-01` 找到 `CMP-17`。这只能说明**按当前两条记录可导航到它**，并不等于图里已有 `CMP-17 ob:inProject ob:PRJ-01`，更不能确认该组件在真实企业已进入项目任务范围。安装关系和项目范围若随时间变化，查询还要取得同一业务时点的两条有效记录。

运行[关系路径与错误直连对照](../../examples/03-formalization/ch14-validation/check_relation_path.py)：

```bash
.venv/bin/python examples/03-formalization/ch14-validation/check_relation_path.py --check
```

在原图上，路径查到 `CMP-17`，直接查组件的 `inProject` 却为空；即使先运行本书锁定的 OWL-RL，CQ-01 仍只有两台设备。脚本随后**只在内存副本**误加 `CMP-17 ob:inProject ob:PRJ-01`：未推理时 CQ-01 仍按显式设备类型返回两台；展开后多出 `CMP-17`。原因是当前本体把 `inProject` 的 `rdfs:domain` 定为 `Equipment`；[RDF Schema 1.1](https://www.w3.org/TR/rdf-schema/#ch_domain)规定使用这个谓词的主语会被推为该类。[逐项结果](../../examples/03-formalization/ch14-validation/relation-path-results.json)显示 `CMP-17` 因错误直连得到设备类型，并被原样的 CQ-01 查出。这里没有声明 `Component` 与 `Equipment` 互斥，因而不能把它写成已发现逻辑冲突；问题是作者设定的类型边界和能力问题被错误断言污染。查询路径、受控发布的新关系、推理后的类型是三种不同产物，不能为方便导航就混写成同一条边。

CQ-03 的查询要求工单是 `WorkOrder`、目标为 `EQ-17`、状态为 `open`，并从负责人节点取人员 ID。第 3 章已经说明，在当前样本中 `open` 暂作为“未关闭”的操作化定义；若加入更多状态，查询和预期样例都要改变。SPARQL 能忠实执行写下的条件，但不会自己判断新状态属于哪一组。

### 13.1.2　用日期与状态排除“修订号最新”的错误答案

CQ-02 的[实际查询](../../examples/03-formalization/ch13-sparql/queries/cq02.rq)要求修订版适用于 `EQ-17`、状态为 `approved`、有生效日，并对 2026-03-05 作区间比较。它把截止日作为可选字段，若没有截止日，按本案例约定暂不排除；若有截止日，查询日必须早于它。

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

结果只有 `PROC-07@r2`。`r1` 的截止日已到，`r3` 仍是草稿。这里的比较是 SPARQL 对显式日期字面量的查询行为，不是 OWL 推理。对 `r2` 而言，“没有截止日”只指**本次选定图没有该三元组**，不能据此断言受控规程永久有效；第 17、21 章用[只补一条截止日的隔离反例](../../examples/projects/project-a/pipeline-results.json)检验这一点。若数据出现两个已批准且同时生效的修订版，查询会把两者都返回；它不会偷偷挑编号大的版本。后续应由校验规则或业务负责人处理重叠是否允许的问题。

这条查询还暗含另一项**单条记录的输入前提**：源 JSON 为每个修订版只留一个 `effective_until` 字段，但 RDF 图允许同一修订版出现多个不同的截止日。运行[双截止日独立对照](../../examples/03-formalization/ch13-sparql/check_cq02_endpoint_multivalue.py)可观察：在 `r2` 上同时写 3 月 4 日与 3 月 10 日，3 月 5 日查询仍只返回一次 `r2`，较早的绑定被过滤、较晚的绑定留下；若写 3 月 10 日与 3 月 20 日，原样查询返回两行相同的 `r2`。两组日期均晚于 `r2` 的 3 月 1 日生效起日，因此该反例不依赖起止日倒置。本书现有 SHACL 形状在两种输入上都通过。[SPARQL 1.1 的 OPTIONAL 示例](https://www.w3.org/TR/sparql11-query/#optionals)表明一个可选模式可产生多组绑定，[`DISTINCT` 说明](https://www.w3.org/TR/sparql11-query/#mod-distinct)则区分原样与去重结果。给查询加 `DISTINCT` 只能隐藏重复行，不能判定两个截止日哪个有效。

对照脚本还**仅在内存中的形状副本**为已标为 `ApprovedRevision` 的记录增加 `effectiveUntil sh:maxCount 1`：两个双日期输入各报一条数量违规，原主图仍通过。[SHACL 的最大数量约束](https://www.w3.org/TR/shacl/#MaxCountConstraintComponent)支持这种检查方式，但这条候选规则尚未经业务责任人确认，也没有写入本书发布的 `shapes.ttl`。它只检查所选图中该属性的值数；日期先后、跨修订版区间重叠、来源真实性和审批有效性仍是其他问题。[保存的逐项结果](../../examples/03-formalization/ch13-sparql/cq02-endpoint-multivalue-results.json)与主案例文件分离。

这条查询为**固定验收快照**而写，设备和日期都是查询文本中的常量。第 3 章已经发现固定答案可能掩盖写死实现；这里也一样：调用方即使另传 `EQ-18` 或 2026-02-28，旧查询仍只会问 `EQ-17` 在 2026-03-05 的情况。为展示可复用的问句模板，[参数化版本](../../examples/03-formalization/ch13-sparql/queries/cq02-parameterized.rq)把设备写为 `?asset`，查询日写为 `?onDate`；[对照脚本](../../examples/03-formalization/ch13-sparql/check_cq02_parameters.py)使用 RDFLib 7.6.0 的 `Graph.query(initBindings=...)` 给这两个变量绑定 IRI 与 `xsd:date` 字面量。运行：

```bash
.venv/bin/python examples/03-formalization/ch13-sparql/check_cq02_parameters.py --check
```

| 提问设备、日期 | 人工预期与 JSON 基线 | 原固定查询即使收到新绑定 | 参数化查询 |
| --- | --- | --- | --- |
| `EQ-17`，2026-03-05 | `r2` | `r2` | `r2` |
| `EQ-18`，2026-03-05 | 空 | `r2` | 空 |
| `EQ-17`，2026-02-28 | `r1` | `r2` | `r1` |

完整 ID 与输入在[保存结果](../../examples/03-formalization/ch13-sparql/cq02-parameter-results.json)中。这三次只换查询参数，始终查询同一份 64 条显式三元组的图，没有重写 `data.ttl`，也没有启用推理。原固定查询根本未引用 `?asset` 和 `?onDate`，所以传入这两个绑定不会改变它的含义；新查询才实际使用它们。[RDFLib 7.6.0 的 API](https://rdflib.readthedocs.io/en/7.6.0/apidocs/rdflib.graph/)说明了 `initBindings`，但这只是**本地库调用方式**；对标准 SPARQL 查询或远端端点传值时，可按 [SPARQL 1.1 的 `VALUES` 语法](https://www.w3.org/TR/sparql11-query/#inline-data)构造等价输入，并在目标引擎重跑预期。三例只检验设备和日期两个参数，不能证明其他状态、来源或时间历史都正确。

另一个反事实专门检验**源文件中的提问日期会不会自行传到图和查询**。[脚本](../../examples/03-formalization/ch13-sparql/check_snapshot_context_gap.py)只在内存副本中把顶层 `snapshot_date` 从 2026-03-05 改为 2026-02-28，实体和修订版记录一字不改：

```bash
.venv/bin/python examples/03-formalization/ch13-sparql/check_snapshot_context_gap.py --check
```

[保存的逐项结果](../../examples/03-formalization/ch13-sparql/snapshot-context-gap-results.json)显示，普通 JSON 基线因读取新日期，从 `PROC-07@r2` 变为 `PROC-07@r1`；两次映射出的 RDF 图却仍是同一组 64 条三元组，固定 `cq02.rq` 也仍返回 `r2`。只有把 2026-02-28 **明确绑定给**参数化查询的 `?onDate`，RDF 路径才返回 `r1`。脚本不改源文件或 `data.ttl`，也不运行蕴含。本例的映射没有携带顶层日期，固定查询又明确询问 3 月 5 日，所以它不会随源文件的提问日期自动改变；RDF 本身可以表示这类元数据。实际发布时，应明确提问日期由谁传入、属于哪版输入，并决定是否把案例或数据集层元数据另行发布；即使把日期写入图，查询仍须明确读取它。

CQ-04 只查询哪些修订版记录把 `EQ-18` 列为适用对象，当前结果为空。它只说明实例图中没有匹配三元组；查询本身不检验状态和有效期。[独立内存对照](../../examples/shared/case/cq04-scope-results.json)中加入指向 `EQ-18` 的草稿版后，CQ-04 由空变为该版，2026-03-05 的参数化 CQ-02 却仍为空。缺少记录不能从空结果升级为“现实中没有规程”，存在指向关系也不能升级为“当天有效”；这一点在从 JSON 换成 RDF 后没有变。CQ-05 则匹配事件类型、设备、部件和发生日期，得到 `EVT-04`；它不产生复核工单。

截至本书核查时，[SPARQL 1.2 查询语言](https://www.w3.org/TR/sparql12-query/)仍是 W3C 工作草案；本实验使用已发布的 SPARQL 1.1 功能与 RDFLib 7.6.0。若后续加入 1.2 的新功能，必须重新检查标准状态与运行库支持。

### 13.1.3　把五题结果与普通数据基线逐项比对

运行：

```bash
.venv/bin/python examples/03-formalization/ch13-sparql/run_queries.py --check
```

脚本加载 `data.ttl`，**不加载本体文件，也不启用推理**，运行五个 `.rq` 文件，再与[人工预期答案](../../examples/shared/case/expected-answers.json)逐项比较。本章编写时，五题全部一致：项目设备为 `EQ-17`、`EQ-18`；当前规程版为 `PROC-07@r2`；未关闭工单为 `WO-04`、负责人 `PER-01`；`EQ-18` 的适用规程记录为空；更换事件为 `EVT-04`。[实验说明](../../examples/03-formalization/README.md)也给出一条运行全部检查的命令。第 14—15 章另用**同一条资产类型查询**比较 OWL-RL 展开前后的内存图，说明查询能看到哪些类型取决于所查图及推理配置；那项对照不改变本节五题的输入。

这一步只验证“当前 JSON → RDF 映射 → SPARQL 查询”的教学链条对五题保留了预期答案。若真实数据来自三个系统，还需要实体对齐、来源与版本检查。若查询正确但源记录错了，实验仍会给出错误的业务结论。第 16 章处理来源和质量；第 18 章才在相同数据和任务条件下比较应用效果。

## 13.2　组合查询

可选匹配、联合查询和过滤器用于表达复杂条件。使用可选匹配时要特别检查空结果和未绑定变量的业务含义。

## 13.3　路径查询

属性路径可以表达反向、序列、替代和重复关系，但路径越长，越需要确认它是否对应真实业务关系。

## 13.4　聚合与子查询

聚合、分组、排序和构造查询适用于统计、报表和数据转换。复杂查询应拆成可测试的步骤。

## 13.5　从能力问题到 SPARQL

先把业务问句拆成图模式和过滤条件，再决定是否需要推理结果，最后用预期答案验证查询。

## 13.6　性能与可维护性

明确数据范围、减少不必要扫描、使用清晰变量名，并为关键查询保存测试。

## 13.7　本章产物与练习

本章产物是由能力问题驱动的 SPARQL 查询及测试结果。练习要求读者把五个能力问题改写成可运行查询，并制造一个错误直连反例。
