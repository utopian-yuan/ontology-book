# 第 22 章：查询范围、写入校验与架构决策

下面的命名图实验使用第 16 章原创的合成来源、审核账本和旁路来源图；没有启动 RDF 服务器或身份系统。[dataset_scope.py](../../04-applications/ch17-services/dataset_scope.py)把早期批准快照、当前批准快照和来源图装进三张不同的**内存命名图**，再用 SPARQL 1.1 `GRAPH` 比较查询范围，并用 SHACL 比较校验范围。运行：

```bash
python examples/04-applications/ch17-services/dataset_scope.py --check
```

预期结果保存在 [dataset-scope-results.json](../../04-applications/ch17-services/dataset-scope-results.json)：不写 `GRAPH` 的查询读本例空的默认图，得到空结果；只查 `graph/accepted-current` 时，`WO-04` 的目标是 `EQ-17`；查全部命名图时，还会看到早期曾错误发布在 `graph/accepted-early` 中的 `EQ-18`。`graph/provenance` 里保留旧候选的主语、谓词、宾语描述，却没有直接断言这条旧业务关系。默认图为空只是本脚本的配置，不代表所有 RDF 服务的默认图都为空。

同一脚本还用[教学形状](../../04-applications/ch17-services/validation-scope-shapes.ttl)检查 `targetsAsset` 的主语是否只有一个目标。关闭推理的本地 pySHACL 在空默认图上报告合格，但焦点节点为零；只检查当前图时，`WO-04 → EQ-17` 合格；把早期、当前与来源命名图合并检查时，旧 `EQ-18` 与当前 `EQ-17` 使 `WO-04` 出现一条违规。形状用 `sh:targetSubjectsOf` 选择当前输入图中的主语，因此“合格”必须连同焦点节点数和图范围一起读。这个合成对照没有调用 Fuseki；它帮助读者落实[官方 SHACL 端点](https://jena.apache.org/documentation/shacl/)的 `graph=default`、命名图 IRI 与 `graph=union` 选择规则。

上述结果演示的是**查询与校验范围**。图名不验证用户身份，不限制任意查询，也不约束另一个文档库能否向用户展示原件。真实服务必须另行定义并测试：谁能读取当前图、谁能审计历史、能否访问来源片段、是否开放任意 SPARQL、撤回后读缓存何时失效。即使用了[Apache Jena Fuseki 的访问控制能力](https://jena.apache.org/documentation/fuseki2/fuseki-data-access-control)，也须核对实际配置及其图级只读限制；本书没有部署或验证它。

第二个[validation_gate.py](../../04-applications/ch17-services/validation_gate.py)复用第 14 章的 `data.ttl`、`shapes.ttl` 和错误／已补目标工单，对照校验发生在修改当前图之后，还是发生在发布候选图之前，并增加两份旧快照候选的交错。运行：

```bash
python examples/04-applications/ch17-services/validation_gate.py --check
```

预期结果保存在 [validation-gate-results.json](../../04-applications/ch17-services/validation-gate-results.json)：先写后验时，SHACL 报告 `WO-BAD-TYPE` 的一条违规，但坏关系仍留在当前内存图；先验候选时，同一错误被拒绝且当前图不变；另一份已补目标的 `WO-BAD-MISSING` 通过后才进入当前图，这不是对 `WO-BAD-TYPE` 的原位修复。随后，A 与 B 从相同基线分别为 `WO-RACE` 选择 `EQ-17` 和 `EQ-18`，两个候选各自通过；A 先发布、B 再盲目并入旧候选增量，当前图因同一工单有两个目标而出现一条 `sh:maxCount` 违规。脚本关闭推理，只复制内存图并确定性排列步骤，**没有运行真实并发线程、数据库事务或服务器端点**。它证明此合成样本的时序与交错后果，不证明任何产品自动阻止不合格写入。真实写入门禁还需固定形状与图范围、覆盖每条写入口，并让校验依据与提交具有合适的一致性边界。

第三个[check_reviewed_relational_view.py](../../04-applications/ch17-services/check_reviewed_relational_view.py)复用第 16 章两版 CSV、来源哈希与完整审核账本，把源行、候选声明和审核决定装入临时内存 SQLite；SQL 视图把每条批准决定变成左闭右开的有效区间，查询须显式传入审核观察时点。运行：

```bash
python examples/04-applications/ch17-services/check_reviewed_relational_view.py --check
```

[保存结果](../../04-applications/ch17-services/reviewed-relational-view-results.json)显示：原始源表始终含 `EQ-18` 和 `EQ-17` 两行，未加时点条件的批准区间视图同样含两行；3 月 4 日 10:00 的获审视图取 `CL-001 → EQ-18`，3 月 5 日 09:02 的撤回／更正间隙为空，3 月 5 日 10:00 取 `CL-002 → EQ-17`，最后与当前已发布 RDF 的 `EQ-17` 核对。实验确实执行了 SQLite 视图和时点 SQL 筛选，**没有运行 Ontop、R2RML、虚拟 SPARQL、外部数据库同步、缓存、权限或事务并发**。审核决定由教学 JSON 载入；真实系统必须另定审核身份、决定持久化、版本、事务边界和时点参数来源，并验证虚拟 RDF 映射如何取得这一筛选结果。

[ADR-001](decision.md)记录了本书选择本地 RDFLib 教学路径的理由、待测的企业候选及退出条件。第 17 章另按[设备检修实验的贯通流水线报告](../../shared/maintenance-review/pipeline-results.json)写了两份回答包草案，明确业务查询日、审核视图时点、内部证据候选和撤回后无法确认的状态；它不是脚本输出或真实 API。报告还用同为 10:00、内容不同的两份合成审核账本得到 `r2`／空两种答案，提醒正式回答须绑定确切账本快照与查询规则；本地内容指纹不等于不可变发布版本。该决策记录不替任何组织作生产选型。

## 第 22 章图 22-4 和表 22-11

在仓库或本轮实验包的根目录运行。这里另用三份教室安排和两笔盘点登记。

```bash
python examples/05-engineering/ch21-architecture/check_export.py --check
```

[程序](check_export.py)分别读三份 Turtle。甲、乙各三条三元组，同构且查询结果相同。丙把同一教室拆开，图有四条三元组。再看[保存的结果](check_export.json)中的数量列，比较 0 和缺少数量。程序验证了这批输入上的差异，切换系统时仍须核对标识、时间和业务解释。
