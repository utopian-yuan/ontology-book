# 第 11—15 章：RDF、OWL、SPARQL、校验、质量与模块化实验

> 设备检修实验已于 2026-09-24 在 macOS 和 Python 3.12.14 下复核。[固定依赖](../../requirements.txt) · [合成样本](../shared/case/README.md)

第 13 章还收录了两份采购公告的版本对照，可单独复算同一采购包在两个日期的有效条款。[广州公告案例、查询与预期结果](ch13-sparql/notice-versions/README.md)

## 安装与运行

从仓库根目录开始，准备 Python 3.12 环境。以下命令适用于 macOS/Linux；Windows 请使用对应的虚拟环境 Python 路径。

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

本书验证时使用固定版本：RDFLib 7.6.0、OWL-RL 7.6.2、pySHACL 0.40.1。`requirements.txt` 还固定了当前解析出的传递依赖。若系统有多个 Python，请用 `.venv/bin/python` 执行，避免不知情地使用另一套库。

首次进入[第 11—15 章](../../book/00-如何使用本书.md)时，先分别看实例查询、指定蕴含和基础形状校验：

```bash
.venv/bin/python examples/03-formalization/ch13-sparql/run_queries.py --check
.venv/bin/python examples/03-formalization/ch12-owl/show_inference.py
.venv/bin/python examples/03-formalization/ch14-validation/validate_shapes.py
```

完成基础阅读后，再运行 `.venv/bin/python examples/03-formalization/verify_all.py` 检查本目录的进阶对照。它不能用一个通过的退出码代替逐项解释结果。

第 3 章另有[只改内存输入的 CQ-04 范围对照](../shared/case/check_cq04_scope.py)：新增指向 `EQ-18` 的草稿或未来生效修订版，当前 `cq04.rq` 会返回该记录，按日期绑定的 `cq02-parameterized.rq` 仍为空；详见[保存结果](../shared/case/cq04-scope-results.json)。它检验问句与查询条件是否一致，不改本目录的 `data.ttl`。

预期的汇总输出：

```text
JSON baseline: 5/5
Five local modules match ontology.ttl: 109 triples
RDF mapping matches JSON: 64 triples
SPARQL queries: 5/5
CQ-01 identity projection: same local ID hides two node IRIs; DISTINCT hides the repeated row
CQ-02 parameters: fixed query ignores new inputs; bound query follows asset and date
CQ-02 endpoints: two dates can leave one answer or duplicate it; temporary maxCount detects both
Snapshot context: changed source date leaves graph and fixed query unchanged
OWL-RL entailments: 2/2
Retraction/materialization: stale inverse persists; clean rebuild follows current supports
Relation path: component is found by query; false direct edge changes its type and CQ-01
Negative assertion contrast: missing, rejected, explicit, and same-pair cases differ
CQ/model contrast: instance answers stay 5/5; Asset entailment disappears
Revision link: CQ-02 and current shapes pass after one deletion; candidate shape catches it
Qualified applicability: direct dates mispair; relation records select correctly
Class mapping strength: subclass is one-way; equivalence also types review as maintenance
Separate witnesses: split processes satisfy the demo OWL class, not a shared witness
SKOS topic path finds both resources; OWL subclass types only the revision
Local OWL import closure: 3 documents; missing import rejected
Local OWL import lock: 3 documents; same-version content drift rejected
SHACL scenarios: 4/4
SHACL status scope: open and closed orders without targets both fail
SHACL conditional policy: six isolated status and target cases match
Functional-property contrast: OWL entails sameAs; raw SHACL flags two values
SHACL subclass paths: data-graph edges apply without pre-inference
SHACL inference-mode contrast: no inference rejects; RDFS inference passes
SHACL ontology input: ordinary instance typing is skipped; data or named individual passes
Disjointness contrast: only wrong target plus temporary axiom reports a conflict
```

`verify_all.py` 是一条集成检查，不隐藏每个步骤。可分别运行：

