# 附录 E　实验环境与开源工程复现指南

**配套实验包　[OE-LAB-02](https://utopian-yuan.github.io/ontology-book/OE-LAB-02.zip)**

解压后进入含 `lab.py` 的目录。用 Python 3.10 或更新版本运行下面三行，只需标准库。第一行核对随包文件，第二行列出章例，第三行只领教育标的第一份题袋。

```bash
python lab.py verify
python lab.py list
python lab.py take 01 ../我的初审
```

把三行各引了什么写在纸上，再用 `python lab.py chapter 4` 只核 V2。后续按[分袋说明](../../examples/lab/教育标.md#每次只核手里这一袋)复核。初次运行遇到重名目录，请另取一个空目录。想检查整套源码，见 E.2。要分辨两册 PDF 和历史附件，见 E.4。

## E.1　运行环境

### 找到程序读取的那一份文件

解压后，找到同时放着 `requirements.txt`、`lab.py` 和 `examples` 的目录。下文称它为根目录。只有纸质书也能手算例题。旧分章包的目录和材料可能不同。

先在根目录运行两行命令。第一行看解释器版本，第二行只用 Python 标准库，直接读教学记录。

```bash
python --version
python examples/shared/case/answer_baseline.py
```

在输出里找 `CQ-02` 和 `CQ-04`。前者有 `PROC-07@r2`，后者是空列表。若连文件都找不到，先查当前目录。若已看到这两个结果，就知道解释器能读到样本了。

### 给图查询准备环境

完整复算建议用 Python 3.12。已有合用环境的读者可直接安装[清单](../../requirements.txt)中的依赖。想把环境分开，可在根目录用一个尚未占用的名字创建虚拟环境。

```bash
python -m venv .venv-book
```

在根目录，macOS 或 Linux 用 `.venv-book/bin/python`，Windows 用 `.\.venv-book\Scripts\python.exe`。激活环境后，换目录仍可用 `python`。若不激活，把命令开头的 `python` 换成解释器的绝对路径。路径含空格时加双引号。在 [PowerShell](https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.core/about/about_operators?view=powershell-7.5#call-operator-) 中还要在引号前加 `&` 和空格，参数写在引号外。[虚拟环境与解释器](https://docs.python.org/3/library/venv.html#how-venvs-work)

```bash
python -m pip install -r requirements.txt
python -m pip show rdflib pyshacl
```

在两处 `Version` 后分别应看到 7.6.0 和 0.40.1。安装时若无法访问软件包来源，可先做前面的普通查询。清单固定了依赖的版本，未锁定各平台安装文件的字节。可参看 [pip 的可重复安装说明](https://pip.pypa.io/en/stable/topics/repeatable-installs/)。

[实验室](../../examples/lab/README.md)中的[两份扫描实验](../../examples/practice/双份扫描.md)使用 PyOxigraph 0.5.14 读取三元组项，校验时只把页位关系交给 pySHACL。试验文件随 OE-LAB-02 提供。

### 改一次场次，再把它改回来

把 [course.ttl](../../examples/shared/course/course.ttl) 和 [room.rq](../../examples/shared/course/room.rq) 复制到同一个练习目录。在该目录运行下列命令。前一个文件是数据，`-qf` 后面是问题。每改一次查询，就把刚才的命令再运行一次。

```bash
python -m rdflib.tools.sparqlquery course.ttl -qf room.rq -f csv
```

| 只做哪一件事 | 事前期望 | 若结果不同先看哪里 |
| --- | --- | --- |
| 使用原输入，问 S01 的场地 | room 列下面有 R204 的完整标识 | 数据、查询的命名空间和 S01 拼写是否完全一样 |
| 只将查询中的 S01 改成 S02 | R201 一行 | 修改的是查询文件吗，运行时是否指向这份文件 |
| 只将查询中的 S02 改成 S03 | 仅有列名，没有数据行 | 图中是否额外登记了 S03，是否仍在使用上一份查询 |
| 把查询和数据恢复到书页原样 | 再次得到 R204 一行 | 最初运行和本次运行读的是同一对文件吗 |

表 E-1　保持数据不变，只换查询中的场次

S03 这一轮也能看见 `room` 这个列名。若收到的是文件不存在或语法出错的提示，查询还没完成，不能把它记为“没有教室”。若几次都只看到 R204，先查改动的文件是不是 `-qf` 指向的那一份。

## E.2　投标实验，从纸笔到固定回放

在根目录试一次错页核对。它按稿件引用读取固定格式的正文，另做两次单独改动，不改原件。第一次只看输出的稿号和确认值。再查 V2 第三行的页码，回到纸上找出是哪份报告。

```bash
python examples/bids/lab.py 4
```

你应当依次看到 6、4、6。第四章正文先拿 V2，回放才把三份稿并排。想按顺序独立试做，请先交卷再运行。没有配套压缩包的读者，可在源码根目录另建一套相同的题袋。

```bash
python examples/bids/issue.py --out my-bids
```

换一个尚未使用的目录名即可再做一次。空白件先复制到题袋以外再填。题袋名 02a 对应追查，02b1 与 02b2 把新稿和复核单分开发。03 供查项目原件，教育标稿号在前几袋回查。04 至 08 单独取用。组织者只把 09 的首答材料交出去。

| 章号 | 实际输入与入口 | 先核一件事 | 不同先查哪里 |
| --- | --- | --- | --- |
| 4、9 | originals 与授权、归档记录 | 教育标三稿，9 月 21、24、25 日的区别 | 稿号、首次可查与材料版本 |
| 12—17 | graph 中的 Turtle、查询、形状、独立原件 | 第 4 问 A、B、E。第 9 问错接后多收 D | 图范围、推理与检查目标 |
| 18—20 | pages 版面、原件和候选 | 整页识别读对 14 格，按给定格位重读对 26 格，共 28 格 | 读的是预存词框还是重跑结果 |
| 21—23 | 七项工程的合同、原约及审核记录 | 重建七项各八栏后再比名单 | 空值、主体、可见时刻和用途 |
| 24—27 | 请求、取材范围、引用和假设 | 替换引用后分别核能否打开和是否支持 | 提问与允许读取的范围 |
| 28、29 | 模拟确认、原稿、目标端回执 | 撤权不写入，丢回执仍只建一个副本 | 按原请求号核基准版本 |
| 30、32—35 | 分层及对账、变更、教学账、旧标结案 | 回退保留新增事实，旧标许可不可移交 | 记录、规则和缓存的版本 |
| 36—39 | 分日材料、工作稿、审批与复核 | 旧稿、新稿、拟补齐的上限分开 | 先核时点，再核稿件正文 |

表 E-2　把命令最后的 4 换成下列章号。各次都能单独运行

取单袋即可回看当时能见的材料。第 5—8、10—11 章主要用同一批材料做建模练习，另有以章内完整路径给出的短例。第 31 章按公开资料比较平台。它们不用把章号填进本表命令。

在实验包根目录运行第一行，列出投标固定实验的各次读数。要比较全书实验汇总，再取[完整源码](https://github.com/utopian-yuan/ontology-book)，在含 `book` 的源码根目录运行第二行。实验包不含全书核验程序。两项都不请求外部模型。图查询、推理和验证须装好 E.1 的依赖。保持 Python 的普通模式，不能关闭断言。

```bash
python examples/bids/lab.py all
python examples/verify_all.py --check
```

打开[实验路线](../../examples/实验路线.md)（`examples/实验路线.md`）和[程序清单](../../examples/manifest.json)（`examples/manifest.json`），按组查工作目录、程序、输入和预期。最前面的文件夹号码沿用工程创建时的名字，当前章号看路线表。例如 ch20-runtime 的独立运行时练习随第 29 章阅读。它使用已有单 T8 或另起副本建 T9。两者都不能当作澄川的改稿回执。

## E.3　重新取字、生成文档与恢复输入

第 19 章的五份合成 PDF、跨页清单的工作簿、格位与实际识别结果在 [pages](../../examples/bids/pages)。只运行本书的固定回放时，读的是保存的文字、词框和识别结果。要自己再识别一次，另备 Poppler 的 pdftoppm、Tesseract 5 及简体中文 chi_sim 数据。在根目录建一个 tessdata 目录，把 chi_sim.traineddata 放入其中。可先看[官方中文识别数据](https://github.com/tesseract-ocr/tessdata_fast/blob/main/chi_sim.traineddata)及第 19 章的版本说明。

```bash
python examples/bids/scan.py --out scan11 --lang-dir tessdata --psm 11
python examples/bids/scan.py --out scan6 --lang-dir tessdata --psm 6
```

本次用 Tesseract 5.5.5，图像为每英寸 288 点。模式 11 与模式 6 的整页结果分别为 14/28 与 0/28。逐格都用模式 7，都是 26/28。先对语言数据的摘要、图片和页位，再对单元格中的字。给定格位是额外条件，不能把逐格试验当作自动找表的成绩。重做时另取新输出目录，原回放继续读 pages 中的版本。

想检查文字层次，用另一条独立命令生成可编辑小样，打开文件对比段落顺序，别拿这个实验文件当完整招标文件。

```bash
python examples/bids/word_sample.py --out Z1-练习.docx
```

| 碰到的情况 | 先做的检查 | 怎样恢复 |
| --- | --- | --- |
| 找不到程序或原件 | 当前目录是否同时有 examples 与 lab.py | 回到解压后的资料根目录 |
| 能读文本，不能导入包 | 比较解释器路径与 pip show 的安装位置 | 用虚拟环境里的同一解释器重试 |
| 校验程序以 1 结束 | 对照清单看是否是 dates.ttl 加 RDFS 的刻意违规 | 查看具体报告，恢复受检值再跑 |
| 只看见旧答案 | 核对程序实际读的图与文件路径 | 另开干净副本，逐次只改一个条件 |
| 输出已存在 | 检查是否有自己的上次答卷 | 另取未用名称，不覆盖原记录 |
| 分数相同，名单不同 | 按项目和报告号逐行比较 | 恢复按原约的连接，再比较缺项和多项 |

表 E-3　定位第一处与预期不同的结果

## E.4　下载全书与离线阅读

从[系列下载页](https://utopian-yuan.github.io/ontology-book/#下载与版本)分别取 [01《本体工程》](https://utopian-yuan.github.io/ontology-book/books/01-本体工程-基础与实战篇.pdf) 和 [02《本体驱动智能》](https://utopian-yuan.github.io/ontology-book/books/02-本体驱动智能-企业进阶篇.pdf)。本册的目录和书签可以离线跳转。跨册链接通往阅读站。动手前另存 OE-LAB-02，初装依赖可能要联网。

**复核历史版时**，旧文件 `ontology-book.pdf` 内嵌 `OE39-20261226-01.zip`。仅当需要还原旧版时，才在一个没有同名文件的目录运行下面两行。

```bash
pdfdetach -list ontology-book.pdf
pdfdetach -save 1 -o OE39-20261226-01.zip ontology-book.pdf
```

旧版应只列一项。进入旧包中含“先读我”的目录，运行 `python verify_materials.py` 检查原版资料。新版两册共用单独下载的实验包。

## E.5　独立练习与可选模型

想把检索和生成分开看，可以选用[检索练习](../../examples/04-applications/ch18-rag/README.md)的另一批教学材料。第一次只生成调用计划。

```bash
python examples/04-applications/ch18-rag/generation_trial.py --check
```

检查只核计划，不调用模型。自备 Ollama 和本地模型后，可按帮助中的 --prepare 和 --run 指定完整模型名及新输出文件。计划和实际生成分开记。若自选联网服务，先核许可，只发获准的练习内容。

保留的[设备复盘](../../examples/shared/maintenance-review/设备检修实验复盘.md)有七道追加练习，答案在附录 D.2。[两封来信](../../examples/06-practice/feedback/README.md)使用“分批试做”下六袋，供迁移练习使用。它自己的服务对象、工单号和教学账都留在这个例子内。

## E.6　交接题的保管与核对

组织者分开保存首答、提示和复答。只发当轮题袋。先看答卷能否从本稿逐行找到证明，说明委托允许哪些动作。两次交卷后再从资料根目录运行。

```bash
python examples/bids/practice.py --reveal
```

前两次读数对应首答和复答，第三次另造一份不同的副本，只供辨别两种错误。请把缺少依据和有依据拒绝分开记。程序检查固定条件，不会评阅一段自由作答。人的理由、首次停顿、返工与耗时另录在交接表中。

[返回阅读指南](../00-如何使用本书.md)
