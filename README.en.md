<div align="center">

![Ontology Engineering, an open book with a branching concept graph](images/logo.svg)

# Ontology Engineering

**From Business Semantics to Trustworthy Intelligent Systems**

[简体中文](README.md) · **English**

[**Start reading**](book/00-如何使用本书.md) &nbsp; [Main book](#main-book) &nbsp; [Companion](#companion) &nbsp; [Run the examples](#run-the-examples) &nbsp; [Downloads](#editions-and-downloads) &nbsp; [Join on WeChat](#wechat-reader-group)

Mengwei Yuan (袁梦伟) and Jinlong Ma (马金龙) &nbsp; [VENAEON](#about-venaeon) · [GitHub](https://github.com/utopian-yuan/ontology-book)

</div>

A supplier sends a ¥100,000 invoice. The buyer has accepted ¥60,000 worth of goods. How much can an AI assistant submit for approval today?

The answer depends on whether the contract allows settlement by line item or requires acceptance of the entire order. This book shows how to use an **ontology** to define delivery, acceptance and settlement, a **knowledge graph** to trace the evidence for each line, and an **agent** to carry out authorized actions and verify the outcome. [Run the example](#run-the-examples) to see what changes when you vary a single contract term.

## Where to start

This guide includes English titles for all 39 chapters of the main book and all 14 chapters of the companion. The chapters, PDFs and most exercise materials are in **Simplified Chinese**. The [bilingual glossary](book/08-附录/A-中英术语表.md) pairs Chinese and English terms.

| Question | Read first | Try it |
| --- | --- | --- |
| Which library book has a missing page? | [Chapter 1 · A damaged book](book/01-理解问题/01-从信息孤岛到可计算语义.md) | Distinguish the work, the edition and the copy that needs repair. |
| If both the contract and the report are genuine, why was the bid returned? | [Chapter 4 · An education tender](book/01-理解问题/04-本体工程的生命周期与整体架构.md) | Trace the third row back to the report and project it actually cites. |
| Do two scans count as independent evidence? | [Chapter 12 · RDF](book/03-形式化与验证/12-RDF：用三元组表达知识.md) · [Two scans](examples/practice/双份扫描.md) | Count registrations, distinct statements and direct assertions separately. |
| The account manager has no task. Is it safe to retry? | [Chapter 29 · Agent runtime](book/05-本体与人工智能/29-Agent运行时怎样使用本体.md) · [Companion 09](book/practice/09.md) | Use the request ID to check creation and assignment separately. |
| How much of the invoice can go for approval? | [Companion 12 · Accounting](book/practice/12.md) | Change only the settlement rule and run the calculation again. |
| A machine tool was replaced. Which tool ID belongs in the incident report? | [Companion 13 · Manufacturing](book/practice/13.md) | Look up the installation in effect at the time of machining. |

## Run the examples

### Replay six cases with the Python standard library

Use Python 3.10 or later. If you already have this branch checked out, run the last command from the repository root.

```sh
git clone --branch feature/ontology-book-1227 https://github.com/utopian-yuan/ontology-book.git
cd ontology-book
python3 examples/practice/replay.py
```

Find the key `发票` (invoice). The expected result is `[100000, 60000, "待复核"]`. The first number is the invoice total. Only line A has acceptance evidence. If all other conditions hold, itemized settlement lets the agent submit ¥60,000 for approval. If the whole order must be accepted, the invoice stays pending review (`待复核`). The example runs in memory and makes no payments.

[Inputs and expected results](examples/practice/README.md) · [Source code](examples/practice/replay.py)

### Check two scans of the same report in a knowledge graph

Python 3.12 is recommended. These commands work on macOS and Linux. For Windows, see [Appendix E](book/08-附录/E-实验环境与开源工程复现指南.md).

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python examples/practice/claims.py
```

Registering two scans leaves `asserted` set to `false`. Explicitly asserting the contract relationship changes it to `true`. Compare two more runs. One omits the page reference for the second scan. The other omits its entire registration. Why does the checklist flag `scan2` in both cases?

[Exercise](examples/practice/双份扫描.md) · [Standards and tested features](book/08-附录/F-技术标准、开源工具与延伸阅读.md)

### Verify the book and build the reading site

After installing the dependencies above, run these commands from the repository root. The site build requires Pandoc. Checking the original PDF attachment also requires Poppler.

```sh
python scripts/check_book_structure.py
python scripts/check_practice.py
python examples/verify_all.py --check
python scripts/build_site.py
python scripts/check_reader_edition.py
```

Open `site/README.en.html` for the English guide or `site/index.html` for the Chinese homepage. For individual experiments, look up the command in the [manifest](examples/manifest.json) and compare the output with the [saved results](examples/results.json). The examples use teaching data. Public procurement notices are cited separately. The results do not establish customer acceptance or business impact.

## Editions and downloads

**Ontology Engineering** follows a company through two bids, from interviews and modeling to evidence review, authorized actions and handover. The main book has seven parts, 39 chapters and 294 sections. For the first exercise, follow the [instructions](先读我.md) and open only the first packet.

**Ontology-Driven Intelligence**, a companion by Jinlong Ma, covers enterprise knowledge foundations and the engineering of agents under governance. Based on V2.13, it contains 14 chapters, 80 illustrations, 132 tables and 45 examples. The books have independent numbering. Use the [cross-reference guide](book/practice/README.md) to move between them.

| Edition | Read or download | Coverage |
| --- | --- | --- |
| This branch | [Main book](#main-book) · [Companion](#companion) · [Lab guide](examples/实验路线.md) | Includes cross-industry cases, changes across standards editions and an RDF 1.2 experiment. |
| Original `OE39-20261226-01` | [464-page PDF](ontology-book.pdf) · [ZIP](OE39-20261226-01.zip) · [Published site](https://utopian-yuan.github.io/ontology-book/book/目录.html) | The PDF embeds the same ZIP. Both downloads predate this revision. |
| Earlier `BPLUS-20261221-01` | [643-page PDF](https://github.com/utopian-yuan/ontology-book/raw/refs/tags/reading-edition-2026-12-21/ontology-book.pdf) · [ZIP](https://github.com/utopian-yuan/ontology-book/raw/refs/tags/reading-edition-2026-12-21/BPLUS-20261221-01.zip) | Six parts and 30 chapters. Use the exercise numbers and materials from that edition. |

## Main book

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

## Companion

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

## Repository guide

| Directory | Contents |
| --- | --- |
| [book/](book/) | Main text, appendices, illustrations and [book manifest](book/manifest.json) |
| [book/practice/](book/practice/README.md) | Companion chapters, original figures, references and [cross-reference manifest](book/practice/manifest.json) |
| [examples/](examples/实验路线.md) | Bid exercise packets, graph queries, industry cases and results |
| [references/](references/research-notes.md) | Sources, standards versions and limits of verification |
| [scripts/](scripts/) | Structure checks, site builder and verification of the original attachments |

## About VENAEON

[VENAEON (广州启明致远智能技术有限公司)](https://www.venaeon.com/#overview) is based in Guangzhou. Its enterprise AI and digital solutions serve aviation, nuclear power, energy, finance and advanced manufacturing. Three questions recur across these sectors. Where did the knowledge come from? Who can use it? How can we verify the outcome of an action?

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

## WeChat reader group

Join other readers of *Ontology Engineering* to discuss ontology modeling, knowledge graphs and agent engineering. Scan the QR code with WeChat. On a phone, [open the full-size image](images/wechat-group.jpg), save it and select it from your photo album in WeChat’s scanner.

<p align="center">
  <a href="images/wechat-group.jpg"><img src="images/wechat-group.jpg" width="328" alt="WeChat invitation QR code for the Ontology Engineering reader group"></a>
</p>

Use this code **before January 3, 2027**. If it has expired, [open an issue to request a new code](https://github.com/utopian-yuan/ontology-book/issues). Please keep your WeChat ID private.

## Contributing

[Report an issue](https://github.com/utopian-yuan/ontology-book/issues) or open a pull request. Include the main book’s edition ID or the companion version, the chapter and the original sentence. For rule changes, include a synthetic record that produces different outcomes under the two rules. Keep customer data, credentials and materials you lack permission to share out of submissions.

[Contribution guide](CONTRIBUTING.md) · [Verification commands](CONTRIBUTING.md#本地复核) · [Experiment results](examples/results.json)

## Sources and licenses

- The original project uses the [MIT License](LICENSE). See [NOTICE](NOTICE) for attribution. Keep the copyright and license notices when reusing MIT-covered files.
- Separate [terms of use](book/practice/LICENSE.md) apply to Jinlong Ma’s companion and its illustrations. Cited literature, standards and third-party materials retain their own terms.
- [Research notes](references/research-notes.md) · [Companion references](book/practice/references.md) · [Contribution guide](CONTRIBUTING.md)
