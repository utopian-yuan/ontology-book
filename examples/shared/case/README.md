# 设备检修样本说明

本案例是教学用虚构数据。项目、设备、人员、规程、工单和事件均不指向真实企业。当前文件 [records.json](records.json) 是第 3 章的最小资料快照；它是业务记录示例，尚不是 RDF 本体或知识图谱。后续章节会逐步加入概念模型、本体、实例数据和验证脚本，并说明每次映射和推导的依据。

快照日期为 2026-03-05。日期区间采用起始日包含、截止日不包含的约定。规程“当前适用”须同时满足：指向目标设备、状态为 approved、已经到达生效日、尚未到截止日。这个筛选规则是**案例中的业务要求**，不能仅凭“有一个最新修订号”代替。

当前样本的工单状态只有 `open` 与 `closed`，所以首轮把“未关闭”操作化为 `status == open`。如果以后加入暂停、待验收等状态，必须先重新定义 CQ-03 的范围。若同一设备在同一查询日出现两版已批准且同时生效的规程，基线脚本会列出两版；真实应用应把它作为待核查的冲突，不能静默选修订号更大的版本。

[overlap-revision.json](overlap-revision.json) 是另存的作者编写反事实记录，不属于主快照。第 13 章只把它临时加入内存图检查区间重叠；第 14 章用同一条记录检查已获批提案在候选变为两项后会否被挡住。它标着 `approved` 也不代表有真实规程或独立审批来源。

[revision-history.json](revision-history.json)是另一份独立的作者假设：`r2` 的业务适用截止日被迟录更正，两段记录的 `status` 均保持 `approved`，并未模拟撤销文档批准。它为第 8 章提供两段“系统所知版本”，通过[bitemporal_revisions.py](bitemporal_revisions.py)演示同一个业务日随知晓日期变化而得到不同答案。该脚本只判断这份记录中的 `r2`，空结果不证明别的修订版也不适用；它没有改写 `records.json`，也不是真实源系统审计日志。

[rule-version-contrast.json](rule-version-contrast.json)是第 8 章另一份隔离输入：两版作者自定规则在 4 月 1 日切换；一条更换事件在此前发生、此后才被评估，另一条恰在边界日发生。运行 `python examples/shared/case/rule_version_contrast.py --check` 可复核[保存报告](rule-version-results.json)：前一事件按发生日选 v1、按评估日选 v2，后一事件两种选法均为 v2。这只展示不同选版基准的结果，不确定企业应采用哪一种，未审核规则、验证事件来源或执行任务；主快照的 `EVT-04` 与第 19 章 R-01 未改变。

| 编号 | 问题 | 从当前快照可得的结果 | 边界 |
| --- | --- | --- | --- |
| CQ-01 | 项目 PRJ-01 包含哪些设备？ | EQ-17、EQ-18 | 只反映这份教学快照 |
| CQ-02 | 2026-03-05，设备 EQ-17 当前适用哪版已批准规程？ | PROC-07@r2 | r1 已过期；r3 尚是草稿 |
| CQ-03 | 设备 EQ-17 有哪些未关闭工单，负责人是谁？ | WO-04，PER-01 | WO-05 已关闭 |
| CQ-04 | 哪些规程修订版记录把设备 EQ-18 列为适用对象？ | 当前快照没有记录 | 只查目标关系；不筛批准与生效，也不能由缺失记录断定现实中不存在规程 |
| CQ-05 | 2026-03-04 哪条部件更换事件同时涉及设备 EQ-17 与组件记录 CMP-17？ | EVT-04 | 其他事件类型不入选；“因此必须复核什么”还需要业务规则和行动流程 |

这些结果是对 JSON 快照的直接核对结果。它们不证明 OWL 推理、SHACL 校验、权限控制或真实业务流程已经运行。章节正文会把“已有记录可查”“语义可推导”“数据符合约束”和“获准执行业务动作”逐一分开。

在仓库根目录运行 python examples/shared/case/answer_baseline.py，可以用 Python 标准库复现这五个问题的基础答案。脚本只筛选 JSON 记录；CQ-04 输出空列表的含义是“当前样本没有记录”。