```bash
.venv/bin/python examples/03-formalization/ch11-rdf/build_graph.py --check
.venv/bin/python examples/03-formalization/ch12-owl/assemble_modules.py --check
.venv/bin/python examples/03-formalization/ch13-sparql/run_queries.py --check
.venv/bin/python examples/03-formalization/ch11-rdf/check_record_id_projection.py --check
.venv/bin/python examples/03-formalization/ch13-sparql/check_cq02_parameters.py --check
.venv/bin/python examples/03-formalization/ch13-sparql/check_cq02_endpoint_multivalue.py --check
.venv/bin/python examples/03-formalization/ch13-sparql/check_snapshot_context_gap.py --check
.venv/bin/python examples/03-formalization/ch12-owl/show_inference.py
.venv/bin/python examples/03-formalization/ch14-validation/check_retraction_materialization.py --check
.venv/bin/python examples/03-formalization/ch14-validation/check_relation_path.py --check
.venv/bin/python examples/03-formalization/ch14-validation/check_negative_assertion.py --check
.venv/bin/python examples/03-formalization/ch14-validation/check_cq_model_gap.py --check
.venv/bin/python examples/03-formalization/ch11-rdf/check_revision_link_gap.py --check
.venv/bin/python examples/03-formalization/ch14-validation/check_applicability_pattern.py --check
.venv/bin/python examples/03-formalization/ch12-owl/check_mapping_strength.py --check
.venv/bin/python examples/03-formalization/ch12-owl/check_separate_witnesses.py --check
.venv/bin/python examples/03-formalization/ch12-owl/check_skos_boundary.py --check
.venv/bin/python examples/03-formalization/ch12-owl/import_demo/verify_imports.py
.venv/bin/python examples/03-formalization/ch12-owl/import_demo/verify_import_lock.py --check
.venv/bin/python examples/03-formalization/ch14-validation/validate_shapes.py
.venv/bin/python examples/03-formalization/ch14-validation/check_work_order_status_scope.py --check
.venv/bin/python examples/03-formalization/ch14-validation/check_conditional_work_order.py --check
.venv/bin/python examples/03-formalization/ch14-validation/check_shacl_subclass.py --check
.venv/bin/python examples/03-formalization/ch14-validation/compare_validation_modes.py --check
.venv/bin/python examples/03-formalization/ch14-validation/check_ontology_instance_scope.py --check
.venv/bin/python examples/03-formalization/ch14-validation/check_disjointness_contrast.py --check
.venv/bin/python examples/03-formalization/ch13-sparql/check_revision_conflict.py --check
```

如果修改了 `examples/shared/case/records.json`，先运行 `.venv/bin/python examples/03-formalization/ch11-rdf/build_graph.py` 重新生成 `data.ttl`，再检查预期答案是否需要人工修订。脚本不会在 `--check` 模式下悄悄改写数据。

## 输入与文件分工

