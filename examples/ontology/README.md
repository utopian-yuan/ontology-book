# 第 6—8 章：RDF、SPARQL、OWL-RL、SHACL、模块与离线导入实验

> 已于 2026-09-23 在 macOS、Python 3.12.14、[固定依赖](../../requirements-ontology.txt)下运行。使用[合成案例](../case/README.md)，不连接真实企业系统。

## 安装与运行

从仓库根目录开始，准备 Python 3.12 环境。以下命令适用于 macOS/Linux；Windows 请使用对应的虚拟环境 Python 路径。

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements-ontology.txt
.venv/bin/python examples/ontology/verify_all.py
```

本书验证时使用固定版本：RDFLib 7.6.0、OWL-RL 7.6.2、pySHACL 0.40.1。`requirements-ontology.txt` 还固定了当前解析出的传递依赖。若系统有多个 Python，请用 `.venv/bin/python` 执行，避免不知情地使用另一套库。

预期的汇总输出：

```text
JSON baseline: 5/5
Five local modules match ontology.ttl: 109 triples
RDF mapping matches JSON: 64 triples
SPARQL queries: 5/5
OWL-RL entailments: 2/2
Negative assertion contrast: missing, rejected, explicit, and same-pair cases differ
CQ/model contrast: instance answers stay 5/5; Asset entailment disappears
Qualified applicability: direct dates mispair; relation records select correctly
Class mapping strength: subclass is one-way; equivalence also types review as maintenance
SKOS topic path finds both resources; OWL subclass types only the revision
Local OWL import closure: 3 documents; missing import rejected
Local OWL import lock: 3 documents; same-version content drift rejected
SHACL scenarios: 4/4
SHACL subclass paths: data-graph edges apply without pre-inference
SHACL inference-mode contrast: no inference rejects; RDFS inference passes
Disjointness contrast: only wrong target plus temporary axiom reports a conflict
```

`verify_all.py` 是一条集成检查，不隐藏每个步骤。可分别运行：

```bash
.venv/bin/python examples/ontology/build_graph.py --check
.venv/bin/python examples/ontology/assemble_modules.py --check
.venv/bin/python examples/ontology/run_queries.py --check
.venv/bin/python examples/ontology/show_inference.py
.venv/bin/python examples/ontology/check_negative_assertion.py --check
.venv/bin/python examples/ontology/check_cq_model_gap.py --check
.venv/bin/python examples/ontology/check_applicability_pattern.py --check
.venv/bin/python examples/ontology/check_mapping_strength.py --check
.venv/bin/python examples/ontology/check_skos_boundary.py --check
.venv/bin/python examples/ontology/import_demo/verify_imports.py
.venv/bin/python examples/ontology/import_demo/verify_import_lock.py --check
.venv/bin/python examples/ontology/validate_shapes.py
.venv/bin/python examples/ontology/check_shacl_subclass.py --check
.venv/bin/python examples/ontology/compare_validation_modes.py --check
.venv/bin/python examples/ontology/check_disjointness_contrast.py --check
.venv/bin/python examples/ontology/check_revision_conflict.py --check
```

如果修改了 `examples/case/records.json`，先运行 `.venv/bin/python examples/ontology/build_graph.py` 重新生成 `data.ttl`，再检查预期答案是否需要人工修订。脚本不会在 `--check` 模式下悄悄改写数据。

## 输入与文件分工

- [records.json](../case/records.json)：合成业务记录，第一手教学输入。
- [expected-answers.json](../case/expected-answers.json)：人工确定的五题预期答案，不由 SPARQL 查询自动生成。
- [ontology.ttl](ontology.ttl)：本书最小领域本体，含类、关系、类层级、一对逆属性和 26 条原创中文术语定义。
- [modules/](modules/) 与 [assemble_modules.py](assemble_modules.py)：第 8 章的五个本地源码模块，检查它们的三元组并集与 `ontology.ttl` 相同；经人工审查后可用 `--write` 重建合并文件。这里没有使用 OWL 的 `owl:imports`。
- [import_demo/](import_demo/) 与 [verify_imports.py](import_demo/verify_imports.py)：独立的三份原创教学本体，以 `owl:imports` 声明两级依赖；脚本通过固定本地目录取得版本 IRI 对应文档，验证传递闭包、缺失依赖报错和闭包推理。
- [catalog-lock.json](import_demo/catalog-lock.json) 与 [verify_import_lock.py](import_demo/verify_import_lock.py)：额外锁定上述三份文件的字节摘要；临时改写一条子类公理而沿用原版本 IRI，展示本体头、文件长度和三元组数量都不能发现的语义变化。
- [reuse-decisions.md](reuse-decisions.md)：外部本体候选与当前取舍。第 9 章[来源图](../ingest/provenance.ttl)直接引用部分 PROV-O 术语 IRI；这里的主案例领域本体没有导入或映射外部公理。
- [build_graph.py](build_graph.py) 与 [data.ttl](data.ttl)：把 JSON 映射为 RDF 个体数据；生成图有 64 条显式三元组。映射反映本书的建模选择。
- [queries/](queries/)：五条 SPARQL 能力问题查询，与 CQ-01 至 CQ-05 对应；另有一条[已批准修订版区间重叠审计查询](queries/overlapping-approved-revisions.rq)。[run_queries.py](run_queries.py) 在**不启用蕴含**的图上运行五题，重叠审计由 `check_revision_conflict.py` 单独运行。
- [show_inference.py](show_inference.py)：把 `ontology.ttl` 和 `data.ttl` 合并，运行 OWL-RL 前向展开，核对两个新结论；同一条资产类型 SPARQL 查询在展开前返回空列表，展开后返回 `EQ-17`、`EQ-18`。另展示错误目标关系如何通过 `rdfs:range` 推出误导性的类型。
- [check_negative_assertion.py](check_negative_assertion.py) 与[保存结果](negative-assertion-results.json)：在互不影响的图中比较主图缺失、`CL-004` 候选被拒、针对 `r2 → EQ-18` 的 OWL 2 显式否定、另一版的正向关系以及同一对对象正反并存。脚本核对 RDF 结构，未运行一致性推理，也不把假设否定写入主数据。
- [check_cq_model_gap.py](check_cq_model_gap.py) 与[保存结果](cq-model-gap-results.json)：只在内存副本删除 `Equipment rdfs:subClassOf Asset`，证明固定五题的实例答案仍为 5/5，但 `EQ-17 rdf:type Asset` 的指定蕴含消失；本地文件不被改写。
- [check_applicability_pattern.py](check_applicability_pattern.py) 与[保存结果](applicability-pattern-results.json)：独立的假设需求里，同一修订版对两台设备有不同生效起日；日期直接挂在修订版上会错误配对，引入局部 `pat:` 适用记录后能保留各自日期。该模式没有进入主本体或五题查询。
- [check_mapping_strength.py](check_mapping_strength.py) 与[保存结果](mapping-strength-results.json)：仅在独立内存图中比较无映射、`MaintenanceEvent rdfs:subClassOf prov:Activity` 和 `owl:equivalentClass`；等价类额外把本例的审核活动推为检修事件。没有导入 PROV-O 公理，也没有把映射写入主本体。
- [check_skos_boundary.py](check_skos_boundary.py) 与[保存结果](skos-boundary-results.json)：以两级原创主题词链和两条资源标引演示 `dct:subject/skos:broader+` 查询扩展，再对照独立 OWL 子类公理的类型蕴含；使用 SKOS、DCMI 的 IRI，但没有加载外部词汇公理或改变主案例。
- [shapes.ttl](shapes.ttl)：按特定数据范围写出的 SHACL 形状；[validate_shapes.py](validate_shapes.py) 使用 `inference="none"` 分别验证正确、缺目标、目标类型错误及修正后的样本。
- [check_functional_vs_max_count.py](check_functional_vs_max_count.py) 与[保存结果](functional-vs-maxcount-results.json)：仅在内存图里给 `WO-04` 加第二个目标、临时函数属性和相异声明；对照未展开图上的 `sh:maxCount` 违规、OWL-RL 的 `sameAs` 蕴含及实现特定冲突诊断。主本体不变，不证明两个教学 ID 的现实身份。
- [check_shacl_subclass.py](check_shacl_subclass.py) 与[保存结果](shacl-subclass-results.json)：在不做预推理、也不传额外本体图时，分别把子类边放在数据图、形状图或两者都不放，检查 `sh:class` 与 `sh:targetClass` 的结果；主案例文件不被改写。
- [compare_validation_modes.py](compare_validation_modes.py) 与[保存结果](validation-mode-results.json)：在相同的错误输入、本体和形状上只改变推理设置；检查 `inference="none"` 报 1 条类型违规，而 `inference="rdfs"` 因值域蕴含通过。
- [check_disjointness_contrast.py](check_disjointness_contrast.py) 与[保存结果](disjointness-contrast-results.json)：在内存图中比较正确／错误目标、加入／不加入临时 `Component owl:disjointWith Equipment` 的四种组合。锁定的 OWL-RL 库只在“错误目标＋互斥公理”时生成一条指向 `CMP-17` 的错误诊断；主本体不含这条待领域确认的公理。

所有 `https://example.org/ontology-book/` IRI 都是教学标识，不代表公开服务或真实业务对象。`data.ttl` 只包含实例图；`ontology.ttl` 与形状图单独存放，便于观察不同机制的输入。五个源码文件的本地拆分只检验显式三元组是否保留；独立的 `import_demo/` 检验的是**本书原创文档经离线目录映射形成的导入闭包及本地内容锁定**，不证明远端 IRI 可访问、原始发布者可信或已经导入第三方本体公理。第 9 章的词汇引用则不经过这个导入解析器。

