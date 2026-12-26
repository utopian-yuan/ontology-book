# 旧版中文书稿外部审校包（2026 年 12 月 8 日）

本页按当时的 26 章保留。七篇版的章节和交接范围请看[当前目录](../book/目录.md)及[实验路线](../examples/实验路线.md)。

> 供作者邀请审稿人时使用，目前尚待外部试读。审校材料包括拟公开的书稿、随章合成样本与公开公告摘编。原始 Word 选题稿和本地构建产物不在分享范围内。

《本体工程：从业务语义到可信智能系统》此前各版的逐章审读已有记录。2026 年 12 月 8 日改稿现征求领域专家和独立读者的意见，五篇正文共 26 章，另有六个附录。希望审稿人以一个熟悉的业务问题检查三件事。书里给的理由是否足以决定要不要用本体？能否只用必要的对象和关系画出模型？能否找出一条有出处的预期答案，以及一个会使结论改变的反例？请指出第一次无法独立回答的位置。[完整目录](https://github.com/utopian-yuan/ontology-book/blob/43e54aecf3e514996df6b8e2bed3786a56114b7f/book/目录.md) · [书稿清单](https://github.com/utopian-yuan/ontology-book/blob/43e54aecf3e514996df6b8e2bed3786a56114b7f/book/manifest.json) · [实验清单](../examples/manifest.json)

旧第 14 章的检修复盘现收录于共享实验材料，旧第 15 章现为**第 26 章**；当前第 14 章为推理、校验与本体测试，第 15 章为评价模型质量。本审校包统一使用当前编号。

如果审第 13 章，可以用两份广州公告核对查询。先找出被更正的截止时间，再找一条仍沿用原公告的要求。请记下能否从查询结果直接找到对应的原文段落。[公告条款版本案例](../examples/03-formalization/ch13-sparql/notice-versions/README.md)

## 本轮两道首读题

先从本版《如何使用本书》开始，记录第一步点到或翻到哪里。读到表 1-1 时，先遮住下面的推导，写出两份名单和发四月续约通知还缺的事实。另从目录找第 14 章的 SHACL 实验，先预测三轮的日期数、焦点名单和违规数，再打开报告。每题请保留第一份答案、首次停住的原句或图表、是否需要提示，以及哪条证据使自己改了答案。[首次阅读指南](https://github.com/utopian-yuan/ontology-book/blob/43e54aecf3e514996df6b8e2bed3786a56114b7f/book/00-如何使用本书.md) · [本版详细目录](https://github.com/utopian-yuan/ontology-book/blob/43e54aecf3e514996df6b8e2bed3786a56114b7f/book/目录.md)

## 三条独立审校路线

| 审稿视角 | 建议先读 | 请集中回答的问题 |
| --- | --- | --- |
| 本体／知识工程读者 | [第 2 章](https://github.com/utopian-yuan/ontology-book/blob/43e54aecf3e514996df6b8e2bed3786a56114b7f/book/01-理解问题/02-本体的核心概念与工程价值.md)、[第 3 章](https://github.com/utopian-yuan/ontology-book/blob/43e54aecf3e514996df6b8e2bed3786a56114b7f/book/01-理解问题/03-用业务问题定义项目范围.md)、[第 6 章](https://github.com/utopian-yuan/ontology-book/blob/43e54aecf3e514996df6b8e2bed3786a56114b7f/book/02-建立模型/06-概念模型：类、个体与关系.md)、[第 7 章](https://github.com/utopian-yuan/ontology-book/blob/43e54aecf3e514996df6b8e2bed3786a56114b7f/book/02-建立模型/07-身份、标识与实体消歧.md)、[第 14 章](https://github.com/utopian-yuan/ontology-book/blob/43e54aecf3e514996df6b8e2bed3786a56114b7f/book/03-形式化与验证/14-推理、校验与本体测试.md)、[第 16 章](https://github.com/utopian-yuan/ontology-book/blob/43e54aecf3e514996df6b8e2bed3786a56114b7f/book/04-知识与智能应用/16-从文档与数据库构建可信知识.md)和[第 24 章](https://github.com/utopian-yuan/ontology-book/blob/43e54aecf3e514996df6b8e2bed3786a56114b7f/book/05-工程化与治理/24-质量、版本、变更与协同治理.md) | 类、实例、关系及身份是否定义清楚？CQ 与 MQ 的分层是否合理？OWL 蕴含、SHACL 校验、事实审核、权限和动作有没有被混写？已有反例能否推翻过宽的结论？哪些定义应保留为待领域确认？ |
| 业务领域读者 | [第 1 章](https://github.com/utopian-yuan/ontology-book/blob/43e54aecf3e514996df6b8e2bed3786a56114b7f/book/01-理解问题/01-从信息孤岛到可计算语义.md)、[第 3 章](https://github.com/utopian-yuan/ontology-book/blob/43e54aecf3e514996df6b8e2bed3786a56114b7f/book/01-理解问题/03-用业务问题定义项目范围.md)、[第 6—9 章](https://github.com/utopian-yuan/ontology-book/blob/43e54aecf3e514996df6b8e2bed3786a56114b7f/book/目录.md)、[第 19 章](https://github.com/utopian-yuan/ontology-book/blob/43e54aecf3e514996df6b8e2bed3786a56114b7f/book/04-知识与智能应用/19-本体驱动的Agent与受控业务行动.md)和[设备检修实验](../examples/shared/maintenance-review/设备检修实验复盘.md) | “设备／部件”“规程／修订版”“批准／生效／撤回”“未关闭”“更换”在案例中是否有可接受的读法？哪项判断在真实业务里必须问资料责任人？R-01 若要成为正式规则，还缺哪些例外、角色、时点与禁止自动行动的条件？ |
| 独立复现的工程读者 | [设备检修实验](../examples/shared/maintenance-review/设备检修实验复盘.md)、[附录 E](https://github.com/utopian-yuan/ontology-book/blob/43e54aecf3e514996df6b8e2bed3786a56114b7f/book/06-附录/E-实验环境与复现指南.md)和[总入口说明](../examples/shared/maintenance-review/README.md) | 在未使用作者已有虚拟环境的情况下，能否按命令安装固定依赖并得到预期结果？失败时能否定位到输入、配置或脚本？五题的答案与来源覆盖是否容易区分？哪些“通过”只是局部组件检查？ |

所有读者都请看[设备检修实验的逐题来源表](../examples/shared/maintenance-review/设备检修实验复盘.md)：`CQ-01` 两条答案依赖作者基线，`CQ-04` 的空答案不证明现实不存在规程；`CQ-02` 的文本片段 `K03` 用于读者核对展示，未进入动作提案。若上述界线读后仍不清楚，请标出误导你的具体句子。

## 按题试读：先独立作答，再查答案

邀请时由作者固定同一份书稿与代码修订，记下 Git 提交号或归档版本；审稿人可直接选择与自己工作相关的章节。请先在不看[附录 D](https://github.com/utopian-yuan/ontology-book/blob/43e54aecf3e514996df6b8e2bed3786a56114b7f/book/06-附录/D-练习参考答案.md)的情况下作答，再对照正文、保存报告或答案。遇到必须查找、询问或猜测的地方，请记下首次卡住的位置；这比只写“看懂了”更能帮助改稿。下列题目用于发现具体障碍，不是考试，也不能凭少量试读者算出教学质量百分比。

| 试读任务 | 建议读者与入口 | 请独立回答 | 请留下的证据 |
| --- | --- | --- | --- |
| A：日期与证据边界 | 三类读者；第 3、8 章的 CQ-02 和[附录 E 的第一次动手](https://github.com/utopian-yuan/ontology-book/blob/43e54aecf3e514996df6b8e2bed3786a56114b7f/book/06-附录/E-实验环境与复现指南.md#第一次动手先用普通数据回答问题) | 在本书当前快照中，把查询日从 2026-03-05 改为 2026-02-28，`EQ-17` 的规程答案应如何变化？这个结果能否证明 2 月 28 日系统当时看见了同样记录，或证明真实规程已经批准？ | 写出你查到的输入字段、筛选条件和答案；若无法判断，指出导致停顿的原句。运行脚本者另记命令与输出。 |
| B1：类型与校验 | 本体读者；第 2、14 章的 `WO-BAD-TYPE` | 为什么 RDFS/OWL 类型蕴含与 SHACL 失败可以同时出现？ | 给出具体输入图、推导条件与报告位置；标出看不懂的语句。 |
| B2：业务规则空位 | 业务读者；第 3、8、9、14、19 章的 `paused` 与同日两版适用 | “未关闭”及两版并行适用要由谁、按什么规则界定？哪一步不得直接自动派工？ | 列出待领域负责人确认的术语、例外和审批条件，不代替其批准。 |
| B3：独立复现 | 工程读者；设备检修实验、附录 E 和总入口 | 在新虚拟环境运行总入口及 `.venv/bin/python examples/shared/case/check_cq02_sensitivity.py --check`。任选一项通过的检查，说明它仍未验证的能力。 | 记录平台、Python/依赖版本、完整命令、退出码、失败位置或报告字段。 |
| B4：响应丢失 | 工程读者；第 19 章与[独立动作反例](../examples/04-applications/ch19-agent/README.md) | 为什么相同的 `no_response` 不能判断任务是否创建？假服务的同键返回原任务 ID，能否证明真实工单接口也有相同保证？ | 先写出两种首试任务数，再运行脚本对照；记录你认为真实接口还须核验的键作用域、回执查询与原子提交条件。 |
| C：跨层追踪 | 三类读者；第 16—19、21—22 章、设备检修实验及[附录 E 的第三次动手](https://github.com/utopian-yuan/ontology-book/blob/43e54aecf3e514996df6b8e2bed3786a56114b7f/book/06-附录/E-实验环境与复现指南.md#第三次动手撤回一条依据后答案是否一起失效) | 审查候选连线 `CL-003 → CQ-02 → K03 → 提案 → 任务`：哪些箭头在书中有运行证据，哪些只是容易误画的连接？若撤回 `CL-003`，哪些当前结果会变，哪些旧内容或旧任务不会自动消失？这些观察是否来自同一次运行？ | 每个判断附章节或保存报告位置；指出至少一条自己原本会误连的箭头。如果无法定位，也请记录查找路径和停点。 |

单个读者完成 A 和自己路线的 B 即可提交反馈；C 适合愿意进一步检查整链的读者。请记录每题是“完成／卡住／未尝试”，不要把“未尝试”当作失败。试读者无需提交身份信息、私有客户资料或自己的业务系统截图；公开反馈只保留与改稿有关的描述。

## 复现入口与反馈记录

建议在仓库根目录用 Python 3.12 新建虚拟环境，运行：

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python scripts/check_book_structure.py
.venv/bin/python examples/verify_all.py --check
```

请记录操作系统、Python 版本、安装来源、失败命令和完整错误位置；不要先改预期 JSON 让检查通过。总入口的成功只证明作者写定的合成预期，仍请任选 `CQ-02`、`CL-004` 或 `r4` 重叠反例，独立解释一项结果为何成立、何处不能外推。若只读书稿、不运行代码，也可以提交概念审校意见，标明“未复现”。

每份反馈先写试读条件：书稿／代码修订标识、审稿路线与相关经验、实际读过的章节、A／B／C 完成状态、是否先看参考答案、是否运行代码，以及首次查找或停顿位置。工程复现再附环境、命令、退出码与输出文件位置；读者若愿意，也可记下各题耗时。作者整理时保留原始观察与自己的解释，不替读者补出未说过的答案。

| 位置与原句或文件 | 问题类型 | 审稿人依据与建议 | 影响程度 | 作者处理决定 | 复核结果 |
| --- | --- | --- | --- | --- | --- |
| 待填写 | 术语／事实／模型／实验／可读性／权利 | 待填写；尽量附可核查的来源或反例 | 高／中／低 | 待处理／采纳／部分采纳／不采纳及理由 | 待复核 |

作者收到反馈后，应把意见与修改分开记录：先判断是否需要更改案例业务约定和预期答案，再改模型、脚本、正文与练习；最后重跑相关检查，并让审稿人核对争议点。收到独立试读意见后，在[发布核查记录](publication-readiness.md)中补记评审范围与结果。公开草稿和后续审校版须分别说明各自的审查范围。

这套“先明确用途与能力问题，再让人检查可回答性”的安排参考[《Ontology Development 101》](https://protege.stanford.edu/publications/ontology_development/ontology101.pdf)；[MIRO 的本体报告准则](https://github.com/owlcs/miro/blob/master/miro.md)也区分测试过程与对需求的评价。它们支持记录审查范围与证据，并不保证本书的问题设置已经得到外部验证。