- [records.json](../shared/case/records.json)：合成业务记录，第一手教学输入。
- [expected-answers.json](../shared/case/expected-answers.json)：人工确定的五题预期答案，不由 SPARQL 查询自动生成。
- [ontology.ttl](../shared/ontology/ontology.ttl)：本书最小领域本体，含类、关系、类层级、一对逆属性和 26 条原创中文术语定义。
- [modules/](../shared/ontology/modules) 与 [assemble_modules.py](ch12-owl/assemble_modules.py)：第 10 章的五个本地源码模块，检查它们的三元组并集与 `ontology.ttl` 相同；经人工审查后可用 `--write` 重建合并文件。这里没有使用 OWL 的 `owl:imports`。
- [import_demo/](ch12-owl/import_demo) 与 [verify_imports.py](ch12-owl/import_demo/verify_imports.py)：独立的三份原创教学本体，以 `owl:imports` 声明两级依赖；脚本通过固定本地目录取得版本 IRI 对应文档，验证传递闭包、缺失依赖报错和闭包推理。
- [catalog-lock.json](ch12-owl/import_demo/catalog-lock.json) 与 [verify_import_lock.py](ch12-owl/import_demo/verify_import_lock.py)：额外锁定上述三份文件的字节摘要；临时改写一条子类公理而沿用原版本 IRI，展示本体头、文件长度和三元组数量都不能发现的语义变化。
- [reuse-decisions.md](../shared/ontology/reuse-decisions.md)：外部本体候选与当前取舍。第 16 章[来源图](../04-applications/ch16-ingest/provenance.ttl)直接引用部分 PROV-O 术语 IRI；这里的主案例领域本体没有导入或映射外部公理。
- [build_graph.py](ch11-rdf/build_graph.py) 与 [data.ttl](../shared/ontology/data.ttl)：按本书选定的字段把 JSON 映射为 RDF 个体数据；生成图有 64 条显式三元组。顶层 `snapshot_date`、`date_policy`、`case_id` 没有映射为三元组，`synthetic` 只用于输入检查；脚本不是无损 JSON 转换器。
- [queries/](ch13-sparql/queries)：五条固定快照的 SPARQL 能力问题查询，与 CQ-01 至 CQ-05 对应；另有一条[已批准修订版区间重叠审计查询](ch13-sparql/queries/overlapping-approved-revisions.rq)。[run_queries.py](ch13-sparql/run_queries.py) 在**不启用蕴含**的图上运行五题，重叠审计由 `check_revision_conflict.py` 单独运行。
- [check_record_id_projection.py](ch11-rdf/check_record_id_projection.py) 与[保存结果](ch11-rdf/record-id-projection-results.json)：只在内存图新增另一个来源 IRI，却给它与 `EQ-17` 相同的局部 `recordId`；原 CQ-01 出现重复字符串，`DISTINCT` 隐藏重复行，投影节点 IRI 才保留可追查的两个图节点。此例不判定它们是否为同一台现实设备，也不改主数据。
- [cq02-parameterized.rq](ch13-sparql/queries/cq02-parameterized.rq)、[check_cq02_parameters.py](ch13-sparql/check_cq02_parameters.py)与[保存结果](ch13-sparql/cq02-parameter-results.json)：在相同实例图上比较固定查询与绑定设备、日期后的查询。RDFLib 的 `initBindings` 是本地 API；若改用远端 SPARQL 端点，应显式构造 `VALUES` 等标准查询输入并复测。
- [check_cq02_endpoint_multivalue.py](ch13-sparql/check_cq02_endpoint_multivalue.py) 与[保存结果](ch13-sparql/cq02-endpoint-multivalue-results.json)：只在内存图给 `r2` 加两个不同的截止日；原 CQ-02 可能仍只返回一行，也可能返回两行同一 ID，而已发布形状都通过。另在形状副本上试用 `sh:maxCount 1`，不修改主数据或主形状，也不把候选数量规则当作已批准政策。
- [check_snapshot_context_gap.py](ch13-sparql/check_snapshot_context_gap.py) 与[保存结果](ch13-sparql/snapshot-context-gap-results.json)：只在内存中改顶层提问日期，比较 JSON 基线、重新映射的图、固定查询与显式绑定新日期的查询；不改源文件或发布图。
- [show_inference.py](ch12-owl/show_inference.py)：把 `ontology.ttl` 和 `data.ttl` 合并，运行 OWL-RL 前向展开，核对两个新结论；同一条资产类型 SPARQL 查询在展开前返回空列表，展开后返回 `EQ-17`、`EQ-18`。另展示错误目标关系如何通过 `rdfs:range` 推出误导性的类型。
- [check_negative_assertion.py](ch14-validation/check_negative_assertion.py) 与[保存结果](ch14-validation/negative-assertion-results.json)：在互不影响的图中比较主图缺失、`CL-004` 候选被拒、针对 `r2 → EQ-18` 的 OWL 2 显式否定、另一版的正向关系以及同一对对象正反并存。脚本核对 RDF 结构，未运行一致性推理，也不把假设否定写入主数据。
- [check_cq_model_gap.py](ch14-validation/check_cq_model_gap.py) 与[保存结果](ch14-validation/cq-model-gap-results.json)：只在内存副本删除 `Equipment rdfs:subClassOf Asset`，证明固定五题的实例答案仍为 5/5，但 `EQ-17 rdf:type Asset` 的指定蕴含消失；本地文件不被改写。
- [check_revision_link_gap.py](ch11-rdf/check_revision_link_gap.py) 与[保存结果](ch11-rdf/revision-link-gap-results.json)：只在内存副本删除 `r2 revisionOf PROC-07`；五题与现有形状仍通过，另用未发布的临时形状检出 `r2` 缺少归属关系。它只说明当前测试覆盖缺口，不裁定真实文档身份或是否应将这项约束纳入正式质量门。
- [check_relation_path.py](ch14-validation/check_relation_path.py) 与[保存结果](ch14-validation/relation-path-results.json)：属性路径能沿组件→设备→项目找到 `CMP-17`，但当前图没有组件→项目的 `inProject` 直连；误把路径结果写成直连后，`rdfs:domain` 在 OWL-RL 展开图中把组件推为设备，CQ-01 多返回一项。错误断言仅加到内存副本。
- [check_applicability_pattern.py](ch14-validation/check_applicability_pattern.py) 与[保存结果](ch14-validation/applicability-pattern-results.json)：独立的假设需求里，同一修订版对两台设备有不同生效起日；日期直接挂在修订版上会错误配对，引入局部 `pat:` 适用记录后能保留各自日期。该模式没有进入主本体或五题查询。
- [check_mapping_strength.py](ch12-owl/check_mapping_strength.py) 与[保存结果](ch12-owl/mapping-strength-results.json)：仅在独立内存图中比较无映射、`MaintenanceEvent rdfs:subClassOf prov:Activity` 和 `owl:equivalentClass`；等价类额外把本例的审核活动推为检修事件。没有导入 PROV-O 公理，也没有把映射写入主本体。
- [check_separate_witnesses.py](ch12-owl/check_separate_witnesses.py) 与[保存结果](ch12-owl/separate-witnesses-results.json)：用本地演示 IRI 重建两个独立 `someValuesFrom` 限制；在同过程、分开且显式不同的过程、缺少输入边三组数据中，对照 OWL-RL 的演示类归属和有限解释的共同过程见证。没有加载 IOF 本体，也不把有限解释的“无共同见证”误写成开放世界下的否定事实。
- [check_skos_boundary.py](ch12-owl/check_skos_boundary.py) 与[保存结果](ch12-owl/skos-boundary-results.json)：以两级原创主题词链和两条资源标引演示 `dct:subject/skos:broader+` 查询扩展，再对照独立 OWL 子类公理的类型蕴含；使用 SKOS、DCMI 的 IRI，但没有加载外部词汇公理或改变主案例。
- [shapes.ttl](../shared/ontology/shapes.ttl)：按特定数据范围写出的 SHACL 形状；[validate_shapes.py](ch14-validation/validate_shapes.py) 使用 `inference="none"` 分别验证正确、缺目标、目标类型错误及修正后的样本。
- [check_functional_vs_max_count.py](ch14-validation/check_functional_vs_max_count.py) 与[保存结果](ch14-validation/functional-vs-maxcount-results.json)：仅在内存图里给 `WO-04` 加第二个目标、临时函数属性和相异声明；对照未展开图上的 `sh:maxCount` 违规、OWL-RL 的 `sameAs` 蕴含及实现特定冲突诊断。主本体不变，不证明两个教学 ID 的现实身份。
- [check_shacl_subclass.py](ch14-validation/check_shacl_subclass.py) 与[保存结果](ch14-validation/shacl-subclass-results.json)：在不做预推理、也不传额外本体图时，分别把子类边放在数据图、形状图或两者都不放，检查 `sh:class` 与 `sh:targetClass` 的结果；主案例文件不被改写。
- [compare_validation_modes.py](ch14-validation/compare_validation_modes.py) 与[保存结果](ch14-validation/validation-mode-results.json)：先用不带蕴含的 SPARQL 直接查出错误工单的目标 `CMP-17`，再在相同的错误输入、本体和形状上只改变推理设置；检查 `inference="none"` 报 1 条类型违规，而 `inference="rdfs"` 因值域蕴含通过。
- [check_ontology_instance_scope.py](ch14-validation/check_ontology_instance_scope.py) 与[保存结果](ch14-validation/ontology-instance-scope-results.json)：用同一份合成工单比较目标类型只在额外本体图中、明确写入数据图中，以及在额外本体图中同时标为 `owl:NamedIndividual` 三种放置方式；固定 pySHACL 0.40.1、`inference="none"` 和形状，不改主案例文件。
- [check_disjointness_contrast.py](ch14-validation/check_disjointness_contrast.py) 与[保存结果](ch14-validation/disjointness-contrast-results.json)：在内存图中比较正确／错误目标、加入／不加入临时 `Component owl:disjointWith Equipment` 的四种组合。锁定的 OWL-RL 库只在“错误目标＋互斥公理”时生成一条指向 `CMP-17` 的错误诊断；主本体不含这条待领域确认的公理。

