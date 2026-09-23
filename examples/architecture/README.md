# 第 12 章：查询范围、写入校验与架构决策

这里仍只使用第 9 章原创的合成来源、审核账本和旁路来源图；没有启动 RDF 服务器或身份系统。[dataset_scope.py](dataset_scope.py)把早期批准快照、当前批准快照和来源图装进三张不同的**内存命名图**，再用 SPARQL 1.1 `GRAPH` 比较查询范围，并用 SHACL 比较校验范围。运行：

```bash
.venv/bin/python examples/architecture/dataset_scope.py --check
```

预期结果保存在 [dataset-scope-results.json](dataset-scope-results.json)：不写 `GRAPH` 的查询读本例空的默认图，得到空结果；只查 `graph/accepted-current` 时，`WO-04` 的目标是 `EQ-17`；查全部命名图时，还会看到早期曾错误发布在 `graph/accepted-early` 中的 `EQ-18`。`graph/provenance` 里保留旧候选的主语、谓词、宾语描述，却没有直接断言这条旧业务关系。默认图为空只是本脚本的配置，不代表所有 RDF 服务的默认图都为空。

同一脚本还用[教学形状](validation-scope-shapes.ttl)检查 `targetsAsset` 的主语是否只有一个目标。关闭推理的本地 pySHACL 在空默认图上报告合格，但焦点节点为零；只检查当前图时，`WO-04 → EQ-17` 合格；把早期、当前与来源命名图合并检查时，旧 `EQ-18` 与当前 `EQ-17` 使 `WO-04` 出现一条违规。形状用 `sh:targetSubjectsOf` 选择当前输入图中的主语，因此“合格”必须连同焦点节点数和图范围一起读。这个合成对照没有调用 Fuseki；它帮助读者落实[官方 SHACL 端点](https://jena.apache.org/documentation/shacl/)的 `graph=default`、命名图 IRI 与 `graph=union` 选择规则。

上述结果演示的是**查询与校验范围**。图名不验证用户身份，不限制任意查询，也不约束另一个文档库能否向用户展示原件。真实服务必须另行定义并测试：谁能读取当前图、谁能审计历史、能否访问来源片段、是否开放任意 SPARQL、撤回后读缓存何时失效。即使用了[Apache Jena Fuseki 的访问控制能力](https://jena.apache.org/documentation/fuseki2/fuseki-data-access-control)，也须核对实际配置及其图级只读限制；本书没有部署或验证它。

第二个[validation_gate.py](validation_gate.py)复用第 7 章的 `data.ttl`、`shapes.ttl` 和错误／修正工单，对照校验发生在修改当前图之后，还是发生在发布候选图之前。运行：

```bash
.venv/bin/python examples/architecture/validation_gate.py --check
```

预期结果保存在 [validation-gate-results.json](validation-gate-results.json)：先写后验时，SHACL 报告 `WO-BAD-TYPE` 的一条违规，但坏关系仍留在当前内存图；先验候选时，同一错误被拒绝且当前图不变；修正工单通过后才进入当前图。脚本关闭推理，只复制内存图，不使用数据库事务或服务端点，也没有并发写入。它证明此合成样本的**调用时序差异**，不证明任何产品自动阻止所有不合格写入。真实写入门禁还需固定形状与图范围、覆盖每条写入口，并让校验依据与提交具有合适的原子性。

[ADR-001](decision.md)记录了本书选择本地 RDFLib 教学路径的理由、待测的企业候选及退出条件。该记录不替任何组织作生产选型。