要查看五题各自用了哪些记录和条件，运行 `python examples/shared/case/answer_baseline.py --explain-all --check`，并对照[五题逐条判定报告](cq-explanations.json)。每题列出扫描过的记录、样本字段、条件真值、入选与排除结果，以及最终答案。CQ-01 只扫描设备数组；CQ-03 在本快照中以 `open` 代表未关闭；CQ-04 只检查是否记录了指向 `EQ-18` 的适用关系，不按状态或日期筛选；CQ-05 同时检查 `component_replacement` 事件类型、设备、部件和发生日。报告中的 `source_ref` 只定位本文件里的作者合成记录，SHA-256 只校验输入文件字节；空答案不能证明现实中不存在记录。

[CQ-04 范围对照](check_cq04_scope.py)把一条虚构的 `PROC-18@r1` 分别作为草稿、未来生效的已批准版、当前生效的已批准版加入**独立内存副本**。运行 `python examples/shared/case/check_cq04_scope.py --check` 可核对[保存结果](cq04-scope-results.json)：前两种输入使 CQ-04 返回该修订版，但 2026-03-05 对 `EQ-18` 的参数化 CQ-02 仍为空；最后一种才使两题同答。JSON 与 RDF/SPARQL 逐项一致，主文件没有改动。它检验的是问句中“已记录指向关系”和“已批准且生效”两种条件，不证明真实规程存在、审批有效或源库完整。

[CQ-05 类型对照](check_cq05_type.py)只在两份内存输入中把 `EVT-04` 由部件更换改为普通检查事件，保留设备、组件和发生日。运行 `python examples/shared/case/check_cq05_type.py --check` 可对照[保存结果](cq05-type-results.json)：原样本的 JSON 与 SPARQL 都返回 `EVT-04`，改类型后两者都返回空。这个检查防止固定样本的同一答案掩盖两条实现采用了不同条件；新类型未映射进主案例，也没有检验真实来源或行动权限。

若要专门核对 CQ-02 为什么选 `r2`，运行 `python examples/shared/case/answer_baseline.py --explain-cq02 --check`，可对照[单题逐条判定](cq02-explanation.json)：它列出三个修订版在目标设备、状态、生效起日和截止日四项条件上的结果；`r1` 已到截止日，`r3` 是草稿且无生效起日。`approved_at` 展示但不参与当前筛选。这两份报告都不是源系统审计记录，也不能证明真实规程获批。

第 1 章图 1-5 的[日期对照程序](check_revision_dates.py)复用同一个选版函数。用 Python 3 在仓库根目录运行 `python examples/shared/case/check_revision_dates.py --check`，对照[预期结果](revision-dates-results.json)。从原记录分别复制两份，一份只把 r2 开始日推迟到 3 月 2 日，另一份只把 r1 截止日推迟到 3 月 2 日。3 月 1 日，原记录、第一份和第二份依次选出 r2、空列表、r1 与 r2。3 月 5 日，三者都只选出 r2。程序另取一份副本给 r3 补上开始日，确认 3 月 5 日排除它的原因只剩未获批准。所有变式均在内存中运行，保留原始样本和 CQ-02 报告。

第 3 章另用[输入变化脚本](check_cq02_sensitivity.py)检查 CQ-02 的测试是否只会识别固定答案。在仓库根目录运行 `python examples/shared/case/check_cq02_sensitivity.py --check`，可将[保存结果](cq02-sensitivity-results.json)中的原始 `r2`，与改问 2 月 28 日得到的另一非空答案 `r1`、更换提问设备和只在内存中把 `r2` 改为草稿所得的两个空结果对照。报告逐项显示“永远返回 `r2`”与“永远返回空”能否碰巧通过；二者都无法通过全部四项。该脚本没有改写主快照，不测试真实审批来源、全部日期边界或 OWL 模型。

第 6 章另有一组**不属于主快照**的[压力记录](measurement-records.json)和[数量值对照脚本](measurement_semantics.py)。在仓库根目录运行 `python examples/shared/case/measurement_semantics.py --check`；[保存结果](measurement-results.json)显示 `2.5 MPa` 与 `2500 kPa` 均为 `2 500 000 Pa`，带时区的两个观测时间也指向同一时刻，但只形成可能重复的候选。设计压力是另一种记录角色，较晚的读数是另一时刻，缺单位的记录无法折算。所有值、来源标识和时间均为作者虚构；脚本没有仪表接入、物理量本体导入或真实测量身份确认。