所有 `https://example.org/ontology-book/` IRI 都是教学标识，不代表公开服务或真实业务对象。`data.ttl` 只包含实例图；`ontology.ttl` 与形状图单独存放，便于观察不同机制的输入。五个源码文件的本地拆分只检验显式三元组是否保留；独立的 `import_demo/` 检验的是**本书原创文档经离线目录映射形成的导入闭包及本地内容锁定**，不证明远端 IRI 可访问、原始发布者可信或已经导入第三方本体公理。第 16 章的词汇引用则不经过这个导入解析器。

## 应看到什么，以及不能推出什么

五条 SPARQL 查询的结果应与普通 JSON 筛选一致：项目有 `EQ-17`、`EQ-18`；2026-03-05 适用规程是 `PROC-07@r2`；未关闭工单是 `WO-04`；当前样本没有修订版记录指向 `EQ-18`；更换事件是 `EVT-04`。这证明两种表示在五个约定问题上结果一致，**不证明本体提高了准确率**。

CQ-01 的输出是 `recordId` 字面量，不是节点 IRI。隔离对照新增第二个 IRI 并重复使用局部编号后，原查询返回两个 `EQ-17`；`DISTINCT` 后只看见一个字符串；同时返回 `?asset` 才能看到两个图节点。实验保留了“它们也许指同一现实对象”的开放问题，须凭来源作用域与审核证据决定，不能把去重当成实体对齐。

