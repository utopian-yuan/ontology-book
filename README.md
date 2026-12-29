<div align="center">

<img src="images/logo.svg" width="80" alt="本体工程系列">

# 本体工程系列

**简体中文** · [English](README.en.md)　｜　[在线阅读](https://utopian-yuan.github.io/ontology-book/)　·　[下载与版本](#下载与版本)　·　[QQ群](#qq群)　·　[微信读者群](#微信读者群)

[01 基础与实战](#全书目录)　·　[02 企业进阶](#实践篇目录)　·　[动手实验](#动手实验)　·　[启明致远](#关于启明致远)

</div>

| **01｜基础与实战篇** | **02｜企业进阶篇** |
| :---: | :---: |
| [<img src="images/series-01.png" width="164" alt="01 基础与实战篇 本体工程封面">](book/目录.md) | [<img src="images/series-02.png" width="164" alt="02 企业进阶篇 本体驱动智能封面">](book/practice/README.md) |
| **《本体工程》**<br>从业务语义到可信智能系统 | **《本体驱动智能》**<br>企业知识底座与可治理 Agent 工程实践 |
| <span class="byline">袁梦伟、马金龙、徐志坚、谢睿 编著</span><br>七篇 39 章 | <span class="byline">马金龙、袁梦伟、徐志坚、谢睿 编著</span><br>14 章 |
| 从零建模，跟着一家企业做完两次投标 | 已有系统，查架构、授权和跨行业案例 |
| [**下载 01 PDF**](https://utopian-yuan.github.io/ontology-book/books/01-本体工程-基础与实战篇.pdf)　·　[在线阅读](book/目录.md) | [**下载 02 PDF**](https://utopian-yuan.github.io/ontology-book/books/02-本体驱动智能-企业进阶篇.pdf)　·　[在线阅读](book/practice/README.md) |

<div align="center">

**配套实验室**　[领题与复算](examples/lab/README.md)　·　[下载实验包 ZIP](OE-LAB-03.zip)　·　[七份工作表](examples/lab/templates/README.md)

</div>

## 两本书怎么选

两册可以独立阅读，章号分别计算。想从头做完一个项目，先读 01。已有企业系统，想验证它在另一种业务条件下是否可靠，可以直接读 02。

| 你想了解 | 01《本体工程》 | 02《本体驱动智能》 |
| --- | --- | --- |
| 解决什么问题 | 怎样把业务判断写成可以复核的模型，交给下一位同事 | 怎样让不同系统共用知识，在权限和流程内执行操作 |
| 跟着什么案例学 | 跟随澄川数科，从教育标复核到独立完成第二次投标 | 对照智能办公、财务会计、智能制造等行业案例 |
| 动手后能做什么 | 从原件找证据、写查询、验收与交接 | 画清企业架构，核对授权、业务回执和治理责任 |

## 从哪里开始

- **第一次接触本体**　从 01 册[阅读指南](book/00-如何使用本书.md)和第 1—4 章开始。先用纸笔分清作品、版本与馆藏册，再去核对投标业绩。
- **正在做项目**　先试 01 册[第 4 章](book/01-理解问题/04-本体工程的生命周期与整体架构.md)，再看第 19、20 章怎样处理原始文档。读到第 28 章，转到 02 册[第 12 章](book/practice/12.md#focus-12)核一张发票。
- **负责架构或项目决策**　从 02 册[第 8 章](book/practice/08.md)和[第 9 章](book/practice/09.md)看运行与授权，再用 01 册[第 34 章](book/06-企业架构与治理/34-企业本体工程的实施与持续运营.md)和第 39 章评估投入与交付。

## 动手实验

下载实验包或源码后，进入含 `lab.py` 的目录。第一行单取题袋，第二行等写下意见再运行，只核 V2。查档、新稿、复核及独立卷请按[分袋顺序](examples/lab/教育标.md#每次只核手里这一袋)领取。换行业时，试着把一张发票的分项结算改成整体验收，看看同一组凭证还允许送审多少。

```sh
python3 lab.py take 01 ../我的初审
python3 lab.py chapter 4

# 02 册第 12 章，先领题，写下判断再复算
python3 lab.py guide 12 --volume 02
python3 lab.py case invoice
```

以上用 Python 3.10 或更新版本即可。图查询请按[实验室说明](examples/lab/README.md)安装依赖。需要[全部实验与预期](examples/实验路线.md)或[本地建站与核验](CONTRIBUTING.md#本地复核)，请在交卷后打开。

## 下载与版本

[系列阅读站](https://utopian-yuan.github.io/ontology-book/)提供两册全文。建议新读者下载 **OE-LAB-03**，两册均可使用。包内含参考结果，首次作答请只取当次题袋。

[双册首发版](https://github.com/utopian-yuan/ontology-book/releases/tag/ontology-series-2026-12-29) `OE-SERIES-20261229-01` 的 PDF 保留 [OE-LAB-02 原包](OE-LAB-02.zip) 链接。复现旧练习时请分目录解压。[核对文件摘要](books/releases.json)

| 当前版本 | PDF 与资料 | 在线阅读 |
| --- | --- | --- |
| 01｜基础与实战篇 | [下载《本体工程》PDF](https://utopian-yuan.github.io/ontology-book/books/01-本体工程-基础与实战篇.pdf) | [七篇 39 章与附录 A—F](book/目录.md) |
| 02｜企业进阶篇 | [下载《本体驱动智能》PDF](https://utopian-yuan.github.io/ontology-book/books/02-本体驱动智能-企业进阶篇.pdf) | [14 章与附录 A—C](book/practice/README.md) |
| 配套实验室 `OE-LAB-03` | [下载独立实验包 ZIP](OE-LAB-03.zip) | [39 章复算、18 个案例、7 份工作表](examples/lab/README.md) |

<details>
<summary>《本体工程》历史版本和各自的附件</summary>

以下两版都属于 01 册的早期版本。请搭配同一行的资料使用。

| 资料号 | 阅读与下载 | 内容范围 |
| --- | --- | --- |
| 原版 `OE39-20261226-01` | [464 页 PDF](ontology-book.pdf) · [同版 ZIP](OE39-20261226-01.zip) | PDF 已内嵌同版 ZIP，七篇 39 章，早于本次增补 |
| 历史版 `BPLUS-20261221-01` | [643 页 PDF](https://github.com/utopian-yuan/ontology-book/raw/refs/tags/reading-edition-2026-12-21/ontology-book.pdf) · [同版 ZIP](https://github.com/utopian-yuan/ontology-book/raw/refs/tags/reading-edition-2026-12-21/BPLUS-20261221-01.zip) | 六篇 30 章，练习编号和材料须按历史版使用 |

</details>

<a id="全书目录"></a>

## 01｜基础与实战篇 ·《本体工程》

**袁梦伟、马金龙、徐志坚、谢睿 编著**<br>七篇 39 章，294 节

[下载 01 PDF](https://utopian-yuan.github.io/ontology-book/books/01-本体工程-基础与实战篇.pdf) · [按小节查阅](book/目录.md)

<details>
<summary>展开基础与实战篇章节、附录与后言</summary>

[前言](book/00-前言.md) · [如何使用本书](book/00-如何使用本书.md) · [详细目录（含各章小节）](book/目录.md)

### 第一篇　认识本体工程

- [第 1 章　从信息孤岛到可计算语义](book/01-理解问题/01-从信息孤岛到可计算语义.md)
- [第 2 章　本体的核心概念与工程价值](book/01-理解问题/02-本体的核心概念与工程价值.md)
- [第 3 章　用业务问题定义项目范围](book/01-理解问题/03-用业务问题定义项目范围.md)
- [第 4 章　本体工程的生命周期与整体架构](book/01-理解问题/04-本体工程的生命周期与整体架构.md)

### 第二篇　业务分析与本体建模

- [第 5 章　企业业务调研与领域分析](book/02-建立模型/05-企业业务调研与领域分析.md)
- [第 6 章　术语体系与概念定义](book/02-建立模型/06-术语体系与概念定义.md)
- [第 7 章　概念模型：类、个体、属性与关系](book/02-建立模型/07-概念模型：类、个体、属性与关系.md)
- [第 8 章　身份、标识与实体消歧](book/02-建立模型/08-身份、标识与实体消歧.md)
- [第 9 章　事件、时间、状态与生命周期](book/02-建立模型/09-事件、时间、状态与生命周期.md)
- [第 10 章　规则、约束与跨部门流程建模](book/02-建立模型/10-规则、约束与跨部门流程建模.md)
- [第 11 章　本体复用、设计模式与模块化](book/02-建立模型/11-本体复用、设计模式与模块化.md)

### 第三篇　形式化与验证

- [第 12 章　RDF：用三元组表达知识](book/03-形式化与验证/12-RDF：用三元组表达知识.md)
- [第 13 章　RDFS 与 OWL：赋予本体形式语义](book/03-形式化与验证/13-RDFS与OWL：赋予本体形式语义.md)
- [第 14 章　SPARQL：查询知识与发现关系](book/03-形式化与验证/14-SPARQL：查询知识与发现关系.md)
- [第 15 章　语义推理与数据校验](book/03-形式化与验证/15-语义推理与数据校验.md)
- [第 16 章　业务规则的形式化与执行](book/03-形式化与验证/16-业务规则的形式化与执行.md)
- [第 17 章　本体测试与质量评价](book/03-形式化与验证/17-本体测试与质量评价.md)

### 第四篇　企业知识工程

- [第 18 章　企业知识体系与知识获取](book/04-企业知识工程/18-企业知识体系与知识获取.md)
- [第 19 章　企业文档解析与结构化处理](book/04-企业知识工程/19-企业文档解析与结构化处理.md)
- [第 20 章　本体驱动的知识抽取](book/04-企业知识工程/20-本体驱动的知识抽取.md)
- [第 21 章　数据映射、实体对齐与知识融合](book/04-企业知识工程/21-数据映射、实体对齐与知识融合.md)
- [第 22 章　知识审核、发布与证据追溯](book/04-企业知识工程/22-知识审核、发布与证据追溯.md)
- [第 23 章　知识图谱的存储、查询与服务化](book/04-企业知识工程/23-知识图谱的存储、查询与服务化.md)

### 第五篇　本体与人工智能

- [第 24 章　本体与大语言模型的协作机制](book/05-本体与人工智能/24-本体与大语言模型的协作机制.md)
- [第 25 章　本体驱动的检索增强生成](book/05-本体与人工智能/25-本体驱动的检索增强生成.md)
- [第 26 章　知识图谱增强的检索与推理](book/05-本体与人工智能/26-知识图谱增强的检索与推理.md)
- [第 27 章　本体、规则与大模型的协同推理](book/05-本体与人工智能/27-本体、规则与大模型的协同推理.md)
- [第 28 章　本体驱动的 Agent 与受控业务行动](book/05-本体与人工智能/28-本体驱动的Agent与受控业务行动.md)
- [第 29 章　Agent 运行时怎样使用本体](book/05-本体与人工智能/29-Agent运行时怎样使用本体.md)

### 第六篇　企业架构、工程化与治理

- [第 30 章　企业本体系统的架构与技术选型](book/06-企业架构与治理/30-企业本体系统的架构与技术选型.md)
- [第 31 章　深入理解 Palantir Ontology、Foundry 与 AIP](book/06-企业架构与治理/31-深入理解PalantirOntology、Foundry与AIP.md)
- [第 32 章　国内企业的本体建设与系统集成](book/06-企业架构与治理/32-国内企业的本体建设与系统集成.md)
- [第 33 章　本体的版本管理与协同治理](book/06-企业架构与治理/33-本体的版本管理与协同治理.md)
- [第 34 章　企业本体工程的实施与持续运营](book/06-企业架构与治理/34-企业本体工程的实施与持续运营.md)
- [第 35 章　本体的行业迁移与复用方法](book/06-企业架构与治理/35-本体的行业迁移与复用方法.md)

### 第七篇　企业本体工程综合实战——基于本体的企业投标管理平台

- [第 36 章　接手一个真实业务问题：从招标文件到项目任务](book/07-综合实战/36-接手一个真实业务问题：从招标文件到项目任务.md)
- [第 37 章　基于本体的投标分析与方案决策](book/07-综合实战/37-基于本体的投标分析与方案决策.md)
- [第 38 章　投标文件生成、智能审核与业务协同](book/07-综合实战/38-投标文件生成、智能审核与业务协同.md)
- [第 39 章　综合验收、价值评估与项目交付](book/07-综合实战/39-综合验收、价值评估与项目交付.md)

### 附录与后言

- [附录 A　中英术语表](book/08-附录/A-中英术语表.md)
- [附录 B　本体建模规范与设计模板](book/08-附录/B-本体建模规范与设计模板.md)
- [附录 C　本体工程检查清单与交付模板](book/08-附录/C-本体工程检查清单与交付模板.md)
- [附录 D　练习与综合实战参考答案](book/08-附录/D-练习与综合实战参考答案.md)
- [附录 E　实验环境与开源工程复现指南](book/08-附录/E-实验环境与开源工程复现指南.md)
- [附录 F　技术标准、开源工具与延伸阅读](book/08-附录/F-技术标准、开源工具与延伸阅读.md)
- [后言](book/99-后记.md)

</details>

<a id="实践篇目录"></a>

## 02｜企业进阶篇 ·《本体驱动智能》

**马金龙、袁梦伟、徐志坚、谢睿 编著**<br>底稿 V2.13

[下载 02 PDF](https://utopian-yuan.github.io/ontology-book/books/02-本体驱动智能-企业进阶篇.pdf) · [按问题对读](book/practice/README.md) · [独立使用说明](book/practice/LICENSE.md)

<details>
<summary>展开 14 章、附录与资料来源</summary>

[自序、编者按与前言](book/practice/00-卷首.md) · [基础与实战篇对读表](book/practice/README.md)

| 企业进阶篇章节 | 带着问题读 |
| --- | --- |
| [01　从语义孤岛到本体驱动智能](book/practice/01.md) | 同一位客户的两项交付，能合起来算一次延期吗？ |
| [02　Palantir Ontology 与 AIP](book/practice/02.md) | 行动已经提交，通知发出了吗？ |
| [03　本体论、知识工程与企业知识底座](book/practice/03.md) | 校验报告没有违规，泵的参数就齐了吗？ |
| [04　企业本体建模](book/practice/04.md) | 六要素怎样落到一次参数更正上？ |
| [05　对象、状态与生命周期建模](book/practice/05.md) | 有编号却查不到，可以退回用别名吗？ |
| [06　关系、事件、规则与流程建模](book/practice/06.md) | 两条记录指向同一台设备吗？ |
| [07　可治理 Agent 的知识工程](book/practice/07.md) | 允许偏差 ±5% 究竟约束哪一项？ |
| [08　本体平台、Agent Runtime 与治理运营](book/practice/08.md) | 看到了最新一条，能证明之前的都到了吗？ |
| [09　本体驱动的 Agent 执行](book/practice/09.md) | 创建请求超时，客户经理为什么仍没收到任务？ |
| [10　行业可治理 Agent 场景实践](book/practice/10.md) | 按时率从 92% 降到 80%，该增派人手吗？ |
| [11　智能办公可治理 Agent 综合案例](book/practice/11.md) | 检索找回五份材料，能说明查得全吗？ |
| [12　财务会计知识工程综合案例](book/practice/12.md) | 十万元的发票，这一次可以送审多少？ |
| [13　智能制造知识工程综合案例](book/practice/13.md) | 复盘时换过刀，怎样还原加工现场？ |
| [14　本体工程的演化与未来趋势](book/practice/14.md) | 试点得了 3.90 分，可以上线吗？ |

[附录 A—C](book/practice/appendix.md) · [参考文献](book/practice/references.md) · [致谢](book/practice/thanks.md)

</details>

## 仓库导航

<details>
<summary>查看目录分工和检查入口</summary>

| 位置 | 用途 |
| --- | --- |
| [books/](books/) | 两册 PDF 与[出版清单](books/series.json) |
| [book/](book/) | 基础与实战篇 Markdown、附录、插图和[书稿清单](book/manifest.json) |
| [book/practice/](book/practice/README.md) | 企业进阶篇正文、原图、文献与[对读清单](book/practice/manifest.json) |
| [examples/](examples/实验路线.md) | 投标题袋、知识图谱查询、行业实验及复算结果 |
| [references/](references/research-notes.md) | 文献出处、标准版本与核查边界 |
| [scripts/](scripts/) | 双册排版、网页构建、书页及历史附件核验 |

</details>

## 关于启明致远

[广州启明致远智能技术有限公司（VENAEON）](https://www.venaeon.com/#overview)位于广州，聚焦企业级人工智能应用和数字化解决方案，面向航空、核电、能源、金融和高新制造等行业。企业在这些场景中经常需要回答三个问题。知识从哪里来，谁可以使用，操作之后怎样核实结果？

<details>
<summary>产品方向与教学案例</summary>

下表按[官网产品方案](https://www.venaeon.com/#solutions)整理阅读线索。右栏链接的是书中的教学案例，运行实验无需购买产品或接入企业服务。

| 产品方向 | 可以带到书中的问题 | 相关章节 |
| --- | --- | --- |
| **璟问 AuraAsk** · 企业知识问答 | 引用的规程是否有效，提问者是否有权阅读？ | [基础与实战篇 25　检索增强生成](book/05-本体与人工智能/25-本体驱动的检索增强生成.md) |
| **璟疏 AuraMeet** · AI 会议纪要 | 如何把发言、决议、责任人和待办分别记录？ | [企业进阶篇 11　智能办公](book/practice/11.md) |
| **璟审 AuraAudit** · 智能审核 | 证据缺失与存在反证，分别交给谁复核？ | [企业进阶篇 10　行业场景](book/practice/10.md) |
| **璟智 AuraAgent** · Agent 编排 | 哪一步需要授权，操作超时后如何查证？ | [基础与实战篇 28　受控业务行动](book/05-本体与人工智能/28-本体驱动的Agent与受控业务行动.md) |
| **璟萃 AuraToken** · AI 用量治理 | 如何把模型调用、令牌消耗与具体任务对应起来？ | [企业进阶篇 08　平台与运行治理](book/practice/08.md) |
| **璟维 AuraOps** · 智能运维 | 设备告警和变更先后发生，能否据此确定故障原因？ | [企业进阶篇 06　关系、事件与规则](book/practice/06.md) |

[行业应用](https://www.venaeon.com/#industries)　·　[咨询与项目合作](https://www.venaeon.com/#contact)　·　[contact@venaeon.com](mailto:contact@venaeon.com)

</details>

## QQ群

**本体工程 · 群号 1135415755**

[用 QQ 打开加群邀请](https://qm.qq.com/q/JslKg0rYEQ)　·　[查看二维码原图](images/qq-group.webp)

用 QQ 扫描下方二维码，或保存原图后在 QQ 扫一扫中从相册选择。也可以在 QQ 中搜索群号。

<p align="center">
  <a href="images/qq-group.webp"><img src="images/qq-group.webp" width="300" alt="本体工程 QQ 群二维码，群号 1135415755"></a>
</p>

## 微信读者群

欢迎加入《本体工程》读者群，一起讨论本体建模、知识图谱和 Agent 工程实践。用微信扫一扫下方二维码，或在手机上[打开原图](images/wechat-group.jpg)，保存后从微信扫一扫的相册中选择。

<p align="center">
  <a href="images/wechat-group.jpg"><img src="images/wechat-group.jpg" width="328" alt="微信群「本体工程：业务语义到可信智能系统」入群二维码"></a>
</p>

本次群码在 **2027 年 1 月 3 日前**有效。

## 参与修订

欢迎[提交勘误或建议](https://github.com/utopian-yuan/ontology-book/issues)和 Pull Request。请写明册号、版本、章节及原句。修改规则时，最好附一条能让新旧规则算出不同结果的合成记录。请勿上传真实客户资料、凭据或未经许可的材料。

[贡献指南](CONTRIBUTING.md) · [完整验证命令](CONTRIBUTING.md#本地复核) · [实验结果](examples/results.json)

## 资料与许可

- 原项目采用 [MIT 许可](LICENSE)，版权声明与出处见 [NOTICE](NOTICE)。复用适用 MIT 的文件时，请保留版权及许可声明。
- 02 册《本体驱动智能》V2.13 底稿及插图的复用范围见[独立使用说明](book/practice/LICENSE.md)。
- [基础与实战篇资料核查记录](references/research-notes.md) · [企业进阶篇参考文献](book/practice/references.md) · [贡献指南](CONTRIBUTING.md)