## 应看到什么，以及不能推出什么

五条 SPARQL 查询的结果应与普通 JSON 筛选一致：项目有 `EQ-17`、`EQ-18`；2026-03-05 适用规程是 `PROC-07@r2`；未关闭工单是 `WO-04`；当前样本没有 `EQ-18` 的规程记录；更换事件是 `EVT-04`。这证明两种表示在五个约定问题上结果一致，**不证明本体提高了准确率**。

OWL-RL 展开前，图中没有显式三元组“`EQ-17` 是 `Asset`”或“`EQ-17` 关联 `WO-04`”；展开后由 `Equipment` 的上位类与逆属性得到它们。错误目标 `WO-BAD-TYPE → CMP-17` 在本体的 `rdfs:range` 下还会使 `CMP-17` 被推作设备。这是蕴含的结果，不表示输入正确，更不是自动拒收。当前本体没有声明 `Component` 与 `Equipment` 互斥；该实验不声称完成一致性检查。

同一条查询 `?asset a ob:Asset; ob:recordId ?id` 在 OWL-RL 展开前的内存图上没有答案，展开后返回 `EQ-17`、`EQ-18`。脚本改变的是被查询图的内容，**没有**启用 SPARQL 引擎内建的 OWL 蕴含机制；第 6 章的五题仍只查原始 `data.ttl`。因此“查询能否看到推导事实”要同时交代图的版本和推理步骤。