五题中的 `cq02.rq` 明写设备与日期，只适合当前验收快照。参数对照把提问改为 `EQ-18` 或 2026-02-28：旧查询即使收到两个未使用的绑定仍返回 `r2`，新查询分别返回空和 `r1`，与 JSON 基线及人工预期一致。对照没有改变来源记录、已发布图或推理配置；它只证明本地固定版本下这两个查询参数确实参与筛选。

双截止日对照检验了另一项输入前提：JSON 的 `effective_until` 是单字段，但 RDF 图不天然禁止两个不同值。若一值在查询日前、一值在查询日后，`OPTIONAL` 的两组绑定经筛选后留下一个答案；若两值都在查询日后，原查询产生两行同一 ID。`SELECT DISTINCT` 能去掉重复行，却不能替来源方决定哪一天是正确截止日。当前形状没有该属性的数量约束；临时 `sh:maxCount 1` 只在选定图中报告这两种多值输入，不处理日期顺序、跨版重叠或来源审核。

快照语境反事实进一步只修改 `records.json` 的内存副本中顶层 `snapshot_date`：JSON 基线跟随日期从 `r2` 变为 `r1`，重新映射的实例图却仍为原先的 64 条三元组，固定查询仍答 `r2`；明确给参数化查询绑定新日期才答 `r1`。这说明当前映射覆盖范围和查询输入必须分别核对。它没有演示 RDF 数据集元数据发布，也没有修改主案例的业务事实。

