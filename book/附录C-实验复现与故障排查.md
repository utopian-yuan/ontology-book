# 附录 C　实验复现与故障排查

本附录把实验入口放在一起。所有示例均为合成数据，默认只在本地读写书中示例文件；第 11 章动作是内存模拟，不会连接真实办公或工单系统。

## C.1　运行环境

本书已在 Python 3.12.14 和[固定依赖](../requirements-ontology.txt)下运行。请在仓库根目录执行：

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements-ontology.txt
.venv/bin/python examples/full_case/verify_end_to_end.py --check
```

如果系统没有名为 `python3.12` 的命令，请用实际安装的 Python 3.12 解释器路径替换第一行，并先核对 `--version`。加入同名身份反例后，作者已在同一主机重新创建临时 3.12.14 虚拟环境，使用本机 uv 缓存离线安装八个锁定版本并通过总入口；尚未在另一操作系统或从网络重新下载依赖验证。若环境无法访问依赖源，可以先阅读正文和保存的[总报告](../examples/full_case/results.json)，但这不算一次新的复现。安装失败时先记录 Python 版本、操作系统、安装命令与错误文本；不要修改预期文件来掩盖环境问题。

## C.2　按章节拆开检查

| 章节 | 命令 | 正常应看到什么 |
| --- | --- | --- |
| 第 3—8 章 | `.venv/bin/python examples/ontology/verify_all.py` | JSON 5/5；主案例模块 109 条；RDF 64 条；SPARQL 5/5；主案例蕴含 2/2；原创本体离线导入 3 份且缺件时报错；SHACL 4/4；无预推理的子类路径对照；同一错误目标的无推理／RDFS 预推理结果相反 |
| 第 4 章数量值扩展 | `.venv/bin/python examples/case/measurement_semantics.py --check` | 同一压力数值在 MPa/kPa 中可折算一致；规格、晚一小时读数和缺单位记录均不能作为同一次观测直接合并 |
| 第 8 章导入内容锁定 | `.venv/bin/python examples/ontology/import_demo/verify_import_lock.py --check` | 三份原创文件的摘要与锁定记录一致；沿用版本 IRI 的改写文件虽能解析，却被内容检查拒绝 |
| 第 8 章主题词与类层级 | `.venv/bin/python examples/ontology/check_skos_boundary.py --check` | 两条资源都被主题路径检索到；只有有独立类断言与子类公理的修订版得到工程文档类型 |
| 第 5 章双时间反事实 | `python3 examples/case/bitemporal_revisions.py --check` | 同一个业务日 3 月 5 日：按 3 月 5 日所知返回 `r2`，按 3 月 6 日迟录更正后的所知返回空；其余边界与保存结果一致 |
| 第 9 章审核时点对照 | `.venv/bin/python examples/full_case/check_review_timeline.py --check` | 固定业务查询日，09:15:30 缺已审核生效起日故 CQ-02 为空，09:16:30 出现 `r2`；09:17:30 才有批准日期声明。账本无候选入库或数据库系统时间 |
| 第 7 章推理配置对照 | `.venv/bin/python examples/ontology/compare_validation_modes.py --check` | 相同输入、本体和形状下：无推理时 1 条 `sh:class` 违规；RDFS 预推理后 0 条；显式类型仍不存在 |
| 第 7 章子类路径对照 | `.venv/bin/python examples/ontology/check_shacl_subclass.py --check` | `inference="none"` 且无额外本体图：子类边在数据图时，`sh:class` 通过、`sh:targetClass` 选中缺目标工单；只在形状图时均不发生；两个父类的直接类型仍不存在 |
| 第 7 章函数属性对照 | `.venv/bin/python examples/ontology/check_functional_vs_max_count.py --check` | 第二个工单目标在未展开图上触发一条 `sh:maxCount` 违规；临时函数属性让 OWL-RL 推出 `EQ-17 sameAs EQ-18`，再加临时相异声明才出现冲突诊断；主本体不变，未做写入门禁 |
| 第 7 章临时互斥对照 | `.venv/bin/python examples/ontology/check_disjointness_contrast.py --check` | 四组内存输入中，只有错误工单加临时互斥公理时，OWL-RL 7.6.2 写出 1 条指向 `CMP-17` 的互斥诊断；主本体不变 |
| 第 7 章显式否定对照 | `.venv/bin/python examples/ontology/check_negative_assertion.py --check` | 主图缺失、`CL-004` 被拒、假设图显式否定与同对正反并存分开报告；脚本只核对 RDF 编码，不运行 OWL 2 一致性推理器 |
| 第 7 章反例 | `.venv/bin/python examples/ontology/check_revision_conflict.py --check` | 临时加入重叠 `r4` 后，CQ-02 返回 `r2`、`r4` 两项；当前形状仍通过；独立 SELECT 查询与 Python 日期计算都检出一对重叠，范围对照均为空，回答策略要求人工处理冲突 |
| 第 8 章单项 | `.venv/bin/python examples/ontology/assemble_modules.py --check` 与 `.venv/bin/python examples/ontology/import_demo/verify_imports.py` | 五个本地源码模块与发布文件三元组相同；导入小例区分取件前、取件后和推理后 |
| 第 9 章 | `.venv/bin/python examples/ingest/verify_ingest.py --check`；`.venv/bin/python examples/ingest/identity_reconciliation.py --check`；`.venv/bin/python examples/ingest/sqlite_mapping.py`；`.venv/bin/python examples/ingest/prov_projection.py --check` | 早期 `CL-001`；当前九条合成声明；同名候选有两条，只有审核设定的链接使正确别名出现，错误链接污染工单与另一项目查询；SQLite 两行映射；来源图十一条候选、十二次审核、历史十条发布和一条失效 |
| 第 10 章 | `.venv/bin/python examples/retrieval/evaluate.py --check`、`.venv/bin/python examples/retrieval/check_link_errors.py --check`、`.venv/bin/python examples/retrieval/check_access_scope.py --check`、`.venv/bin/python examples/retrieval/check_index_freshness.py --check` 和 `.venv/bin/python examples/retrieval/check_citations.py --check` | 四道有正例证据题：原始词面首条 3/4、事后 ID／日期加权 4/4、结构化路径 4/4；CQ-04 两种文本排序仍返回片段；漏标后空结果、错标后选 `K09`；A 先取 top-1 再过滤为空，先限定可见范围则得 `K03`，B 的图答案需单独受控；撤回 `CL-003` 后图答案变空而旧文本仍选 `K03`；六个引用样例中三条仅指针有效 |
| 第 10 章可选生成准备 | `.venv/bin/python examples/retrieval/generation_trial.py --check` | 五题两路共十条提示计划通过检查；**没有调用模型，也没有生成答案质量分数** |
| 第 11 章 | `.venv/bin/python examples/actions/simulate.py --check` | 十二个场景；规程重叠或执行前来源撤回阻止新任务，正常路径生成一张待人工复核任务，执行后来源撤回只留下历史重试结果 |
| 第 12 章 | `.venv/bin/python examples/architecture/dataset_scope.py --check` 和 `.venv/bin/python examples/architecture/validation_gate.py --check` | 当前图只返回 `EQ-17`，扫描所有命名图还会看到旧图的 `EQ-18`；空默认图的 SHACL 合格但焦点为零，并集因混入旧关系而违规；先写后验留下错误工单，先验后发布拒绝它并接受修正工单；没有测试真实 Fuseki、身份权限、事务或并发 |
| 第 13 章 | `.venv/bin/python examples/governance/check_quality.py --check`、`.venv/bin/python examples/governance/check_revision_contract.py --check`、`.venv/bin/python examples/governance/change_impact.py --check` 和 `.venv/bin/python examples/governance/class_migration.py --check` | 26 条定义存在；状态—类型映射、公理变更和删类迁移的隔离反事实与保存结果一致 |
| 第 14 章数据流 | `.venv/bin/python examples/full_case/run_pipeline.py --check` | 九条审核声明进入查询图；CQ-02 返回 `r2`，选择 `K03` 供读者核对，八条声明支撑内存任务提案；`K03` 不进入审批摘要，排除状态或事件类型会使对应答案消失 |

所有 `--check` 命令将新算结果与仓库保存的预期比较；对应输出文件与输入解释在[案例](../examples/case/README.md)、[本体](../examples/ontology/README.md)、[来源](../examples/ingest/README.md)、[架构](../examples/architecture/README.md)、[检索](../examples/retrieval/README.md)、[动作](../examples/actions/README.md)和[治理](../examples/governance/README.md)目录。两时间反事实的系统所知日期全由作者设定，只能教读者区分提问，不能还原真实系统历史。第 15 章的[迁移卡](../examples/migration/nuclear-design.md)没有可执行行业实验。

**读者复现、固定题集回归和本体发布是三档不同证据。** 本书的短练习让读者看见一处输入变化怎样改变答案；总入口核对作者预置输入与预期是否仍一致，但题目、数据和预期均由作者选定。[OWLunit 原项目](https://github.com/luigi-asprino/owl-unit)把能力问题、SPARQL 查询、可选的教学输入数据和预期结果组织成可运行的单元测试；[ODK 原项目](https://github.com/INCATools/ontology-development-kit)还把质量控制、持续集成和发布组织成生命周期工作流。它们为扩大测试范围提供工程参照，本书没有运行这些工具，也没有因此完成术语审校、跨平台复现或正式本体发布。读者若要移植实验，应保留输入类别、查询和预期三者的绑定，并在目标平台重新检查推理、校验、导入及权限。

## C.3　遇到失败先定位哪一层

若模块等价检查失败，先看是否只编辑了 `modules/*.ttl` 而没有审查并更新 `ontology.ttl`；不要无条件覆盖发布文件，应确认新增公理对查询和推理的影响。若离线导入实验报告缺件，核对版本 IRI 是否在本地目录中有对应文档、文档头是否声明同一版本；不要把缺依赖当成空图继续推理。若内容锁定检查失败，先对照改动文件与已审查的[锁定记录](../examples/ontology/import_demo/catalog-lock.json)；合法更新应先审查新公理和推理后果，再发布新的版本 IRI 与摘要，不能只重算旧版本的哈希以求通过。若 RDF 映射与 JSON 预期不一致，先定位 ID、状态、日期和映射字段，再判断是样本变了还是程序错了。第 4 章数量值实验若给出意外的比较结果，应分别核对大小写敏感的单位、带时区的观测时间、记录角色和量种；不能只改换算系数让预期通过。若 SPARQL 多出一个修订版，优先看审批状态和生效期过滤，不要直接扩大预期答案；若区间审计与 Python 计算不一致，再看半开区间边界、开放终点、比较范围和查询引擎的日期比较行为。若 SHACL 错误样本意外通过，核对形状选中的焦点节点、数据图、额外本体图和 `inference` 配置；RDFS 值域蕴含可能使当前 `sh:class` 检查放行该样本。若身份反例多出意料外的别名，先看图里是否加入了被拒绝的 `sameAs`，不要把同名候选当成审核决定。若 SQLite 映射失败，核对 CSV 哈希、复合主键、参数查询结果与候选 ID 是否一致；若来源审核失败，核对文件哈希、行锚点、审核与撤回顺序。若旁路来源图与账本不一致，先看源片段、决策顺序与发布/失效关系；不能为了让 `CL-004`“查得到”而把它的业务三元组直接加入图。真实资料改版不能保留旧哈希而仍声称来源未变。

检索结果差异需先核对九段语料和人工标注是否被更改；单次命中率并不构成模型生成评估。可见范围反例若不同，还需检查两份作者预置的片段列表及图查询许可；它不是登录或真实 ACL 测试。索引滞后反例若不同，检查内存撤回时点、`CL-003` 的状态和手写的 `K03` 声明依赖；它没有运行真实索引器。引用指针检查失败时，先分清 ID 不存在、文本指纹不符和作者标为非当前三种状态；即使机器检查通过，也需人工阅读声明与被引文字是否匹配。动作实验差异需查看审批摘要、过期时间、状态版本、证据 ID 与幂等键。第 14 章流水线若失败，先检查来源哈希、当前批准声明与发布图是否一致，再看 SHACL、查询、候选片段、由结果生成的提案摘要和模拟审批；不要改预期报告让断开的数据流“通过”。总入口还会比对目录与 15 章的编号标题；发现 Markdown 链接错误时，按报出的本地路径修复。总入口只检查本地文件存在；阅读站点构建额外检查 HTML 锚点，二者都不验证外网链接仍可访问或内容仍正确。

可选模型运行另见[第 10 章实验说明](../examples/retrieval/README.md)。它需要读者另行安装本地模型；`--check` 通过只能证明输入计划按当前合成资料生成，不能证明 Ollama 通信或模型表现。真实运行后先检查模型 digest、结束原因、输出 JSON 以及是否有未在 `claims` 中列出的实质断言，再按人工复核表审读语义支持。作者当前尚无真实模型运行记录。

读者有意改动样本做练习时，先复制工作目录或记录变更，改完后恢复或更新所有受影响的人工预期，并解释答案为什么应变化。对真实项目也应保持这种顺序：先判断业务预期，再调整测试与实现。