`EQ-18` 没有正向适用记录不等于已知它没有规程；来源行不支持 `CL-004`，也不等于产生一条逻辑否定。只有在假设图明确写入 `owl:NegativePropertyAssertion` 后，才有针对 `PROC-07@r2` 与 `EQ-18` 这一对的否定编码。另一版可以有自己的正向关系，脚本中的另一版还显式声明与 `r2` 不同；同一对的正反断言在 OWL 2 直接语义下不相容。保存结果只验证编码是否出现，**没有**运行完整一致性检查，也不提供“不适用”的现实证据。

类层级反事实把“五题答对”和“模型满足额外的资产视图承诺”分开：删除唯一一条上位类公理后，五题在原样本上的结果全都不变，因为这些查询只匹配显式实例记录；资产类型蕴含却不再成立。这说明只测实例答案会漏掉该模型改动，**不意味着所有能力问题都应改成术语层问句**，也不能凭一次蕴含确认真实设备分类合理。资产视图是否需要把全部设备归为资产，仍须领域负责人决定。

关系实例反例把“修订版的起日”与“修订版对某台设备的适用起日”区分开。若同一 `r2` 对 `EQ-17` 从 3 月 1 日适用、对 `EQ-18` 从 3 月 10 日适用，把两台设备和两个日期分别挂在修订版上会失去配对：3 月 5 日对 `EQ-18` 误报 `r2`，3 月 12 日还会匹配到两个起日。独立的 `pat:Applicability` 记录保留了各自的设备与日期，三条预期在固定内存图上吻合。它只说明这项扩展需求需要更明确的表示，不证明来源审核、截止日或正式模型迁移已完成。

映射强度反例把“术语可能有关联”与“实例集合相同”分开：本例明写的审核活动并非检修；单向子类只让检修实例得到 `prov:Activity` 类型，等价公理还会反向把审核活动归为 `MaintenanceEvent`。这属于本例定义下的错误归类，不是推理器故障或逻辑矛盾。单向关系是否语义成立仍需逐项核对 PROV-O 定义与真实检修实例；脚本只验证当前固定库与两条合成个体的推理方向。

