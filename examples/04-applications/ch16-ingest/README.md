# 第 16 章：合成来源、候选事实与审核历史

本目录只含本书原创的虚构数据。它模拟两次工单导出、一段规程文本、一份更换事件记录、十一条候选声明和人工审核决策；还把两个 CSV 快照装入临时内存 SQLite，演示一次按来源版本和主键查询后的 RDF 映射。另有一张引用选定 PROV-O 词汇的**旁路来源图**，记录候选与审核历史，不取代当前事实图。它没有连接外部数据库、OCR、抽取模型、审批系统或企业文档。

从仓库根目录，在第 11—15 章的[固定 Python 环境](../../03-formalization/README.md)中运行：

```bash
.venv/bin/python examples/04-applications/ch16-ingest/verify_ingest.py --check
```

来源审核预期输出：

```text
early: CL-001
current: CL-002, CL-003, CL-005, CL-006, CL-007, CL-008, CL-009, CL-010, CL-011
Current published facts match reviewed claims: 9 triples
```

`early` 是 2026-03-04 10:00 UTC 的**历史审核快照**：`CL-001` 根据旧导出行曾被批准，但把 `WO-04` 错指向 `EQ-18`。`current` 是 2026-03-05 10:00 UTC 的快照：`CL-001` 被撤回，基于更正后行的 `CL-002`、规程文本的 `CL-003` 与 `CL-005`—`CL-007`、事件记录的 `CL-008`—`CL-011` 均已批准；未受来源支持的 `CL-004` 被拒绝。审核时间、规程批准日期、生效日期与事件发生日期分别表示不同的时间，不可混用。

来源定位的边界可单独复现：

```bash
.venv/bin/python examples/04-applications/ch16-ingest/check_locator_bounds.py --check
```

[保存结果](locator-bounds-results.json)显示，原始 `CL-002` 的 CSV 源行 2 与 `CL-007` 的文本行 6 通过；在内存副本中改成 CSV 表头行 1、文本行 0、越界值或布尔值等八种错误定位均被拒绝。修复前这两个特殊错误值会产生 Python `-1` 索引，误取末记录／末行，因此即使内容刚好相同，也不能作为正确来源锚点。脚本只处理本例“一行表头、每条数据记录占一行”的合成 CSV；它不是通用 CSVW 解析器。定位得到原文不等于审核原文支持候选的业务关系，下面的否定句反例专门检查这个更深的边界。

审核历史的完整性与“某时点的发布视图”分开检查：

```bash
.venv/bin/python examples/04-applications/ch16-ingest/check_review_suffix.py --check
```

[保存结果](review-suffix-results.json)在不改主账本的副本里给 `CL-002` 增加 3 月 6 日的合法撤回：3 月 5 日视图仍为 `approved`，撤回后为 `retracted`。再在这个未来后缀中附加非法再次批准、倒序时间或缺审核员，当前时点查询也会拒绝账本。旧快照函数在第一条未来决定处停止，原会漏掉更后面的错误；现在它扫描全序列验证，只用截至提问时点的决定计算状态。这里是本书自己的审核规则，不是通用 PROV 一致性验证或持久化事件存储。

若要观察两次快照之间的发布资格变化，运行 `.venv/bin/python examples/shared/maintenance-review/check_review_timeline.py --check`。它在五个审核时点重建教学查询图：业务查询日固定为 3 月 5 日，09:16:30 前 CQ-02 为空，此后才返回 `r2`；`CL-007` 所记的 2 月 27 日是规程文本中的批准日期，直到 09:17 才作为本书的已审声明发布。账本没有候选生成／入库时间或数据库系统时间，故该实验不能回答候选第一次被系统看见的时刻。

再运行数据库行映射：

```bash
.venv/bin/python examples/04-applications/ch16-ingest/sqlite_mapping.py
```

SQLite 脚本返回 `source_rows: 2`、两条带 `source_key` 的候选映射，以及当前发布目标 `EQ-17`。表的复合主键是 `(source_version, work_order_id)`；同一工单在两个来源快照中的不同 `asset_id` 不代表它真实地转移了设备。脚本只把数据库行映射为候选，仍按审核账本确定当前发布事实。数据库是每次运行时从 CSV 重建的 `:memory:`，退出后消失，不是业务系统的持久库或同步链路。

再检查来源图投影：

```bash
.venv/bin/python examples/04-applications/ch16-ingest/prov_projection.py --check
```

结果应为四个来源版本、十个源行/文本行片段、十一条候选、十二次审核、三名虚构审核员、历史曾发布十条、其中撤回一条、当前九条。脚本同时比较[来源图](provenance.ttl)与 JSON 账本、[当前事实图](accepted-facts.ttl)与当前审核快照；十一条被 `rdf:Statement` 描述的候选业务三元组，**一条也不在来源图中直接断言**。`CL-004` 的错误候选仍可审计，却没有发布实体；`CL-001` 的旧发布实体被撤回活动失效。用“没有看到失效关系”筛选当前项只在本例**审核账本完整**的约定下成立，不是开放世界中的通用真值判断。

文件分工：

