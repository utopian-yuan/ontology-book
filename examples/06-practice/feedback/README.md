# 两封来信的实战材料

**先交一份自己的答复。** 第 27 章从[委托书](inputs/委托书.md)开始。新手可先只取配套包里的“分批试做/01”，一袋只有题面和本次可见的记录。交卷后再领下一袋。请把第 06 袋单独留给另一位接手人。不要把整包当成盲题，它含有代码、结果、答案和演示。

项目 FD-01，表单 1.0。两批均为合成原件，问题与编号限本题。FB-1 的 26 条记录跨 14 种来源。FB-2 换了项目、客户、报障和环境，适合作交接题。两批的操作和故障描述相近，没有足够的独立样本估计真实成功率。所示选择器是固定程序，未调用语言模型，未连接客户系统。

## 十件材料怎样交

把空白件复制到自己的工作目录。用一个任务号贯穿原话、编次、答案、实得、失败、费用和决定。表里的 S 组与月度账另有边界。遇到分歧先写下双方各自的凭据。填完前两件再判断是否还需要模型。

| 材料 | 谁用 | 何时用 | 两份文件 |
| --- | --- | --- | --- |
| 01　业务场景筛选与价值评估表 | 服务负责人 | 第 27 章，开工前 | [空白件](worksheets/01-业务场景筛选与价值评估表.md) · [示范](worked/01-业务场景筛选与价值评估表.md) |
| 02　本体建设必要性判断表 | 业务与架构负责人 | 第 27 章，确定比较对象 | [空白件](worksheets/02-本体建设必要性判断表.md) · [示范](worked/02-本体建设必要性判断表.md) |
| 03　跨部门业务调研提纲 | 服务负责人召集相关岗位 | 第 27 章准备，第 28 章当面对单 | [空白件](worksheets/03-跨部门业务调研提纲.md) · [示范](worked/03-跨部门业务调研提纲.md) |
| 04　业务术语与定义分歧处理表 | 业务负责人 | 第 28 章签认，第 30 章重算 | [空白件](worksheets/04-业务术语与定义分歧处理表.md) · [示范](worked/04-业务术语与定义分歧处理表.md) |
| 05　数据源与语义映射清单 | 各来源负责人和集成组 | 第 28 章建模，每次换字段复核 | [空白件](worksheets/05-数据源与语义映射清单.md) · [示范](worked/05-数据源与语义映射清单.md) |
| 06　本体模型及可运行的示例工程 | 建模人、接口开发和接手人 | 第 28 至 30 章 | [空白件](worksheets/06-本体模型及可运行的示例工程.md) · [示范](worked/06-本体模型及可运行的示例工程.md) |
| 07　AI 数据就绪度检查表 | 知识维护人和应用负责人 | 第 29 章，开放每一种用途之前 | [空白件](worksheets/07-AI数据就绪度检查表.md) · [示范](worked/07-AI数据就绪度检查表.md) |
| 08　POC 对照实验方案 | 服务负责人、独立评分人与记录员 | 第 27 章确定，第 30 章回查 | [空白件](worksheets/08-POC对照实验方案.md) · [示范](worked/08-POC对照实验方案.md) |
| 09　ROI 与投入回收期测算表 | 业务和财务共同填写 | 第 30 章，决定是否扩量前 | [空白件](worksheets/09-ROI与投入回收期测算表.md) · [示范](worked/09-ROI与投入回收期测算表.md) |
| 10　企业本体治理及持续运营责任表 | 服务负责人和接手人 | 第 28 章定人，第 30 章交班 | [空白件](worksheets/10-企业本体治理及持续运营责任表.md) · [示范](worked/10-企业本体治理及持续运营责任表.md) |

只想看负责人如何决定，可读[交班决定](worked/交班决定.md)。试算时另存[工作表](worked/09-试点投入与回收期.xlsx)。要给同事发题，只发当前一袋，不要附本页。分批打印用 UTF-8，`records.json` 各行的 `at`、`seen` 依次是发生和可查时刻。每次均从一袋完整记录起算，禁止往前一袋续贴。

## 在哪里执行

从解压目录中同时有 `book`、`examples` 和 `requirements.txt` 的那一层运行。用 Python 3.12 和[固定依赖](../../../requirements.txt)。首次取得依赖可能需要网络，装好后固定练习不联网。只算教学账和分题袋用 Python 标准库。下面按需要选一行。`--check` 匹配时仍打印结果，退出码为 0。预设拒绝、漏改和索引不配是受检查的现象。

```
python examples/06-practice/feedback/issue.py --to my-round --check
python examples/06-practice/feedback/practice.py materials --check
python examples/06-practice/feedback/practice.py model --check
python examples/06-practice/feedback/practice.py paths --check
python examples/06-practice/feedback/practice.py answers --check
python examples/06-practice/feedback/practice.py trace --check
python examples/06-practice/feedback/practice.py app --check
python examples/06-practice/feedback/practice.py compare --check
python examples/06-practice/feedback/poc/evaluate.py --check
python examples/06-practice/feedback/practice.py release --check
python examples/06-practice/feedback/practice.py holdout --check
python examples/06-practice/feedback/handoff.py --check
python examples/06-practice/feedback/practice.py all --check
python examples/06-practice/feedback/collect.py --check
```

第一行只写新目录，原目录已存在就换一个名字。若想读实例，把 `--graph my-round.ttl` 加在 `paths` 那一行末尾，选未用过的新文件名。这份图有本例内存中已核准的登记和一层分类，客服不得直接取得整图。名单是应用核定状态后再查的结果，不能拿导出的未计算状态的图直接跑名单查询。`all` 覆盖 U01 至 U10 和交接题。`collect.py` 还重放各入口、计分、字段变更和第二十章的材料对照，并逐项核对保存的[实得](results/复核说明.md)。

## 需要自己动哪一处

1. **先封存首次答卷。** 同事只拿到当前一袋时，写出两种可能的答复及能使答案改变的一份原件。资料尚不够时，写明找谁补什么。
2. **动一个条件。** 另取干净副本。把一行的 `state` 由 `approved` 改为 `withdrawn`，只运行 `practice.py answers` 看两个入口，不加 `--check`。原始验收预期此时可能不再适用。另存输出并恢复原文件。不要把旧预期改成现有程序输出。
3. **查不变的部分。** 比较同一客户、环境和可见时刻，再检查另一位客户。空名单另查人工队列。对照[封存的预期](expected/acceptance.json)与[原始参考输出](results/all.json)，解释分歧。亦可用另一套表示，只要能被同一反例检验。
4. **交给下一班。** 阅读[发布说明](release/README.md)。出现缺项时先保留第一次故障及其输入。回退控制版本必须保留业务新增。

## 结果能说到哪里

[计分约定](poc/plan.md)给出 A 至 E 五种做法。`week.csv` 是为六道题编制的教学周，`month.json` 是另一家服务台的独立假设。两者不用于给本地程序评分。对模型采样、在线服务时延、企业权限、增量运维工时、外包账单和真人独立交接均没有现场观测。

项目支持本例明确给出的业务键和格式，不接收任意客户数据。原件批内编号唯一，时间统一到北京当地分钟。缺陷号在此批无跨项目重用。复测须能证实晚于安装，同分钟而无顺序证据时不能答“通过”。程序只做显式的一步子类归入，另用一份小图试验 RDFS 预处理。状态、写权限、发布与对客签认各有独立检查。真实环境要另验原件完整性、并发、鉴权和审计。
