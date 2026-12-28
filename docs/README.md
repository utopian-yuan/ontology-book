# 《本体工程》书稿修订

| 想查什么 | 从哪里开始 |
| --- | --- |
| 只看手中题袋，能核对到哪一步？ | [逐章复算与独立作答](tasks/TASK-20261228-逐章复算与独立作答/change.md) · [核对记录](tasks/TASK-20261228-逐章复算与独立作答/evidence.md) |
| 上一版 OE-LAB-01 的三个学习入口如何配合？ | [试读稿范围](tasks/TASK-20261228-主书进阶读本与实验室/change.md) · [检查记录](tasks/TASK-20261228-主书进阶读本与实验室/evidence.md) |
| 如何核对实践篇与主书的对应关系？ | [修订与核验范围](tasks/TASK-20261227-实践篇对读/交付.md) · [14 章对读](../book/practice/README.md) |
| 如何接手七篇 39 章的修订稿？ | [阅读版与实验证据](tasks/TASK-20261226-七篇正式改稿与复验/交付.md) · [全书目录](../book/目录.md) · [实验路线](../examples/实验路线.md) |
| 如何接手六篇 30 章的 643 页版？ | [B+ 当前决定](tasks/TASK-20261216-第六篇综合实战与全书优化/change.md) · [逐章设计](tasks/TASK-20261216-第六篇综合实战与全书优化/design.md) · [执行清单](tasks/TASK-20261216-第六篇综合实战与全书优化/tasks.md) · [实际核对](tasks/TASK-20261216-第六篇综合实战与全书优化/evidence.md#本轮实施记录) |
| 读者在哪里卡住，哪些意见已对照书稿核实？ | [目前问题盘点](plan/目前问题盘点.md) |
| 先改哪里，哪几章要一起动？ | [后续修改总览与重叠范围](plan/后续修改-overlap.md) |
| 这次改版准备怎样做，做到哪一步？ | [全书改版任务](tasks/TASK-20261207-全书改版/change.md) · [首轮样章试改与试读](tasks/TASK-20261207-样章试改与试读/change.md) · [任务目录](tasks/) |
| 这一版书实际改了什么？ | [全书修订记录](changes/CHANGELOG.md) |
| 新增的图放在哪些地方，哪些已经过审读？ | [逐章增图与审读](tasks/TASK-20261208-逐章增图与审读/change.md) |

## 怎样组织一轮改稿

1. 在总览里选一个能单独检验效果的目标。涉及几章可以放进同一任务，顺手发现的勘误也可以随本轮处理。
2. 把 `_templates/task/` 复制到 `tasks/TASK-YYYYMMDD-主题/`，从总览链接到新任务。先写清读者遇到什么问题和怎样算改好，再列改法和执行步骤。
3. 把实际改页、实验输出和读者第一次独立作答的情况记到任务里。改动进入书稿后，在全书修订记录中按日期或版本补一条，点明读者能看到的变化并链接任务。

| 任务里的文件 | 写什么 |
| --- | --- |
| [change.md](_templates/task/change.md) | 改稿目标、范围、验收条件和任务当前状态。要查整轮进度，以这一份为准。 |
| [design.md](_templates/task/design.md) | 读者怎样从题面走到判断，案例、图表和相邻章节怎样配合。 |
| [tasks.md](_templates/task/tasks.md) | 可逐项勾选的编辑、同步与核对动作。 |
| [evidence.md](_templates/task/evidence.md) | 实际检查的版本和位置、观察到的结果，以及仍需试读或复核的问题。 |

书稿、实验和审校资料各有原入口，任务中可以直接引用。[书稿目录](../book/目录.md) · [编写约定](../WRITING.md) · [实验清单](../examples/manifest.json) · [资料核查记录](../references/research-notes.md) · [历次书稿审查](../references/editorial-audit.md)