SHACL 在**不启用推理**的配置中，基础图通过；缺少目标设备的 `WO-BAD-MISSING` 违反最小数量；指向部件的 `WO-BAD-TYPE` 违反 `sh:class`；把同一示例工单改为指向已登记设备后通过。验证报告只证明这些输入图对当前形状的符合情况。尤其 `EQ-18` 没有规程记录，但形状没有要求每台设备都必须有规程，因为当前案例尚未获得“资产清单和规程库完整”的承诺。

关闭预推理不表示 `sh:class` 只承认直接父类类型。独立对照把 `EQ-17` 的直接类型换成 `Pump`：没有子类边时，`WO-04`、`WO-05` 各报一条类违规；`Pump rdfs:subClassOf Equipment` 在数据图中时两者通过，尽管 `EQ-17 rdf:type Equipment` 仍未出现；相同边只在形状图时仍报错。第二组把缺目标工单改为 `SpecialWorkOrder`：仅当 `SpecialWorkOrder rdfs:subClassOf WorkOrder` 在数据图中，`sh:targetClass WorkOrder` 才选中它并报告缺目标。两组都使用 `inference="none"`，不传 `ont_graph`；具体输入和六项结果见[脚本](check_shacl_subclass.py)与[保存报告](shacl-subclass-results.json)。这说明符合当前类形状不等于“权威台账直接登记为设备”，后者仍需另查来源和原始断言。[W3C SHACL 定义](https://www.w3.org/TR/shacl/#shacl-instance)要求用于判断的子类路径处于数据图中。

配置对照实验给 `WO-BAD-TYPE` 同时加载 `ontology.ttl` 与形状图：额外本体的公理在两种配置中都会混入校验图；不启用预推理时仍有 1 条 `sh:class` 违规，启用 RDFS 后，`targetsAsset` 的 `rdfs:range` 把 `CMP-17` 推成 `Equipment`，同一个错误目标于是对**当前形状**通过。脚本另核对了显式图中没有、RDFS 展开后才有的类型三元组。这只说明本实验中验证结果依赖预推理配置，不证明 `CMP-17` 真是设备，也不代表所有校验形状都应关闭推理。

互斥对照使用的也是该错误目标，但**只在临时副本**加入 `Component owl:disjointWith Equipment`。干净样本、只加错误目标、只加互斥公理三种输入都没有得到该库的互斥错误诊断；两者同时出现时，`rdfs:range` 推出的设备类型与原有部件类型冲突，OWL-RL 7.6.2 在图中写入一条指明个体和两类的实现特定错误节点。这个局部对照既不证明没有其他逻辑冲突，也不证明互斥公理符合实际业务；[第 7 章](../../book/07-推理约束校验与本体测试.md)进一步比较它与 SHACL 的不同报告。

[修订版重叠反事实](check_revision_conflict.py)还在内存中增加一条没有独立来源的已批准 `r4`，其生效区间与 `r2` 重叠。[保存结果](revision-conflict-results.json)显示 CQ-02 同时返回两项，而当前 SHACL 形状对原始图及反事实图都通过。单独的 SELECT 查询检出 `r2`/`r4` 区间交叠，结果与 Python 对源 JSON 的日期计算一致；相邻不重叠的 `r1`/`r2`、不同文件、不同设备和草稿三个范围对照均不报冲突。它是审计线索，尚未成为 SHACL 形状或经业务批准的“禁止并行”规则；应用把两候选标为冲突待审核，不按排序擅选。日期比较已在锁定的 RDFLib 上验证，迁往别的查询引擎需要重新测试。

导入实验只解析入口文件时有 4 条显式三元组，沿 `application → extension → core` 加载后有 17 条；`EQ-17 rdf:type Asset` 在入口文件单独推理和闭包未推理时都不存在，仅在闭包经过 OWL-RL 展开后出现。移除本地目录中的 `core` 映射会得到明确错误。实验没有真实外部发布物的来源可信度验证、权限判断、Agent 动作，也没有覆盖全部 OWL 2 或 SHACL 特性。若读者换库版本或打开推理预处理，结果可能变化；请先按上面的固定环境重现，再比较配置差异。

内容锁定实验另在临时目录里改写 `core` 的一条子类公理，不触碰仓库原文件。改写前后的版本 IRI、文件长度和显式三元组数量相同，但 `EQ-17 rdf:type Asset` 的推理结果不同；[锁定记录](import_demo/catalog-lock.json)使本地校验拒绝改写文件。[保存结果](import_demo/lock-results.json)可供逐项比较。哈希只表明文件是否与这份已审查记录一致，不是签名，也不替代新版本的语义兼容审查。
