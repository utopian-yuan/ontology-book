# 章节图片资产

本版 39 章共用 120 幅正文图。每幅图按章存放，例如第 1 章的图在 `assets/ch01/`。从[书稿清单](../manifest.json)找到当前章稿，按图片在正文里出现的顺序核对图号、文件和题注。整书 PDF 与阅读网页使用同一套图。

## 文件约定

- 概念图、流程图和架构图优先使用 SVG。保留画布比例、中文标签及关系方向，缩到正文宽度后再检查一遍。
- 截图、AI 生成插图和使用位图素材的图片使用 PNG，并保留人工核对后的版本。
- 文件名使用小写英文字母、数字和连字符，例如 `semantic-gap-map.png`。
- 图片必须有替代文本。图注紧跟在图片下方，图号与题名一起居中。正文首行缩进两个汉字，图注不缩进。
- 涉及技术结构、数据、流程或行业场景的图片必须人工核对，不能把生成结果直接当作事实依据。
- 不放入真实客户资料、凭据、个人联系方式或未经许可的第三方素材。

## 正文引用

第 1 章的首图放在作品、版本和馆藏册的说明之后。替代文字列出各册对应的版本，两层连线分别写出关系名，图注提示读者沿哪条分支核对条码。

```markdown
![《观星入门》有普通本和大字本两个出版版本。普通本有条码为 101、102 的两册馆藏书，大字本有条码为 201 的一册。](../assets/ch01/work-editions-copies.svg)\
图 1-1　一部作品的两个版本和三册藏书。沿普通本的两条分支，可以找到两个不同的条码。
```

第 2 章图 2-1 的三条实线与[讲义图](../../examples/01-foundations/ch02-core/notes.ttl)逐句对应。虚线只表示由实线推出的关系。改图时同时核对[查询](../../examples/01-foundations/ch02-core/resources.rq)和[形状](../../examples/01-foundations/ch02-core/title-shape.ttl)用到的对象与属性。

第 3 章图 3-1 按列比较同一个通知截止日，图 3-2 只改交接说明。两图对照[合同样本](../../examples/01-foundations/ch03-scope/contracts.json)和[预期答案](../../examples/01-foundations/ch03-scope/expected.json)。图 3-3 用主泵区分查询、推导和建单。图 3-4 的四列依次对应[四次选版](../../examples/shared/case/cq02-sensitivity-results.json)，每次都从原题出发。

第 4 章图 4-1 按接手人看每轮的交付物。图 4-2 和图 4-5 对照同一张[预约单 H77](../../examples/01-foundations/ch04-lifecycle/library.json)，图 4-3 把保留时段与流通状态分开。图 4-4 的虚线对应[单独增删的分类公理](../../examples/01-foundations/ch04-lifecycle/bridge.ttl)。图 4-6 用公开的问题单、讨论纪要和版本文件核对同一字段。

第 5 章图 5-1、5-2 交代同一句“已收货”的来源和计入时点。图 5-3 从两份来历不同的记录得到同一份旧表。图 5-4、5-5 分别用[温度格和验收单](../../examples/02-modeling/ch05-terms/data.json)核对。图 5-6 中实线与虚线分别对应[目录](../../examples/02-modeling/ch05-terms/vocabulary.ttl)中的 `broader` 和 `related`，文档编号见表 5-7。

图 6-1 到 6-4 先示范怎样保留配对。图 6-5 的路径须经过同一台设备。图 6-6 的测点名是教学假设。图 6-7 的两种来历分别判断。另用[交接记录](../../examples/02-modeling/ch06/data.json)核对表 6-8。

图 7-2 的两册候选以三个月的归档范围为限。图 7-5、7-6 对照[有效声明与修复目标](../../examples/02-modeling/ch07/data.json)，虚线代表已停用的联系。

图 8-2 对照[消息](../../examples/02-modeling/ch08/data.json)检查四次送达和三个事件。图 8-5、8-6 中先选登记，再查业务日期。图 8-7 的两份台账分别读。

图 9-2 固定待处理申请，图 9-3 则分别试有、无。图 9-4 对照[两版名单](../../examples/02-modeling/ch09/data.json)。图 9-5、9-6 分清单号和办理动作。

图 10-1 至 10-3 沿单位、类和主题三种联系分别读。图 10-4 的配对与[分批适用试验](../../examples/03-formalization/ch14-validation/check_applicability_pattern.py)一致。图 10-5 为独立的两次许可。图 10-6、10-8 参照[三份本体](../../examples/03-formalization/ch12-owl/import_demo/verify_imports.py)和[替换试算](../../examples/02-modeling/ch10/data.json)。

图 11-5 给出按主语汇总的条数，各版本的分项另查表 11-6。图 12-1 的两项定义域与一个并集要分开读。图 13-1 的连线按[收货单与照片](../../examples/03-formalization/ch13-sparql/check_receipts.py)逐一核数。图 14-4 分列匹配行和违规数。图 15-2 的分钟数由[筛选实验](../../examples/03-formalization/ch15-quality/check_thresholds.py)复算。

图 16-3 比较同一段文字的三份字节，图 17-3 从[分页记录](../../examples/04-applications/ch17-services/check_pages_and_writes.py)找漏掉的那一项。图 18-4 把东馆两项答复分别连回 E1、E2。图 19-5 的上下两行共用[一次撤回](../../examples/04-applications/ch19-agent/check_read_and_write.py)。图 20-1 看证据版本，图 20-4 对照[两次会话](../../examples/04-applications/ch20-runtime/replay.py)里的第三个请求。

图 21-1 分清主题和签发者。图 21-3 使用 `ch21/reading-claims.svg`，区分观测、解释与办理。图 22-3 从已审核输入固定时起算，图 22-4 对照[三份教室安排](../../examples/05-engineering/ch21-architecture/check_export.py)。

图 23-5 让读者核完[调用记录](../../examples/05-engineering/ch23-platform/check_receipts.py)再回填，右栏有意留空。图 24-3 对照查询、受检名单与旧报表。图 25-2 复查同一万次请求的判定，图 25-3 按各组自己的时长排序。图 26-2 并列两种取证任务，图 26-3 是表 26-3 的题后核对图。

第六篇新增 11 幅图。图 27-1 区分等待和实际操作。第 28 章的三幅图用来核分诊、交付与关系方向。第 29 章对照候选、依据和委托。第 30 章的时间差须指出比较对象，累计净额从启动支出算起，回退后分别核旧案和新记录。

图片默认按正文栏宽缩放并保持比例；确需缩小或居中时，可使用 Pandoc 支持的图片属性，并在 HTML 与 PDF 构建后分别检查排版。
