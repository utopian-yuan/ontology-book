# 贯穿案例：本体复用决策记录

> 2026-09-23 建立，2026-09-24 增查 IOF 202603、QUDT 与 SOSA/SSN；教学案例 v0.1。这里评估的是案例当前五条能力问题及第 6 章独立测量练习与公开候选的语义匹配程度，不是对候选本体整体质量的评判。第 16 章来源旁路图引用了少量 PROV-O 术语 IRI；没有复制、导入或依赖任何候选本体的公理。正式导入外部本体前还需核查所选版本、发布物许可、IRI 可用性和导入后的测试结果。

## 先说要解决什么

案例当前要回答：设备在项目中的归属、某日有效规程、未关闭工单、规程覆盖的未知状态、部件更换事件。对这些问题，现有 [JSON 基线](../case/README.md)、[最小本体](ontology.ttl)、[五条查询](../../03-formalization/ch13-sparql/queries)和[校验实验](../../03-formalization/README.md)已有可复现结果。候选词汇若加入，必须带来更准确的表达、跨项目互操作或减少未来维护成本，不能只因知名度高便导入。

## 候选与决定

| 候选 | 当前可能对应的需求 | 语义与粒度检查 | 当前决定 | 重新评估的触发条件 |
| --- | --- | --- | --- | --- |
| [W3C OWL-Time 2017 推荐规范](https://www.w3.org/TR/2017/REC-owl-time-20171019/)；[当前发布页](https://www.w3.org/TR/owl-time/)为 2022 候选推荐草案 | 表示规程有效区间、事件发生时间 | 当前只有日级日期和半开区间比较；没有复杂时间单位、区间关系或跨系统时间推理需求 | 暂不导入；保留案例的 `effectiveFrom`、`effectiveUntil` 和 `occurredOn` | 出现时区、精度、区间关系、跨系统时间互操作的明确能力问题；先锁定拟用版本，再审查术语与公理 |
| [W3C PROV-O](https://www.w3.org/TR/prov-o/) | 描述文档来源、审核活动和发布声明 | `prov:Activity` 的正式定义比本地 `MaintenanceEvent` 更宽；第 16 章用它描述审核资料的活动，不能据此断言所有 PROV 活动都是检修；当前只有虚构审核员，没有真实身份认证 | 第 16 章的[来源图](../../04-applications/ch16-ingest/provenance.ttl)直接使用选定的实体、活动、代理人和衍生/失效词汇；不导入 PROV-O 公理，也不声明业务事件等价或子类关系 | 跨系统交换来源、需要更完整的活动与代理关系，或要验证 PROV 约束 |
| [OBO Relations Ontology](https://github.com/oborel/obo-relations) | 关系词汇，如部分关系 | 项目以生物医学本体中的关系标准化为主要目的；`installedOn` 指案例中的安装记录，不可直接等同于一般 `part of` | 不导入；保持专有的 `installedOn` 语义 | 发现确切定义匹配的关系及跨领域使用者，核清相关公理 |
| [FIBO](https://github.com/edmcouncil/fibo) | 参考大型本体的模块、元数据和治理做法 | 金融业务概念不是本案例的设备检修概念；它的工程组织比术语本身更有参考价值 | 借鉴用例追踪、模块与发布检查的方法；不导入金融术语 | 案例涉及金融业务对象且能逐项证明定义吻合 |
| [IOF Maintenance 202603](https://github.com/iofoundry/ontology/releases/tag/Release_202603) 的 [`MaintenanceWorkOrderRecord`](https://spec.industrialontologies.org/portal/release/202603/maintenance/MaintenanceWorkOrderRecord.html) | 未来可能与维护系统交换 `WO-04` 一类工单 | 外部术语把工单记录视为描述维护过程并作为维护过程输入的信息内容实体；一阶定义共用过程变量，而页面所示 OWL 片段的两个存在限制本身不保证同一对象。本地 `WorkOrder` 尚无过程实例或这两项关系。模块虽为 *Released*，术语说明仍提示定义假定工单涉及维护过程 | 保留本地类，仅登记候选映射；不声明子类／等价类，也不导入 IOF 公理 | 出现采用 IOF 的交换方和可检查的工单—过程关系；责任人确认任务／记录／过程边界后，锁定版本与文件并运行实例、蕴含及 CQ-03 回归 |
| [QUDT](https://qudt.org/pages/QUDToverviewPage.html) | 第 6 章独立压力例中的量种、数值、单位及跨单位比较 | QUDT 区分数量、量种、单位和量值，并提供单位换算资料；相同的 Pa 数值不足以证明表压／绝压口径相同，更不足以证明两份读数来自同一次观测。官网[`quantitykind:GaugePressure`](https://qudt.org/vocab/quantitykind/GaugePressure)可作作者字段 `outlet_gauge_pressure` 的待核候选，但没有核准测点和参考条件。[官方目录](https://www.qudt.org/catalog/qudt-catalog.html)在 2026-09-24 列出 3.5.2 版的模式图与单位词汇图；[`v3.5.2` 发布记录](https://github.com/qudt/qudt-public-repo/releases/tag/v3.5.2)对应提交中的[许可文件](https://github.com/qudt/qudt-public-repo/blob/99d41755044d5b36220d0759aaf73e62c1a3ee29/LICENSE.md)声明 CC BY 4.0 与 QUDT.org 署名，但还需按实际复用文件核查。本书[脚本](../case/measurement_semantics.py)只用作者写定的 MPa／kPa 折算，没有读取 QUDT 词汇或换算表 | 当前保留本地教学字段与固定折算；3.5.2 只是被查到的候选发布快照，未选为项目依赖，不引用其术语 IRI、映射本地字段或导入公理 | 出现跨系统、跨单位的测量能力问题，并取得量种、参考条件、精确术语 IRI、选用模块及版本、取得文件摘要、实际文件与依赖的许可核查和可核对的换算样本 |
| [W3C SOSA/SSN 2017 推荐规范](https://www.w3.org/TR/vocab-ssn/)；[2023 Edition 工作草案](https://www.w3.org/TR/vocab-ssn-2023/) | 区分多次观测的对象、属性、结果、时间与传感器／程序 | `READ-MPA` 与 `READ-KPA` 即使数值和时间一致，也只可列为重复候选；还须核对原始观测身份与来源。`DESIGN-MPA` 在本书输入中明定为设计规格，不能仅因也有压力值就归为 `sosa:Observation`；2023 Edition 草案允许用时间属性描述计划或预测，不能只按日期排除观测。该草案的 `sosa:Asset` 属部署语境，是系统与平台等资源的抽象上位类；本书 `ob:Asset` 仅作检修资料统一检索的教学上位类，现有记录没有部署语义可核对，不能因同名写等价或子类映射。当前主案例五条能力问题没有传感器观测需求；2023 Edition 截至 2026-09-28 的当前发布页仍为草案（9 月 25 日版本） | 当前不把独立练习记录映射为 SOSA 观测，不映射两种 `Asset` 类，也不导入 SOSA/SSN 公理；先保留“观测／规格”角色区别 | 出现跨来源的观测交换需求，能识别被观测对象、属性、结果、时间、来源与观测身份；再选择确切的 SOSA/SSN 版本和模块，检查许可与实例、查询及推理回归 |

这些决定均可撤回。若以后选定一个外部术语，应记录其**精确 IRI 与版本、原定义、许可证、映射类型、适用能力问题、实例样本，以及需要导入时的闭包、取得文件的摘要和回归结果**。本书的[同版本异内容反例](../../03-formalization/ch12-owl/import_demo/verify_import_lock.py)说明，只有版本 IRI 而没有受控的取件记录，不能确认本地装入了审查时的公理；文件摘要也不能替代发布者身份和语义兼容审查。当前对 PROV-O 的直接词汇引用不需要装载整份本体；这也不证明其完整约束在本例已验证。“暂不导入”不是声明候选无用，也不是规避日后与外部系统对齐。

## 复用方式和验收

1. **直接使用外部术语**：定义、取值范围和推理后果均相符，且外部依赖可稳定获取；运行查询、推理与数据校验回归。
2. **保留本地术语并显式映射**：只在明确的范围内有对应关系时，记录映射类型和方向。名称近似不足以写 `owl:equivalentClass` 或 `owl:equivalentProperty`。
3. **借鉴设计模式**：从事件参与、文档修订、来源活动等结构得到设计启发，重新写出本案例自己的定义与测试；不复制第三方公理或图。
4. **独立保留**：匹配不成立或收益不足时保持现状，注明重新评估条件。

当前主案例领域本体主要采用方式 3 和 4；来源旁路图对 PROV-O 选定术语采用方式 1，但**没有导入外部本体文件，也没有把主案例类与 PROV-O 声明为等价**。五个本地 Turtle 文件是组织源码的模块；[assemble_modules.py](../../03-formalization/ch12-owl/assemble_modules.py)检查其三元组并集与 `ontology.ttl` 相同，但没有 `owl:imports`，也不解决远端依赖、版本锁定或导入闭包问题。

[映射强度实验](../../03-formalization/ch12-owl/check_mapping_strength.py)用两个合成个体对照无映射、单向子类和双向等价：一旦写等价，原本只标为 `prov:Activity` 的审核活动也被推为 `MaintenanceEvent`。该结果在本例按作者设定属于错误归类，但没有互斥公理，所以不是 OWL 一致性冲突。单向子类只改变检修个体的广义活动类型，也**不构成真实领域映射已获批准的证据**。实验没有加载 PROV-O 本体公理，所有映射只存在于临时内存图。

可参考 [FIBO 的本体编写指南](https://github.com/edmcouncil/fibo/blob/master/ONTOLOGY_GUIDE.md)对用例、能力问题、定义、元数据及模块的约束，以及 [ODK](https://github.com/INCATools/ontology-development-kit)对构建、质量检查和导入管理的工程做法。它们是方法参考；本书的实验未安装或运行 ODK/ROBOT。
