<div align="center">

<img src="images/logo.svg" width="80" alt="Ontology Engineering Series">

# Ontology Engineering Series

[简体中文](README.md) · **English**　｜　[Read online](https://utopian-yuan.github.io/ontology-book/) · [Downloads](#editions-and-downloads) · [QQ](#qq-group) · [WeChat](#wechat-reader-group)

[Volume 01](#main-book)　·　[Volume 02](#companion)　·　[Try the lab](#run-the-examples)　·　[VENAEON](#about-venaeon)

</div>

| **01 · Foundations & Practice** | **02 · Advanced Enterprise Applications** |
| :---: | :---: |
| [<img src="images/series-01.png" width="164" alt="Volume 01 cover">](book/目录.md) | [<img src="images/series-02.png" width="164" alt="Volume 02 cover">](book/practice/README.md) |
| **Ontology Engineering · 本体工程**<br>From Business Semantics to Trustworthy Intelligent Systems | **Ontology-Driven Intelligence · 本体驱动智能**<br>Enterprise Knowledge Foundations and Governable Agent Engineering |
| <span class="byline">Written and edited by Mengwei Yuan, Jinlong Ma, Zhijian Xu, and Rui Xie</span><br>39 chapters | <span class="byline">Written and edited by Jinlong Ma, Mengwei Yuan, Zhijian Xu, and Rui Xie</span><br>14 chapters |
| Learn modeling by working through two bids. | Review enterprise architecture, permissions and industry cases. |
| [**Download PDF 01**](https://utopian-yuan.github.io/ontology-book/books/01-本体工程-基础与实战篇.pdf) · [Read online](book/目录.md) | [**Download PDF 02**](https://utopian-yuan.github.io/ontology-book/books/02-本体驱动智能-企业进阶篇.pdf) · [Read online](book/practice/README.md) |

<div align="center">

**Shared lab**　[Open exercises](examples/lab/README.md) · [Download ZIP](OE-LAB-03.zip) · [Seven worksheets](examples/lab/templates/README.md)

</div>

## Choosing a volume

Both books are in Chinese. Each stands on its own and starts at Chapter 1.

| | 01 · Foundations & Practice | 02 · Advanced Enterprise Applications |
| --- | --- | --- |
| Focus | Turn business judgments into a testable model and hand it over. | Share knowledge across systems and govern agent actions. |
| Cases | Follow one team through two bids. | Compare office workflows, accounting and manufacturing. |
| Practice | Trace evidence, write queries and test a handover. | Check authorization, execution receipts and accountability. |

## Where to start

- **New to ontologies** · Read the [guide](book/00-如何使用本书.md) and Chapters 1–4 of Volume 01. Start with pen and paper.
- **Building a system** · Try [Volume 01, Chapter 4](book/01-理解问题/04-本体工程的生命周期与整体架构.md), then Chapters 19, 20 and 28. Test your reasoning on [an invoice in Volume 02](book/practice/12.md#focus-12).
- **Planning architecture or investment** · Start with Volume 02, [Chapters 8](book/practice/08.md) and [9](book/practice/09.md). Check costs and handover in Volume 01, Chapters 34 and 39.

## Run the examples

Open the directory containing `lab.py` in the extracted lab kit or the repository. Python 3.10 or later can issue the first packet and run the invoice example. Save your own answer before requesting a replay. Use Python 3.12 and `requirements.txt` for graph tests.

```sh
python3 lab.py take 01 ../first-review
# Save your answers before checking V2. Later packets stay separate.
python3 lab.py chapter 4
# Volume 02, Chapter 12. Write your answer before running the case.
python3 lab.py guide 12 --volume 02
python3 lab.py case invoice
```

See the [lab guide](examples/lab/README.md) for chapter commands and [contribution notes](CONTRIBUTING.md) for build instructions.

## Editions and downloads

Use **OE-LAB-03** for the updated exercises. The kit includes solutions. Give first-time readers only their assigned packet.

The [original release](https://github.com/utopian-yuan/ontology-book/releases/tag/ontology-series-2026-12-29) of `OE-SERIES-20261229-01` links to [OE-LAB-02](OE-LAB-02.zip) in both PDFs. Keep each kit in its own directory. [File checksums](books/releases.json)

| Current edition | Download | Read online |
| --- | --- | --- |
| 01 · Foundations & Practice | [Ontology Engineering PDF](https://utopian-yuan.github.io/ontology-book/books/01-本体工程-基础与实战篇.pdf) | [Seven parts and 39 chapters](book/目录.md) |
| 02 · Advanced Enterprise Applications | [Ontology-Driven Intelligence PDF](https://utopian-yuan.github.io/ontology-book/books/02-本体驱动智能-企业进阶篇.pdf) | [14 chapters](book/practice/README.md) |
| Lab `OE-LAB-03` | [Lab ZIP](OE-LAB-03.zip) | [39 chapter exercises, 18 cases and 7 worksheets](examples/lab/README.md) |

<details>
<summary>Earlier editions of Volume 01 and their matching materials</summary>

| Edition | Read or download | Coverage |
| --- | --- | --- |
| Original `OE39-20261226-01` | [464-page PDF](ontology-book.pdf) · [ZIP](OE39-20261226-01.zip) | The PDF embeds the same ZIP. Both downloads predate this revision. |
| Earlier `BPLUS-20261221-01` | [643-page PDF](https://github.com/utopian-yuan/ontology-book/raw/refs/tags/reading-edition-2026-12-21/ontology-book.pdf) · [ZIP](https://github.com/utopian-yuan/ontology-book/raw/refs/tags/reading-edition-2026-12-21/BPLUS-20261221-01.zip) | Six parts and 30 chapters. Use the exercise numbers and materials from that edition. |

</details>

<a id="main-book"></a>

## 01 · Foundations & Practice · Ontology Engineering

**Written and edited by Mengwei Yuan, Jinlong Ma, Zhijian Xu, and Rui Xie**<br>Seven parts, 39 chapters, 294 sections

[Download PDF 01](https://utopian-yuan.github.io/ontology-book/books/01-本体工程-基础与实战篇.pdf) · [Contents](book/目录.md)

<details>
<summary>Browse titles in English</summary>

[Preface](book/00-前言.md) · [How to use this book](book/00-如何使用本书.md) · [Detailed contents by section](book/目录.md)

### Part I · Foundations of ontology engineering

- [1. From information silos to computable semantics](book/01-理解问题/01-从信息孤岛到可计算语义.md)
- [2. Core ontology concepts and their value in engineering](book/01-理解问题/02-本体的核心概念与工程价值.md)
- [3. Defining project scope through business questions](book/01-理解问题/03-用业务问题定义项目范围.md)
- [4. The ontology lifecycle and system architecture](book/01-理解问题/04-本体工程的生命周期与整体架构.md)

### Part II · Business analysis and ontology modeling

- [5. Business discovery and domain analysis](book/02-建立模型/05-企业业务调研与领域分析.md)
- [6. Terminology and concept definitions](book/02-建立模型/06-术语体系与概念定义.md)
- [7. Conceptual models of classes, individuals, properties and relationships](book/02-建立模型/07-概念模型：类、个体、属性与关系.md)
- [8. Identity, identifiers and entity disambiguation](book/02-建立模型/08-身份、标识与实体消歧.md)
- [9. Events, time, states and lifecycles](book/02-建立模型/09-事件、时间、状态与生命周期.md)
- [10. Modeling rules, constraints and cross-department workflows](book/02-建立模型/10-规则、约束与跨部门流程建模.md)
- [11. Ontology reuse, design patterns and modularity](book/02-建立模型/11-本体复用、设计模式与模块化.md)

### Part III · Formalization and validation

- [12. Representing knowledge as RDF triples](book/03-形式化与验证/12-RDF：用三元组表达知识.md)
- [13. Formal semantics with RDFS and OWL](book/03-形式化与验证/13-RDFS与OWL：赋予本体形式语义.md)
- [14. Querying knowledge and discovering relationships with SPARQL](book/03-形式化与验证/14-SPARQL：查询知识与发现关系.md)
- [15. Semantic reasoning and data validation](book/03-形式化与验证/15-语义推理与数据校验.md)
- [16. Formalizing and executing business rules](book/03-形式化与验证/16-业务规则的形式化与执行.md)
- [17. Ontology testing and quality assessment](book/03-形式化与验证/17-本体测试与质量评价.md)

### Part IV · Enterprise knowledge engineering

- [18. Organizing and acquiring enterprise knowledge](book/04-企业知识工程/18-企业知识体系与知识获取.md)
- [19. Parsing and structuring enterprise documents](book/04-企业知识工程/19-企业文档解析与结构化处理.md)
- [20. Ontology-driven knowledge extraction](book/04-企业知识工程/20-本体驱动的知识抽取.md)
- [21. Data mapping, entity alignment and knowledge fusion](book/04-企业知识工程/21-数据映射、实体对齐与知识融合.md)
- [22. Knowledge review, publication and evidence tracing](book/04-企业知识工程/22-知识审核、发布与证据追溯.md)
- [23. Storing, querying and serving knowledge graphs](book/04-企业知识工程/23-知识图谱的存储、查询与服务化.md)

### Part V · Ontologies and artificial intelligence

- [24. How ontologies and large language models work together](book/05-本体与人工智能/24-本体与大语言模型的协作机制.md)
- [25. Ontology-driven retrieval-augmented generation](book/05-本体与人工智能/25-本体驱动的检索增强生成.md)
- [26. Knowledge graphs for retrieval and reasoning](book/05-本体与人工智能/26-知识图谱增强的检索与推理.md)
- [27. Combining ontologies, rules and language models for reasoning](book/05-本体与人工智能/27-本体、规则与大模型的协同推理.md)
- [28. Ontology-driven agents and controlled business actions](book/05-本体与人工智能/28-本体驱动的Agent与受控业务行动.md)
- [29. How an agent runtime uses an ontology](book/05-本体与人工智能/29-Agent运行时怎样使用本体.md)

### Part VI · Enterprise architecture, engineering and governance

- [30. Architecture and technology choices for enterprise ontology systems](book/06-企业架构与治理/30-企业本体系统的架构与技术选型.md)
- [31. A closer look at Palantir Ontology, Foundry and AIP](book/06-企业架构与治理/31-深入理解PalantirOntology、Foundry与AIP.md)
- [32. Building and integrating ontologies in Chinese enterprises](book/06-企业架构与治理/32-国内企业的本体建设与系统集成.md)
- [33. Ontology versioning and collaborative governance](book/06-企业架构与治理/33-本体的版本管理与协同治理.md)
- [34. Implementing and maintaining enterprise ontologies](book/06-企业架构与治理/34-企业本体工程的实施与持续运营.md)
- [35. Adapting and reusing ontologies across industries](book/06-企业架构与治理/35-本体的行业迁移与复用方法.md)

### Part VII · Capstone project — an ontology-based bid management platform

- [36. Turning tender documents into project tasks](book/07-综合实战/36-接手一个真实业务问题：从招标文件到项目任务.md)
- [37. Analyzing tenders and choosing a bid strategy](book/07-综合实战/37-基于本体的投标分析与方案决策.md)
- [38. Drafting bids, automating reviews and coordinating teams](book/07-综合实战/38-投标文件生成、智能审核与业务协同.md)
- [39. Acceptance testing, value assessment and handover](book/07-综合实战/39-综合验收、价值评估与项目交付.md)

### Appendices and afterword

- [A. Chinese–English glossary](book/08-附录/A-中英术语表.md)
- [B. Ontology modeling conventions and design templates](book/08-附录/B-本体建模规范与设计模板.md)
- [C. Engineering checklists and delivery templates](book/08-附录/C-本体工程检查清单与交付模板.md)
- [D. Solutions to exercises and the capstone project](book/08-附录/D-练习与综合实战参考答案.md)
- [E. Experiment setup and instructions for reproducing the examples](book/08-附录/E-实验环境与开源工程复现指南.md)
- [F. Technical standards, open-source tools and further reading](book/08-附录/F-技术标准、开源工具与延伸阅读.md)
- [Afterword](book/99-后记.md)

</details>

<a id="companion"></a>

## 02 · Advanced Enterprise Applications · Ontology-Driven Intelligence

**Written and edited by Jinlong Ma, Mengwei Yuan, Zhijian Xu, and Rui Xie**<br>V2.13

[Download PDF 02](https://utopian-yuan.github.io/ontology-book/books/02-本体驱动智能-企业进阶篇.pdf) · [Contents](book/practice/README.md) · [Separate terms](book/practice/LICENSE.md)

<details>
<summary>Browse all 14 chapters</summary>

[Opening pages and preface](book/practice/00-卷首.md) · [Chapter cross-references](book/practice/README.md)

| Chapter | Question to explore |
| --- | --- |
| [01 · From semantic silos to ontology-driven intelligence](book/practice/01.md) | Can we count two deliveries to the same customer as a single delay? |
| [02 · Palantir Ontology and AIP](book/practice/02.md) | The action was submitted. Was the notification sent? |
| [03 · Ontology, knowledge engineering and enterprise knowledge foundations](book/practice/03.md) | The validation report shows no violations. Are all pump parameters present? |
| [04 · Modeling an enterprise ontology](book/practice/04.md) | How do the six modeling elements apply to one parameter correction? |
| [05 · Objects, states and lifecycles](book/practice/05.md) | If an ID lookup fails, is it safe to fall back to an alias? |
| [06 · Relationships, events, rules and processes](book/practice/06.md) | Do the two records refer to the same machine? |
| [07 · Knowledge engineering for agent governance](book/practice/07.md) | Which measurement does the ±5% tolerance apply to? |
| [08 · Ontology platforms, agent runtimes and governance](book/practice/08.md) | Does receiving the latest event prove that all previous events arrived? |
| [09 · Ontology-driven agent execution](book/practice/09.md) | The task creation request timed out. Why is the account manager still waiting? |
| [10 · Agent governance across industries](book/practice/10.md) | The on-time rate fell from 92% to 80%. Should we assign more staff? |
| [11 · Office automation](book/practice/11.md) | The search returned five documents. How do we know what it missed? |
| [12 · Financial accounting](book/practice/12.md) | How much of a ¥100,000 invoice can go for approval today? |
| [13 · Smart manufacturing](book/practice/13.md) | After a tool change, how can we reconstruct the machining conditions? |
| [14 · The evolution of ontology engineering](book/practice/14.md) | Is a pilot score of 3.90 enough to go live? |

[Appendices A–C](book/practice/appendix.md) · [References](book/practice/references.md) · [Acknowledgments](book/practice/thanks.md)

</details>

## Repository guide

<details>
<summary>Files and checks</summary>

| Directory | Contents |
| --- | --- |
| [books/](books/) | Both PDFs and the [release manifest](books/series.json) |
| [book/](book/) | Volume 01 text, appendices, illustrations and [book manifest](book/manifest.json) |
| [book/practice/](book/practice/README.md) | Volume 02 chapters, original figures, references and [cross-reference manifest](book/practice/manifest.json) |
| [examples/](examples/实验路线.md) | Bid exercise packets, graph queries, industry cases and results |
| [references/](references/research-notes.md) | Sources, standards versions and limits of verification |
| [scripts/](scripts/) | Structure checks, site builder and verification of the original attachments |

</details>

## About VENAEON

[VENAEON (广州启明致远智能技术有限公司)](https://www.venaeon.com/#overview) is based in Guangzhou. Its enterprise AI and digital solutions serve aviation, nuclear power, energy, finance and advanced manufacturing. Three questions recur across these sectors. Where did the knowledge come from? Who can use it? How can we verify the outcome of an action?

<details>
<summary>Product areas and teaching examples</summary>

The table connects [VENAEON’s product areas](https://www.venaeon.com/#solutions) to questions in the book. You can run the exercises without a subscription or access to any of these services.

| Product area | Question | Suggested reading |
| --- | --- | --- |
| **AuraAsk 璟问** · Enterprise Q&A | Is the cited procedure still valid, and may the reader see it? | [Chapter 25 · Retrieval-augmented generation](book/05-本体与人工智能/25-本体驱动的检索增强生成.md) |
| **AuraMeet 璟疏** · Meeting minutes | How do we distinguish statements, decisions, owners and tasks? | [Companion 11 · Office automation](book/practice/11.md) |
| **AuraAudit 璟审** · Automated review | Who should review missing evidence and who should review conflicting evidence? | [Companion 10 · Industry cases](book/practice/10.md) |
| **AuraAgent 璟智** · Agent orchestration | Which step needs authorization? What should we check after a timeout? | [Chapter 28 · Controlled actions](book/05-本体与人工智能/28-本体驱动的Agent与受控业务行动.md) |
| **AuraToken 璟萃** · AI usage governance | Which task incurred each model call and its token usage? | [Companion 08 · Platform governance](book/practice/08.md) |
| **AuraOps 璟维** · IT operations | Does the order of an alert and a change establish the cause of a failure? | [Companion 06 · Events and rules](book/practice/06.md) |

[Industries](https://www.venaeon.com/#industries) · [Project inquiries](https://www.venaeon.com/#contact) · [contact@venaeon.com](mailto:contact@venaeon.com)

</details>

## QQ group

Join **本体工程** in QQ using group number **1135415755** or [open the invitation in QQ](https://qm.qq.com/q/JslKg0rYEQ). On a phone, [save the full-size image](images/qq-group.webp) and select it in the QQ scanner.

<p align="center">
  <a href="images/qq-group.webp"><img src="images/qq-group.webp" width="300" alt="QQ invitation for 本体工程, group 1135415755"></a>
</p>

## WeChat reader group

Join other readers of *Ontology Engineering* to discuss ontology modeling, knowledge graphs and agent engineering. Scan the QR code with WeChat. On a phone, [open the full-size image](images/wechat-group.jpg), save it and select it from your photo album in WeChat’s scanner.

<p align="center">
  <a href="images/wechat-group.jpg"><img src="images/wechat-group.jpg" width="328" alt="WeChat invitation QR code for the Ontology Engineering reader group"></a>
</p>

Use this code **before January 3, 2027**.

## Contributing

[Report an issue](https://github.com/utopian-yuan/ontology-book/issues) or open a pull request. Include the volume number and edition, the chapter and the original sentence. For rule changes, include a synthetic record that produces different outcomes under the two rules. Keep customer data, credentials and materials you lack permission to share out of submissions.

[Contribution guide](CONTRIBUTING.md) · [Verification commands](CONTRIBUTING.md#本地复核) · [Experiment results](examples/results.json)

## Sources and licenses

- The original project uses the [MIT License](LICENSE). See [NOTICE](NOTICE) for attribution. Keep the copyright and license notices when reusing MIT-covered files.
- Separate [terms of use](book/practice/LICENSE.md) apply to the original V2.13 manuscript and its illustrations. Cited literature, standards and third-party materials retain their own terms.
- [Research notes](references/research-notes.md) · [Companion references](book/practice/references.md) · [Contribution guide](CONTRIBUTING.md)