OWL-RL 展开前，图中没有显式三元组“`EQ-17` 是 `Asset`”或“`EQ-17` 关联 `WO-04`”；展开后由 `Equipment` 的上位类与逆属性得到它们。错误目标 `WO-BAD-TYPE → CMP-17` 在本体的 `rdfs:range` 下还会使 `CMP-17` 被推作设备。这是蕴含的结果，不表示输入正确，更不是自动拒收。当前本体没有声明 `Component` 与 `Equipment` 互斥；该实验不声称完成一致性检查。

同一条查询 `?asset a ob:Asset; ob:recordId ?id` 在 OWL-RL 展开前的内存图上没有答案，展开后返回 `EQ-17`、`EQ-18`。脚本改变的是被查询图的内容，**没有**启用 SPARQL 引擎内建的 OWL 蕴含机制；第 13 章的五题仍只查原始 `data.ttl`。因此“查询能否看到推导事实”要同时交代图的版本和推理步骤。

`EQ-18` 没有正向适用记录不等于已知它没有规程；来源行不支持 `CL-004`，也不等于产生一条逻辑否定。只有在假设图明确写入 `owl:NegativePropertyAssertion` 后，才有针对 `PROC-07@r2` 与 `EQ-18` 这一对的否定编码。另一版可以有自己的正向关系，脚本中的另一版还显式声明与 `r2` 不同；同一对的正反断言在 OWL 2 直接语义下不相容。保存结果只验证编码是否出现，**没有**运行完整一致性检查，也不提供“不适用”的现实证据。

类层级反事实把“五题答对”和“模型满足额外的资产视图承诺”分开：删除唯一一条上位类公理后，五题在原样本上的结果全都不变，因为这些查询只匹配显式实例记录；资产类型蕴含却不再成立。这说明只测实例答案会漏掉该模型改动，**不意味着所有能力问题都应改成术语层问句**，也不能凭一次蕴含确认真实设备分类合理。资产视图是否需要把全部设备归为资产，仍须领域负责人决定。

关系路径反例把“查询时沿两条现有关系找到组件”与“发布一条新的项目归属关系”分开。原图上的 `installedOn/inProject` 路径找到 `CMP-17`，直接的组件 `inProject` 结果为空；先对原图运行 OWL-RL，CQ-01 仍只列 `EQ-17`、`EQ-18`。错误分支只多断言 `CMP-17 inProject PRJ-01`，推理后组件因该属性的域被推为 `Equipment`，CQ-01 才把它列进设备清单。未声明设备与组件互斥，所以这不是已检测的逻辑矛盾；它是关系读法被偷换后造成的样本答案污染。脚本没有定义真实项目部件范围，也不证明两条原关系具有同一有效时间或可信来源。

关系实例反例把“修订版的起日”与“修订版对某台设备的适用起日”区分开。若同一 `r2` 对 `EQ-17` 从 3 月 1 日适用、对 `EQ-18` 从 3 月 10 日适用，把两台设备和两个日期分别挂在修订版上会失去配对：3 月 5 日对 `EQ-18` 误报 `r2`，3 月 12 日还会匹配到两个起日。独立的 `pat:Applicability` 记录保留了各自的设备与日期，三条预期在固定内存图上吻合。它只说明这项扩展需求需要更明确的表示，不证明来源审核、截止日或正式模型迁移已完成。

