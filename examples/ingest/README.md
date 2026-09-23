# 第 9 章：合成来源、候选事实与审核历史

本目录只含本书原创的虚构数据。它模拟两次工单导出、一段规程文本、一份更换事件记录、十一条候选声明和人工审核决策；还把两个 CSV 快照装入临时内存 SQLite，演示一次按来源版本和主键查询后的 RDF 映射。它没有连接外部数据库、OCR、抽取模型、审批系统或企业文档。

从仓库根目录，在第 6—8 章的[固定 Python 环境](../ontology/README.md)中运行：

```bash
.venv/bin/python examples/ingest/verify_ingest.py --check
```

来源审核预期输出：

```text
early: CL-001
current: CL-002, CL-003, CL-005, CL-006, CL-007, CL-008, CL-009, CL-010, CL-011
Current published facts match reviewed claims: 9 triples
```

`early` 是 2026-03-04 10:00 UTC 的**历史审核快照**：`CL-001` 根据旧导出行曾被批准，但把 `WO-04` 错指向 `EQ-18`。`current` 是 2026-03-05 10:00 UTC 的快照：`CL-001` 被撤回，基于更正后行的 `CL-002`、规程文本的 `CL-003` 与 `CL-005`—`CL-007`、事件记录的 `CL-008`—`CL-011` 均已批准；未受来源支持的 `CL-004` 被拒绝。审核时间、规程批准日期、生效日期与事件发生日期分别表示不同的时间，不可混用。

再运行数据库行映射：

```bash
.venv/bin/python examples/ingest/sqlite_mapping.py
```

SQLite 脚本返回 `source_rows: 2`、两条带 `source_key` 的候选映射，以及当前发布目标 `EQ-17`。表的复合主键是 `(source_version, work_order_id)`；同一工单在两个来源快照中的不同 `asset_id` 不代表它真实地转移了设备。脚本只把数据库行映射为候选，仍按审核账本确定当前发布事实。数据库是每次运行时从 CSV 重建的 `:memory:`，退出后消失，不是业务系统的持久库或同步链路。

文件分工：

- [sources/](sources/) 保存原始的合成 CSV 和文档片段；版本文件不覆盖。来源 ID、SHA-256、行号或文本行号和原文见 [claims.json](claims.json)。
- [claims.json](claims.json) 是候选声明与人工决定的教学账本。十一条候选均保留；`approved`、`rejected`、`retracted` 的状态转移附审核时间、审核员和原因。
- [expected-snapshots.json](expected-snapshots.json) 是手工给定的两次预期审核快照，不由脚本自动生成。
- [verify_ingest.py](verify_ingest.py) 核对来源文件哈希、锚点、状态转移、快照与当前[合成基准图](../ontology/data.ttl)中的对应关系；只有当前已批准的事实写入 [accepted-facts.ttl](accepted-facts.ttl)。
- [sqlite_mapping.py](sqlite_mapping.py) 将已校验哈希的两个 CSV 快照装入内存 SQLite，按复合主键查询并映射到 `ob:targetsAsset`；同时核对旧值没有混入当前发布图。它是 Python 写的映射演示，未执行 R2RML。

如果审核过的来源文件内容变化，`--check` 会失败；应保留旧版本、增加新版本，并重新审核关联候选。脚本将设备、部件和事件类型映射为 IRI，将日期映射为 `xsd:date` 字面量，将状态映射为字符串字面量；这些值的类型由[W3C RDF 1.1 Concepts](https://www.w3.org/TR/rdf11-concepts/)区分。脚本只检查文本行的逐字锚点与对象值出现，不从自然语言自动抽取，也不能辨别否定句或证明人工审核正确。`accepted-facts.ttl` 是供下游查询的九条事实，具体来源、审核和撤回历史留在 `claims.json`，使用时必须一起保存和展示。这里以显式记录 ID 对齐；真实数据仍需处理跨系统 ID、重名、拆并和历史变更。

本案例借鉴 [W3C PROV-O](https://www.w3.org/TR/prov-o/)区分实体、活动和代理人的思路，但未把账本编码为 PROV-O 图，也没有写 `owl:imports`。真实系统若要使用 PROV-O，应设计源文件版本、抽取活动、审核活动及生成事实间的精确映射，并验证与领域事实图的查询契约。
