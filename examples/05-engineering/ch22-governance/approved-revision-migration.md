# 练习卡：如果不再使用 `ApprovedRevision` 类

这是第 24 章的**假设变更**，不是本书主本体的下一版。运行 `.venv/bin/python examples/05-engineering/ch22-governance/class_migration.py --check` 可重建七组内存对照；[保存结果](class-migration-results.json)与本卡一起用于审查。脚本不改写仓库中的本体、实例、形状或来源账本。

## 先点清依赖

| 位置 | 当前实际使用方式 | 删除类前必须回答 |
| --- | --- | --- |
| [合并本体](../../shared/ontology/ontology.ttl)和[文档模块](../../shared/ontology/modules/document.ttl) | 定义 `ApprovedRevision` 是 `ProcedureRevision` 的子类 | 为何不用该细分类？旧 IRI 的含义能否继续保持？两个文件如何同步？ |
| [实例图](../../shared/ontology/data.ttl)与[映射脚本](../../03-formalization/ch11-rdf/build_graph.py) | `r1`、`r2` 带显式类型；映射按 `status=approved` 写出它 | 历史实例与未来写入如何分阶段迁移？ |
| [当前形状](../../shared/ontology/shapes.ttl) | `sh:targetClass ApprovedRevision` 只选中这类节点，检查 `effectiveFrom` | 不再写类型后，谁负责挑出应有生效日期的修订版？ |
| [映射检查](check_revision_contract.py) | 用 `revisionOf` 找记录，并要求状态与显式类型相符 | 新契约删去哪项、保留哪些状态与日期约束？ |
| [CQ-02](../../03-formalization/ch13-sparql/queries/cq02.rq) | 查询 `ProcedureRevision`、`status`、适用设备及日期，**没有读取** `ApprovedRevision` | 查询答案不变能否代表迁移安全？其他消费者是否直接查旧类？ |

本仓库能盘点自己的依赖，不能盘点外部读者的查询、缓存或导入本体。尤其不能把旧类简单声明为与 `ProcedureRevision` 等价：前者在本书约定中只含获批准修订版，后者还包括草稿 `r3`；这样的等价会改变分类含义。若真正要改的是术语的指称范围，应先定新 IRI 和迁移说明，而不是复用旧 IRI 改写含义。

## 内存反例给出的顺序

| 教学阶段 | `CQ-02` | 旧形状的显式目标数 | SHACL | 说明 |
| --- | --- | ---: | --- | --- |
| 原样本 | `r2` | 2 | 通过 | `r1`、`r2` 有旧类型和生效日期。 |
| 只加 `owl:deprecated true` | `r2` | 2 | 通过 | 弃用是标注，不替换实例、映射或形状。 |
| 只删类定义 | `r2` | 2 | 通过 | 实例仍写旧 IRI，形状仍以旧 IRI 选目标；“已删定义”不等于“无依赖”。 |
| 再删两条实例类型，但留旧形状 | `r2` | 0 | 通过 | 旧形状已没有本例的焦点，查询仍靠状态和日期答题。 |
| 上一阶段再删 `r2` 生效日期 | 空 | 0 | **仍通过** | 查询变空，旧形状却未报告缺日，暴露空校验。 |
| 改用本例的 `ProcedureRevision` 状态—日期形状 | `r2` | 0；新形状选 3 条 | 通过 | 新形状覆盖 `r1`、`r2`、`r3`。 |
| 新形状下再删 `r2` 生效日期 | 空 | 0；新形状选 3 条 | **失败** | 违规焦点是 `r2`。 |

[替代形状文件](approved-revision-migration-shape.ttl)只为合成样本的 `approved` 和 `draft` 两个状态给出局部约束；它尚未处理撤回、暂停、未知代码、历史生效区间和多次审批。上表的“目标数”直接数本例的显式类型，不是所有可能图上的 SHACL 完整目标数；若数据图含子类关系，`sh:targetClass` 还会沿子类路径选节点。

## 真正发布时的审查卡

1. 由规程责任人与数据责任人确定 `approved` 的业务含义、权威来源、所有合法状态、历史记录能否改变，以及为何不再保留旧类。明确是否有外部消费者按旧类查询；没有记录就不能宣布兼容。
2. 若决定过渡弃用，在**新版本**中保留旧 IRI 和原有含义，注明不再供新数据使用及替代方法；同时让新校验读取状态和日期。`owl:deprecated` 只提供机器可读提示，不会自动阻止旧类型继续生成。过渡期长度须由真实消费者与发布者确定，本书不套用其他项目的时间表。
3. 更新 `build_graph.py`、文档模块与合并本体、`data.ttl`、SHACL 形状、映射契约及引用该类的书稿；锁定旧、新模型与数据快照，逐项比较 CQ-02、其他能力问题、推理、失败样本、来源审核视图及动作前置判断。当前 CQ-02 不用旧类，所以它继续返回 `r2` 只是**一项局部回归**。
4. 旧读取方尚未迁移时继续提供受控旧版本或兼容视图；只有确定引用已经迁走，才能撤掉旧类型和形状。若旧查询必须读取 `ApprovedRevision`，删掉类型就是对它的破坏性变更，不能用新查询通过掩盖。回退要恢复一组互相匹配的本体、实例、映射、形状、查询与索引版本，不是只恢复 `.ttl` 文件。
5. 本书主本体尚无 `owl:versionIRI` 和在线取件地址，也未取得外部消费者回执、领域审校与正式许可；因此本卡**不能**视作已完成的兼容发布。若以后正式发布，应按[OWL 2 的本体／版本 IRI 约定](https://www.w3.org/TR/owl2-syntax/#Ontology_IRI_and_Version_IRI)保留可取得的旧版本及新版本，另按本项目的发布权利记录处理署名和许可。

[W3C OWL 2 结构规范](https://www.w3.org/TR/owl2-syntax/)说明标注不改变本体逻辑语义；[SHACL 的类目标定义](https://www.w3.org/TR/shacl/#targetClass)说明焦点如何选取。[OBO Foundry 的术语稳定原则](https://obofoundry.org/principles/fp-019-term-stability.html)要求含义实质改变时另建 IRI，并给弃用术语的用户处理指引；[FIBO 的发布记录](https://github.com/edmcouncil/fibo/releases/tag/master_2025Q4)可见真实项目会在发布说明中预告、保留及移除弃用项。本书借这些资料设计审查问题，不承诺遵循 OBO 或 FIBO 的发布制度。