映射强度反例把“术语可能有关联”与“实例集合相同”分开：本例明写的审核活动并非检修；单向子类只让检修实例得到 `prov:Activity` 类型，等价公理还会反向把审核活动归为 `MaintenanceEvent`。这属于本例定义下的错误归类，不是推理器故障或逻辑矛盾。单向关系是否语义成立仍需逐项核对 PROV-O 定义与真实检修实例；脚本只验证当前固定库与两条合成个体的推理方向。

见证差别实验来自[IOF 202603 的公开术语页](https://spec.industrialontologies.org/portal/release/202603/maintenance/MaintenanceWorkOrderRecord.html)提出的问题，但演示类和个体均为本书独立创建。`PROCESS-A owl:differentFrom PROCESS-B` 时，记录分别描述 A、作为 B 的输入，仍被本地 OWL-RL 展开归为演示类；在只含这两项过程与显式边的有限解释里，它没有满足“两条边指向同一过程”的条件。第三组缺少输入边时本地规则不推出演示类，不等于推断输入过程不存在。公开术语页的其他公理和导入闭包没有在此运行。

SHACL 在**不启用推理**的配置中，基础图通过；缺少目标设备的 `WO-BAD-MISSING` 违反最小数量；指向部件的 `WO-BAD-TYPE` 违反 `sh:class`；把同一示例工单改为指向已登记设备后通过。验证报告只证明这些输入图对当前形状的符合情况。尤其 `EQ-18` 没有规程记录，但形状没有要求每台设备都必须有规程，因为当前案例尚未获得“资产清单和规程库完整”的承诺。

[工单状态范围对照](ch14-validation/check_work_order_status_scope.py)另在两份隔离内存图中增加同一份缺目标的 `WO-STATUS-SCOPE`，只把状态分别写为 `open` 和 `closed`。运行 `.venv/bin/python examples/03-formalization/ch14-validation/check_work_order_status_scope.py --check`，两次都得到焦点为该工单的一条 `MinCount` 违规；[保存结果](ch14-validation/work-order-status-scope-results.json)说明当前 `sh:targetClass WorkOrder` 对所有输入图中的工单生效，没有按状态选择。“仅未关闭工单必须有目标”仍是一项待领域确认、未并入主形状的业务规则。这个实验没有改动发布的 `data.ttl` 或 `shapes.ttl`。

[另一份隔离的条件形状](ch14-validation/conditional-work-order-shape.ttl)只演示一项**假设政策**：状态须为 `open/closed`，只有 `open` 必须有目标；已填目标仍至多一个且须符合设备类。运行 `.venv/bin/python examples/03-formalization/ch14-validation/check_conditional_work_order.py --check` 并查看[六组结果](ch14-validation/conditional-work-order-results.json)，可比较 `closed` 缺目标通过、`closed` 指向部件失败、状态缺失或未知失败。它使用 2017 年 SHACL Core 的逻辑与属性约束，没有并入主 `shapes.ttl`，也没有领域负责人批准这项政策。

关闭预推理不表示 `sh:class` 只承认直接父类类型。独立对照把 `EQ-17` 的直接类型换成 `Pump`：没有子类边时，`WO-04`、`WO-05` 各报一条类违规；`Pump rdfs:subClassOf Equipment` 在数据图中时两者通过，尽管 `EQ-17 rdf:type Equipment` 仍未出现；相同边只在形状图时仍报错。第二组把缺目标工单改为 `SpecialWorkOrder`：仅当 `SpecialWorkOrder rdfs:subClassOf WorkOrder` 在数据图中，`sh:targetClass WorkOrder` 才选中它并报告缺目标。两组都使用 `inference="none"`，不传 `ont_graph`；具体输入和六项结果见[脚本](ch14-validation/check_shacl_subclass.py)与[保存报告](ch14-validation/shacl-subclass-results.json)。这说明符合当前类形状不等于“权威台账直接登记为设备”，后者仍需另查来源和原始断言。[W3C SHACL 定义](https://www.w3.org/TR/shacl/#shacl-instance)要求用于判断的子类路径处于数据图中。

配置对照实验给 `WO-BAD-TYPE` 同时加载 `ontology.ttl` 与形状图：额外本体的公理在两种配置中都会混入校验图；不启用预推理时仍有 1 条 `sh:class` 违规，启用 RDFS 后，`targetsAsset` 的 `rdfs:range` 把 `CMP-17` 推成 `Equipment`，同一个错误目标于是对**当前形状**通过。脚本另核对了显式图中没有、RDFS 展开后才有的类型三元组。这只说明本实验中验证结果依赖预推理配置，不证明 `CMP-17` 真是设备，也不代表所有校验形状都应关闭推理。

额外本体图也不是普通实例图的完整并集。[独立的放置位置对照](ch14-validation/check_ontology_instance_scope.py)只让 `WO-ONT-REF` 指向 `EQ-ONT`：当 `EQ-ONT a Equipment` 仅作为普通实例断言放在 `ont_graph`，本书锁定的 pySHACL 0.40.1 仍报一条 `sh:class` 违规；将同一类型断言放入数据图即通过；若额外本体图还把它标为 `owl:NamedIndividual`，该版本也会将其类型带入校验图而通过。三组都关闭预推理。[保存报告](ch14-validation/ontology-instance-scope-results.json)记录了焦点节点和约束。这是实现特定的输入处理，不可简化成“额外本体图会并入所有实例”或“完全不带入任何实例”。

互斥对照使用的也是该错误目标，但**只在临时副本**加入 `Component owl:disjointWith Equipment`。干净样本、只加错误目标、只加互斥公理三种输入都没有得到该库的互斥错误诊断；两者同时出现时，`rdfs:range` 推出的设备类型与原有部件类型冲突，OWL-RL 7.6.2 在图中写入一条指明个体和两类的实现特定错误节点。这个局部对照既不证明没有其他逻辑冲突，也不证明互斥公理符合实际业务；[第 14 章](../../book/03-形式化与验证/14-推理、校验与本体测试.md)进一步比较它与 SHACL 的不同报告。

[修订版重叠反事实](ch13-sparql/check_revision_conflict.py)还在内存中增加一条没有独立来源的已批准 `r4`，其生效区间与 `r2` 重叠。[保存结果](ch13-sparql/revision-conflict-results.json)显示 CQ-02 同时返回两项，而当前 SHACL 形状对原始图及反事实图都通过。单独的 SELECT 查询检出 `r2`/`r4` 区间交叠，结果与 Python 对源 JSON 的日期计算一致；相邻不重叠的 `r1`/`r2`、不同文件、不同设备和草稿三个范围对照均不报冲突。它是审计线索，尚未成为 SHACL 形状或经业务批准的“禁止并行”规则；应用把两候选标为冲突待审核，不按排序擅选。日期比较已在锁定的 RDFLib 上验证，迁往别的查询引擎需要重新测试。

导入实验只解析入口文件时有 4 条显式三元组，沿 `application → extension → core` 加载后有 17 条；`EQ-17 rdf:type Asset` 在入口文件单独推理和闭包未推理时都不存在，仅在闭包经过 OWL-RL 展开后出现。移除本地目录中的 `core` 映射会得到明确错误。实验没有真实外部发布物的来源可信度验证、权限判断、Agent 动作，也没有覆盖全部 OWL 2 或 SHACL 特性。若读者换库版本或打开推理预处理，结果可能变化；请先按上面的固定环境重现，再比较配置差异。

内容锁定实验另在临时目录里改写 `core` 的一条子类公理，不触碰仓库原文件。改写前后的版本 IRI、文件长度和显式三元组数量相同，但 `EQ-17 rdf:type Asset` 的推理结果不同；[锁定记录](ch12-owl/import_demo/catalog-lock.json)使本地校验拒绝改写文件。[保存结果](ch12-owl/import_demo/lock-results.json)可供逐项比较。哈希只表明文件是否与这份已审查记录一致，不是签名，也不替代新版本的语义兼容审查。