- [sources/](sources) 保存原始的合成 CSV 和文档片段；版本文件不覆盖。来源 ID、SHA-256、行号或文本行号和原文见 [claims.json](claims.json)。
- [claims.json](claims.json) 是候选声明与人工决定的教学账本。十一条候选均保留；`approved`、`rejected`、`retracted` 的状态转移附审核时间、审核员和原因。
- [expected-snapshots.json](expected-snapshots.json) 是手工给定的两次预期审核快照，不由脚本自动生成。
- [verify_ingest.py](verify_ingest.py) 核对来源文件哈希、合法范围内的锚点、完整审核序列、快照与当前[合成基准图](../../shared/ontology/data.ttl)中的对应关系；只有当前已批准的事实写入 [accepted-facts.ttl](accepted-facts.ttl)。[check_locator_bounds.py](check_locator_bounds.py)以八组不写盘的错误定位验证边界；[check_review_suffix.py](check_review_suffix.py)检验未来审核后缀不被历史视图漏掉。
- [sqlite_mapping.py](sqlite_mapping.py) 将已校验哈希的两个 CSV 快照装入内存 SQLite，按复合主键查询并映射到 `ob:targetsAsset`；同时核对旧值没有混入当前发布图。它是 Python 写的映射演示，未执行 R2RML。
- [prov_projection.py](prov_projection.py) 根据同一账本生成并核对 [provenance.ttl](provenance.ttl)。它使用 W3C PROV-O 的 `Entity`、`Activity`、`Agent`、衍生、使用、生成和失效等术语，以及 RDF 1.1 的声明重述词汇；`ob:rowNumber`、`ob:lineNumber`、`ob:sourceQuote`、`ob:reviewState`、`ob:reviewReason` 是本书在此图中的局部元数据谓词。没有下载或 `owl:imports` 导入第三方本体文件。

如果审核过的来源文件内容变化，`--check` 会失败；应保留旧版本、增加新版本，并重新审核关联候选。脚本将设备、部件和事件类型映射为 IRI，将日期映射为 `xsd:date` 字面量，将状态映射为字符串字面量；这些值的类型由[W3C RDF 1.1 Concepts](https://www.w3.org/TR/rdf11-concepts/)区分。脚本只检查文本行的逐字锚点与对象值出现，不从自然语言自动抽取，也不能辨别否定句或证明人工审核正确。`accepted-facts.ttl` 是供下游查询的九条事实；来源、审核和撤回历史保留在 `claims.json`，并投影到 `provenance.ttl`，使用时必须一起保存和展示。这里以显式记录 ID 对齐；真实数据仍需处理跨系统 ID、重名、拆并和历史变更。

可以用一份**与主案例隔离**的反例直接检验上述边界：

```bash
.venv/bin/python examples/04-applications/ch16-ingest/check_negated_source.py --check
```

[脚本](check_negated_source.py)在临时目录分别写入 `适用设备：EQ-18。` 和 `不适用设备：EQ-18。`，给同一条正向适用候选**人为预置** `approved` 审核状态，再复用本目录的来源校验、状态筛选和事实图生成函数。[保存结果](negated-source-results.json)显示两行都通过逐字锚点与对象 ID 检查，且各自生成正向 `PROC-07@r2 → EQ-18`；否定句的发布结果与原文意思相反。脚本没有执行自然语言语义审核，也没有证明人工审核在真实业务中会这样出错。它不修改 `claims.json`、`accepted-facts.ttl` 或 `provenance.ttl`，更不向主案例发布负断言；若要避免这类错误，必须在批准前核对候选关系与原文的肯定、否定、条件和时间范围。

本例直接使用 [W3C PROV-O](https://www.w3.org/TR/prov-o/)的少量词汇 IRI，但没有导入其公理或证明完整 PROV 一致性。[RDF 1.1 Semantics](https://www.w3.org/TR/rdf11-mt/#reification)说明对三元组的重述不蕴含该三元组本身；因此来源图与领域事实图分别保存。真实系统还须设计抽取活动、源文件版本的稳定地址、真实审核身份、跨系统权限和撤回传播，并验证与领域事实图的查询契约。这里的来源文件、审核人及审核决定全是作者编写，图结构正确不等于事实真实。

## 独立的跨系统身份反例

[identity_records.json](identity_records.json)另设三条**约定为物理设备**的同名身份、一个**约定为源记录**的教学 IRI 及两项**作者预置**的审核决定，不计入上述十一条候选声明或九条当前发布事实。先按显示名称形成两个设备候选，再由预置决定选中 `PUMP-A-17`；[identity_reconciliation.py](identity_reconciliation.py)分别运行“未发布同一性”“发布预置审核的 `owl:sameAs`”和“故意错连另一项目的 `PUMP-A-99`”三张内存图，另以两张独立图对照源记录与物理设备。运行：

```bash
.venv/bin/python examples/04-applications/ch16-ingest/identity_reconciliation.py --check
```

[保存的结果](identity-results.json)显示：未连时 `WO-04` 的目标仅有 `EQ-17`；加入审核设定的链接后，还能以 `PUMP-A-17` 读到工单；若错连 `PUMP-A-99`，`WO-04` 的目标和 `PRJ-99` 的资产查询都会多出错误别名。另一个反例把作者为 `examples/shared/case/records.json#/assets/0` 分配的 `ASSET-ROW-17` 当作 `EQ-17` 本身：错误 `sameAs` 让源行进入工单目标，并让设备获得 `SourceRecord` 类型。正常对照只保留“源行描述设备”关系。这两个局部词汇不属于主案例本体。候选产生规则只比较显示名称；相同项目和铭牌是虚构审核理由，不是本程序自动判断同一性的规则。这里没有独立的两套设备台账、真实审核人或撤回后的缓存检查，也没有声称错误链接在缺少额外公理时会导致逻辑不一致。
