# 第 22 章：术语质量、修订版映射与公理变更影响

本章对应第 22 章治理；术语质量检查同时服务第 15 章的质量评价。从仓库根目录，在[固定环境](../../03-formalization/README.md)中运行：

```bash
.venv/bin/python examples/03-formalization/ch15-quality/check_quality.py --check
.venv/bin/python examples/05-engineering/ch22-governance/change_impact.py --check
.venv/bin/python examples/05-engineering/ch22-governance/check_revision_contract.py --check
.venv/bin/python examples/05-engineering/ch22-governance/class_migration.py --check
.venv/bin/python examples/03-formalization/verify_all.py
```

[术语检查报告](../../03-formalization/ch15-quality/quality-results.json)把分母限定为当前本体、本地命名空间中显式声明的 11 个类、9 个对象属性和 6 个数据属性；列出全部 26 个 IRI、检查口径、本体与脚本文件的 SHA-256。每个术语恰有一条带 `@zh` 的 `rdfs:label` 和一条带 `@zh` 的 `skos:definition`。运行 `--check` 会复算并比较保存报告；修订本体或脚本后，经审查可用 `--write` 更新报告。字节指纹只用来识别输入，不证明内容正确或发布者身份。此检查只证明字段存在、非空且没有重复文字；未显式声明的术语不在分母中。26 条定义均为作者写的教学初稿，仓库**没有逐项业务专家审校记录或形式语义完整性证明**，因此报告把专家审校覆盖率标为 `not_evaluated`。

报告还检查已合并本体中出现的本地 IRI 是否在这 26 个类或属性中声明，当前缺口为零。内存拼写反例只把 `targetsAsset` 的值域从 `Equipment` 改为 `Equipmnt`，原 26 条定义仍在，旧的覆盖数不变，新检查则报告一个未声明本地 IRI。它不写回本体、不检查外部词汇或导入闭包，也不是完整的 OWL 2 DL 声明一致性或语义正确性测试。

[变更影响实验](change-impact-results.json)完全在内存中运行，不改动发布文件。对错误样例 `WO-BAD-TYPE → CMP-17`：原本体会推得 `CMP-17` 为 `Equipment`；只把 `targetsAsset` 的值域从 `Equipment` 放宽到 `Asset`，仍会推得 `Equipment`，因为逆属性 `hasWorkOrder` 的定义域仍是 `Equipment`；再连逆属性定义域也放宽，才不再推得 `Equipment`，但仍推得 `Asset`。独立的 SHACL `sh:class Equipment` 检查没有因公理变化而取消。此实验展示变更影响链，**不建议实际放宽这些语义来掩盖错误数据**。

[五题能力问题审查表](../../03-formalization/ch15-quality/cq-review.md)把固定查询能证明的结果、已经运行的反事实和仍待核查的业务条件分开。它是作者对合成案例的人工复核材料，不增加机器通过项，也没有领域专家签字。

[修订版映射反例](revision-contract-results.json)在同一 `data.ttl` 的内存副本上比较五种情形。当前 `ApprovedRevisionShape` 以类选目标；本例没有可替代的子类路径：`r2` 保持 `status="approved"`、只漏 `ApprovedRevision` 类型时，SHACL 仍通过且 CQ-02 仍返回 `r2`；若连生效起日也漏掉，当前 SHACL 仍通过，但 CQ-02 变为空。另一次给草稿 `r3` 错加该类型和日期，当前 SHACL 与 CQ-02 也仍通过。额外的 Python 检查以 `revisionOf` 找候选，核对本案例的状态、显式类型和生效起日，并指出这些错配。若连 `revisionOf` 都漏写，它也会漏检，须靠源 JSON 与实例图的[全量映射对照](../../03-formalization/ch11-rdf/build_graph.py)找出。它只验证作者设定的映射契约，不验证真实审批或更复杂的状态制度；五种情形都不修改仓库中的实例图。

[删类迁移对照](class-migration-results.json)把练习三变为七组内存结果：只标注弃用或只删本体定义，旧类型和旧形状仍在；再删 `r1`、`r2` 的旧类型，CQ-02 仍可返回 `r2`，但旧形状在本例没有目标，漏掉生效日期也会报告通过。替代形状改以 `ProcedureRevision` 为目标，并仅在本例的 `approved`、`draft` 两状态下测试日期要求，能报告这条缺日反例。[迁移审查卡](approved-revision-migration.md)列出映射、实例、模块、形状、外部客户端和回退需要的工作；脚本没有真正发布新版本或证明兼容。

当前固定样本还可核对：五条 JSON/SPARQL 能力问题、两个指定 OWL-RL 蕴含、四种 SHACL 输入、九条当前批准的合成来源事实、四道有答案题的片段检索、十二种动作模拟。每项结论都局限在对应输入与配置中。全书仍缺真实领域专家审校、稳定公开 IRI、正式发布许可、真实来源数据、模型调用与生产权限/并发验证；不能把多个局部通过合成一个“企业验收通过”。
