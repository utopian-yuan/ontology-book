# 第 11 章　RDF：用三元组表达知识

> 状态：迁移初稿

第 6—10 章把“主泵 `EQ-17` 属于项目 `PRJ-01`”“规程修订版 `PROC-07@r2` 适用于设备 `EQ-17`”写成人能审查的概念模型。若要让多个程序稳定使用同一组概念，还需要机器可读的表示。本章从[概念模型 v0.1](../../examples/shared/case/conceptual-model-v0.1.md)出发，建立一份小型 RDF 数据图和一份独立的本体文件，展示原始 JSON 经显式映射后如何得到与第 3 章普通数据脚本一致的答案。

这里的关键词是**一致**，不是“更智能”。如果普通 JSON 已能答对，RDF/SPARQL 得到相同结果只是证明映射与查询没有改变这五题的答案。引入语义定义的价值将在后续的复用、推理、质量检查和跨系统场景中检验，不能提前从这次小实验宣称。

## 11.1　把概念变成能交换的数据图

### 11.1.1　IRI、三元组与标签

[RDF 1.1 概念规范](https://www.w3.org/TR/rdf-concepts/)把 RDF 图定义为主语、谓词、宾语三元组的集合。我们在教学中为每个案例对象分配 `https://example.org/ontology-book/` 命名空间中的 IRI。例如设备 `EQ-17` 对应 `https://example.org/ontology-book/EQ-17`。`example.org` 是示例域名，这里只用于演示标识，不表示该 URL 上有真实服务。可读的 `ob:EQ-17` 是前缀缩写；它与完整 IRI 指向同一个标识。

用 [Turtle 语法](https://www.w3.org/TR/turtle/)写，项目关系可简化为：

```turtle
@prefix ob: <https://example.org/ontology-book/> .

ob:EQ-17 a ob:Equipment ;
    ob:inProject ob:PRJ-01 ;
    ob:recordId "EQ-17" .
```

这里 `a` 是 `rdf:type` 的缩写；分号表示同一主语还有下一组谓词和宾语。`ob:EQ-17` 是 IRI，`"EQ-17"` 是字符串字面量。前者用于图中的对象身份，后者保留源记录的 ID 供显示或核对。若设备改名，IRI 的身份不应仅因显示名变化而重建。

一个常见错误是把文字标签当成节点身份。例如两个设备都叫“主泵 A”，若用名称拼 IRI，它们可能意外合并；如果同一设备在文档系统叫“1# 主泵”，又可能被错误拆开。本章的 IRI 由案例 ID 生成，真实项目仍需制定 ID 分配和对齐规则，正如第 6—7 章所述。RDF 的三元组格式不会替我们核对现实身份。

截至 2026-09，[RDF 1.2 概念](https://www.w3.org/TR/rdf12-concepts/)处于 W3C 候选推荐阶段，[RDF 1.2 Turtle](https://www.w3.org/TR/rdf12-turtle/)仍是工作草案。前者引入“三元组项”，可在另一条语句里描述一个尚未断言的命题；这与第 16 章必须区分“候选被描述”和“事实已发布”的问题相关，**不是第 16 章已采用的实现**。本书当前实验仍使用 RDF 1.1 的稳定三元组、Turtle 和声明重述词汇，不依赖 RDF 1.2 新语法；后续若迁移，要重新核对解析器、查询、推理、来源图身份及旧数据。这是“关注最新材料”与“让读者今天能复现”之间的选择。

### 11.1.2　把本体定义与实例数据分开

仓库里的 [ontology.ttl](../../examples/shared/ontology/ontology.ttl)描述“项目”“设备”“规程修订版”“工单”等类及关系。例如它说明 `ob:Equipment` 是 `ob:Asset` 的下位类，`ob:targetsAsset` 是从工单指向设备的关系。它没有把 `WO-04` 的状态或 `EQ-17` 的名称定义成所有设备、工单的通则。

属性名中的 `Asset` 也不能替代正式定义：当前 `targetsAsset` 和 `appliesToAsset` 的 `rdfs:range` 都是 `Equipment`，中文标签分别是“工单针对设备”和“适用于设备”。源 JSON 的 `asset_id`、`assets[]` 仍是输入字段名。第 6—7 章已把字段、显式类型和资产上位类分开；将来若真要把规程适用范围扩到部件或其他资产，须重审关系定义、映射、查询和校验，而不是只改英文名字。

[data.ttl](../../examples/shared/ontology/data.ttl)则保存从案例 JSON 映射出的**个体事实**。它显式写 `EQ-17` 是设备、位于 `PRJ-01`，`WO-04` 针对 `EQ-17`、分配给 `PER-01`，并分别保留规程三个修订版的审批状态与日期。把定义和个体拆成两个文件，便于分别讨论“模型变了”与“记录变了”；这不表示它们在系统运行时永远不能合并查询。

[build_graph.py](../../examples/03-formalization/ch11-rdf/build_graph.py)是主案例的 JSON 到 RDF 映射脚本。它拒绝非合成案例标记，检查引用的项目、设备、组件、人员 ID 是否出现在输入中，并输出 64 条显式三元组。`--check` 模式重新构造图，与仓库中的 `data.ttl` 按三元组集合比较，只核对**当前映射规则的输出**是否同步，不修改文件。

运行：

```bash
.venv/bin/python examples/03-formalization/ch11-rdf/build_graph.py --check
```

在本书固定环境中得到 `RDF mapping matches JSON: 64 triples`。这里的 64 是实例图的显式三元组数，不包含本体定义、推理后新增的三元组，也不是现实企业数据规模。若修改了 JSON，先运行不带 `--check` 的脚本生成新图，再审查映射和答案变化。

映射脚本做了三项值得讨论的选择。第一，它把源 `assets[]` 的两条设备记录显式标为 `Equipment`，没有从字段名机械生成 `Asset` 类型；在第 14—15 章加载类层级后才可推出它们属于 `Asset`。第二，它把 `document_revisions[].document_id` 提升为规程对象 `PROC-07`，再用 `revisionOf` 连接三个修订版，让图同时保留规程与修订版身份。但当前 CQ-02 只返回修订版的 `recordId`，并不检查这条归属关系；[只删一条关系的反例](../../examples/03-formalization/ch11-rdf/revision-link-gap-results.json)中五题仍为 5/5。第三，它根据 `status == "approved"` 为修订版添加 `ApprovedRevision` 类型，同时保留原始状态字符串。这是本书为展示分类与校验作的映射，不意味着真实审批事实已由源系统审查。若源数据把状态写错，两处表示可能一起错；需要来源治理而非只看图是否可解析。

还要检查**哪些输入没有进入图**。`records.json` 顶层的 `snapshot_date` 是本书固定五题采用的提问日期，`date_policy` 写着区间端点约定；`case_id` 和 `synthetic` 也属于案例层信息。当前脚本把 `synthetic` 当作输入门槛，但没有把这些顶层字段生成 RDF 三元组。修订版记录中非空的 `effective_from`、`effective_until` 等日期则会进入图。因而“64 条与重新映射结果一致”不等于“JSON 每个字段都已无损保存”，更不等于查询会自动沿用 JSON 顶层的提问日期。

## 11.2　RDF 图与命名图

RDF 以三元组组织事实。命名图用于区分来源、版本或数据范围，但图名本身不自动提供权限和事实真实性保证。

## 11.3　序列化格式

Turtle 适合手工编写，RDF/XML 适合既有 XML 工具链，JSON-LD 适合 Web 数据交换，N-Triples 与 N-Quads 适合简单交换和命名图数据。

## 11.4　从概念模型生成 RDF

把类、个体、属性和关系转换为一致的 IRI、类型声明和三元组，同时保留注释、来源和版本信息。

## 11.5　RDF 与常见数据模型比较

RDF 的优势是统一的三元组语义和跨数据源链接；代价是需要额外处理事务、约束、查询性能和工程工具链。

## 11.6　本章产物与练习

本章产物是一份最小 RDF 数据集和对应知识图谱。练习要求读者把同一业务事实分别写成关系表和 RDF，并比较身份与关系表达。
