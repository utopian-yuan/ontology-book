# 附录 E　实验环境与复现指南

本附录按章节列出实验入口。设备检修实验使用合成数据，第 13 章的公告版本案例读取两份公开公告的本地摘编，第 19 章的审批和动作在内存中模拟。

## E.1　运行环境

本书已在 Python 3.12.14 和[固定依赖](../../requirements.txt)下运行。请在仓库根目录执行：

```bash
python -m pip install -r requirements.txt
python examples/verify_all.py --check
```

读者可以自行选择环境管理工具，用 `python --version` 确认当前解释器。若环境无法访问依赖源，可以先阅读正文和保存的[总报告](../../examples/results.json)，但这不算一次新的复现。安装失败时先记录 Python 版本、操作系统、安装命令与错误文本；不要修改预期文件来掩盖环境问题。

清单把八个包及其传递依赖锁定到具体版本，但没有记录每个平台所用发行包的哈希。[pip 的可重复安装说明](https://pip.pypa.io/en/stable/topics/repeatable-installs/)把版本固定与发行包哈希校验列为不同强度：前者减少版本漂移，后者还可核对取得的归档字节。本书目前只验证了特定环境中的安装和运行；不能因为 `==` 版本相同，就声称另一个平台会取得同一 wheel、安装过程可离线复现或供应链来源已核清。若正式发布需要更严格的安装复现，应审查目标平台的原始发行包、为所有依赖提供适用的哈希或受控归档，并按 [pip 的哈希校验要求](https://pip.pypa.io/en/stable/topics/secure-installs/)另跑安装测试；本书没有把临时重新封装的 wheel 当作官方发行包哈希。

### 第一次运行，分别确认用的是哪份书稿、哪个解释器和哪份输入

读者拿到源码包或本地仓库后，先找到放着 requirements.txt、book 和 examples 的那一层目录。PDF 阅读版展示的是排好的书页，随书程序读取的是目录里的数据文件。只下载了单章 PDF 的读者可以先做书内给全输入的纸笔题。想跑原实验时，要另取包含相应文件的同一版源码。将下面几行按原样保存为这一层目录下的 check_root.py。在这里打开终端，输入 `python check_root.py`。它会打印当前目录，再检查两份文件是否存在。

```python
from pathlib import Path

root = Path.cwd()
print(root)
print((root / "requirements.txt").is_file())
check = root / "examples" / "verify_all.py"
print(check.is_file())
```

第一行是你当前所在的位置，后两行在仓库根目录应当都是 True。若一个为 False，先去文件管理器找到该文件所属的目录，再切换终端工作位置。此时安装另一个 RDF 库没有帮助，因为问题发生在寻找书稿文件这一步。下列命令中的 python 指本机可用的 Python 3。若系统命令名为 python3，可统一替换为 python3；Windows 若使用官方启动器，也可以先用 py -3 来选 Python 3。请用同一个解释器执行随后各步。[Python 官方文档，启动解释器](https://docs.python.org/3/tutorial/interpreter.html)

若还没有专供本书的环境，可在仓库中给它取一个不会覆盖现有目录的新名字，例如 .venv-book。执行 `python -m venv .venv-book` 后，新环境有自己的一份解释器和包目录。无需记住激活命令也能使用它：macOS 或 Linux 通常在 `.venv-book/bin/python`，Windows 在 `.venv-book\Scripts\python.exe`。把上方安装依赖和执行总检查两行开头的 python 都换成这个路径。若现有环境已按本书依赖安装并能运行，直接使用即可。[Python 官方文档，虚拟环境目录与解释器](https://docs.python.org/3/library/venv.html#how-venvs-work)

安装完成后，先请解释器报出它自己和两项关键工具的版本。将下面的 Python 程序保存为 check_versions.py，再用同一个解释器执行。输出依次为解释器路径、Python 版本、RDFLib 版本和 pySHACL 版本。打印路径能帮你认出刚才安装软件包的解释器。后两个版本号应与这份书稿的 requirements.txt 核对。

```python
import sys
from importlib.metadata import version
print(sys.executable)
print(sys.version.split()[0])
print(version("rdflib"))
print(version("pyshacl"))
```

按目标逐层检查，就能把“跑不通”缩小到一件可修的事。如果终端不能找到 python，要处理本机的解释器入口；如果能打印 Python 版本但提示没有名为 rdflib 的分发包，核实依赖装进了哪个环境；如果已经能打印库的版本，执行查询只得到一行列名，说明程序读完了指定的图和查询，却还要判断模式是否有匹配。三种情况下书页都可能还没显示任何答案，调整的地方各不相同。

### 把第一次查询当成三次能对账的观察

先用附录 B 最后的课程小图练手。新建一处自己可以写入的练习目录，从该节分别复制 Turtle 和 SPARQL 内容，保存为 course.ttl 和 room.rq。只复制代码框内的数据或查询，不把网页上的语言标签或书中的解释文字放进去。在存放两份文件的目录中运行附录 B 的那一行查询。若用的是虚拟环境，命令开头仍使用已经确认过的解释器路径。命令中的课程文件是输入图，-qf 后的文件是问题，-f csv 要求将答案输出为逗号分隔的表格。读取到三条事实，并不意味着应输出三行答案。

表 E-1　把纸面预期写在运行结果旁边

| 只做哪一件事 | 事前期望 | 若结果不同先看哪里 |
| --- | --- | --- |
| 使用原输入，问 S01 的场地 | room 列下面有 R204 的完整标识 | 数据、查询的命名空间和 S01 拼写是否完全一样 |
| 只将查询中的 S01 改成 S02 | R201 一行 | 修改的是查询文件吗，运行时是否指向这份文件 |
| 只将查询中的 S02 改成 S03 | 仅有列名，没有数据行 | 图中是否额外登记了 S03，是否仍在使用上一份查询 |
| 把查询和数据恢复到书页原样 | 再次得到 R204 一行 | 最初运行和本次运行读的是同一对文件吗 |

先观察原条件，然后只改一个能让答案变化的条件，再恢复原条件。用这三个结果可以发现两类常见错觉。一是把之前截下来的输出误认为程序已经重新执行；二是改了一个文件，命令实际却运行了另一个副本。每次把命令与关键结果并排保存，补上输入文件名。若向同伴求助，交给他能重现的这两份小文件以及实际输出，他就能亲自判断变量是未绑定、结果为空，还是图根本没有解析成功。

准备回到全书总检查时，回到仓库根目录，使用相同的解释器运行 `python examples/verify_all.py --check`。有些实验特意投入一个错误的目标类型或缺字段的工单，要求校验器找到指定的问题；总检查核对“这项错误有没有按预期被发现”。因此教材的坏数据被正确拒绝，可以与总检查通过同时发生。若改了练习目录内的三条课程事实，仓库总检查也不会自动把你的独立文件加入基线。希望把自己的样例纳入项目时，要明确登记输入、预期与运行入口，方法可对照第十四章。[附录 B 的可运行小图](B-本体建模规范.md) · [第 14 章的校验与回归样例](../03-形式化与验证/14-推理、校验与本体测试.md)

### 作者本机隔离环境复现记录：2026-09-24

在 Darwin 27.0.0 arm64 上，作者用已有的 Python 3.12.14 在仓库外 `/tmp` 新建虚拟环境；`sys.prefix != sys.base_prefix`，且 `include-system-site-packages = false`。全新环境只含 `pip 25.0.1` 和[锁定清单](../../requirements.txt)中的八个包。Python 官方[虚拟环境说明](https://docs.python.org/3.12/library/venv.html)支持这种独立 `site-packages` 的检查方法，但它本身不证明另一台机器能取得相同依赖。

该次运行时，所在 shell 的 `python3` 是 3.9.6、没有 `python3.12` 命令；实际使用已安装的 3.12.14 解释器绝对路径创建环境。执行环境无法解析 PyPI，uv 的原缓存目录又不能由当次沙箱直接初始化；为检查**新环境中的运行行为**，作者把本机 uv 缓存里八个已解包版本临时重新封装成 wheel，再以 `pip install --no-index --find-links <临时目录> -r requirements-ontology.txt` 安装（当时的清单文件名）。这里的 `--no-index` 与 `--find-links` 含义见[pip 官方安装说明](https://pip.pypa.io/en/stable/cli/pip_install/)。这一过程没有核验原始发行包的签名、下载可用性或软件供应链来源，临时 wheel 也不随仓库分发。

随后用该新环境的解释器运行当时的 `examples/verify_all.py --check`，退出码为 0；**当时**的报告核对了 15 章、194 个编号标题、49 份 Markdown 的本地链接、JSON/SPARQL 各 5/5、两条指定蕴含、四种基础 SHACL 输入、九条合成审核声明和十二种动作情形。当时的依赖清单 SHA-256 为 `15cfe0c6bad87d589cf8739d616d7641ebff35876c5c97964b96ca2a46058c8d`；后来只改动说明注释、八个版本未变时，清单文本 SHA-256 为 `fcb52e05816bcb4fd50eb67e6dc901d76be2859a01dd86e904b22457000a77c1`。这两个摘要都只是文件文本指纹，不是八个安装包各自的哈希。之后第 12、11 章各增一节，保存的[总报告](../../examples/results.json)在原锁定 `.venv` 中重算为 196 个标题；这些后续改动没有进入**当时**的临时新环境复现。

### 工作树隔离副本复现记录：2026-09-24

第一次隔离副本复现时，作者将当时 Git 跟踪的 212 个文件按工作树内容复制到仓库外的临时目录，逐文件比较 SHA-256，212 个均一致；副本建立独立 Git 索引，供站点构建脚本枚举文件。它包含复制时尚未提交的正文与实验改动，不使用原仓库的虚拟环境或生成目录。副本内用同一台机器已有的 Python 3.12.14 新建虚拟环境，确认未启用系统 `site-packages`，只安装 `pip 25.0.1` 和清单固定的八个包。安装仍使用上文所述的本机缓存重封装 wheel，而非从官方源下载。

在该副本运行总入口 `--check`，退出码为 0：核对 15 章、196 个编号标题、49 份 Markdown、0 个失效的本地链接；再运行 `scripts/build_site.py`，生成 67 个 HTML 页面并通过本地链接和锚点检查。这是**当时 212 文件快照**的独立环境结果。

补入第 12 章审核关系视图实验后，作者又把**当时 214 个 Git 跟踪文件**按工作树内容复制到另一临时目录，逐项 SHA-256 均一致，并建立新的独立 Git 索引。此次没有重新下载或安装依赖，而是复用上一次位于仓库外的独立 Python 3.12 虚拟环境。新副本的总入口 `--check` 与站点构建均退出 0：15 章、196 个编号标题、49 份 Markdown、0 个失效本地链接，站点仍为 67 个 HTML 页面且本地锚点通过。它验证**该次快照**可在同机另一目录、独立于仓库 `.venv` 的环境运行；仍不证明后续改稿、官方源安装、另一台机器、外部读者、真实数据或真实业务系统验收。

在上述副本检查之后，作者又针对**当时含第 1、2、4 章文字校对的工作树**新建一套 Python 3.12.14 虚拟环境，检查 `sys.prefix != sys.base_prefix` 且 `include-system-site-packages = false`；该环境只含 `pip 25.0.1` 与清单中的八个固定版本。由于该次仍未取得官方源下载安装证据，依赖由前述本机缓存临时 wheel 通过 `pip --no-index --find-links` 安装。在该次工作树运行总入口 `--check` 退出 0：15 章、196 个编号标题、49 份 Markdown、0 个失效本地链接，十二种模拟动作仍通过；运行站点构建生成 67 个 HTML 页面，所有本地链接和标题锚点通过。报告当时暂存于仓库外临时目录，不是发布物。此次验证了**该次工作树在新依赖环境中运行**；此前的 214 文件副本验证了**更早快照在独立目录运行**。两次证据都不自动覆盖后续改稿，也不能合并称作在另一台机器或官方源安装后复现。最新状态以重新运行总入口与站点构建所得报告为准；未验证项仍见总报告的 `unverified` 列表。

## E.2　按章节拆开检查

第 13 章的公告版本案例使用 RDFLib 自带的查询工具。先从仓库根目录进入数据所在的目录，再运行一行查询。下面两条分别按一次回车，适用于 Bash、Zsh 和 Windows PowerShell。如果使用未激活的虚拟环境，在第二行用刚才查得的完整解释器路径调用 Python。两天查到的投标截止时间不同，联合体要求应当相同。[数据、查询与预期](../../examples/03-formalization/ch13-sparql/notice-versions/README.md)

```bash
cd examples/03-formalization/ch13-sparql/notice-versions
python -m rdflib.tools.sparqlquery guangzhou.ttl -qf as-of.rq -f csv
```

接着做下表的实验时，请回到仓库根目录。PDF 中的弯箭头若出现在长行的续排处，只提示这行内容接到下一排。输入时略去箭头，把同一路径内被分开的字符直接接回，中间不添加空格。上面的公告查询在三个终端里都只占一条命令。

| 章节 | 命令 | 正常应看到什么 |
| --- | --- | --- |
| 第 3 章逐条判定 | `python examples/shared/case/answer_baseline.py --explain-cq02 --check` | 三条合成记录分别给出 `r1` 截止日已到、`r2` 入选、`r3` 草稿且无生效起日；记录位置和文件摘要仅指向教学输入，不证明真实来源 |
| 第 3 章输入变化 | `python examples/shared/case/check_cq02_sensitivity.py --check` | 原题为 `r2`，改问 2 月 28 日为 `r1`，换设备或在内存中把 `r2` 改草稿均为空；固定 `r2` 与固定空答案都无法通过全部四项 |
| 第 3 章 CQ-04 范围 | `python examples/shared/case/check_cq04_scope.py --check` | 独立内存副本中新增指向 `EQ-18` 的草稿或未来生效版时，CQ-04 均有记录，指定 3 月 5 日的参数化 CQ-02 仍为空；已批准且当日生效时两题同答。JSON 与 RDF/SPARQL 均按保存结果复核，不改主样本 |
| 第 10—15 章 | `python examples/03-formalization/verify_all.py` | JSON 5/5；主案例模块 109 条；RDF 64 条；SPARQL 5/5；主案例蕴含 2/2；原创本体离线导入 3 份且缺件时报错；SHACL 4/4；无预推理的子类路径对照；同一错误目标的无推理／RDFS 预推理结果相反 |
| 第 13 章参数变式 | `python examples/03-formalization/ch13-sparql/check_cq02_parameters.py --check` | 同一显式实例图上，固定 CQ-02 查询一直返回 `r2`；绑定设备和日期的新查询依次得到 `r2`、空、`r1`，与 JSON 和人工预期一致；未运行远端端点 |
| 第 13—14 章双截止日反例 | `python examples/03-formalization/ch13-sparql/check_cq02_endpoint_multivalue.py --check` | 同一 `r2` 有两个不同截止日时，CQ-02 可保留一行或产生两行同一 ID；现有形状均通过，内存中临时加入的 `sh:maxCount 1` 对两例各报一条违规；主图与主形状不变 |
| 第 13 章快照语境 | `python examples/03-formalization/ch13-sparql/check_snapshot_context_gap.py --check` | 只在内存中改 JSON 顶层提问日期：普通基线从 `r2` 变 `r1`，实例图和固定查询不变；绑定新日期的查询返回 `r1`；主文件不改 |
| 第 12、14 章关系路径 | `python examples/03-formalization/ch14-validation/check_relation_path.py --check` | 两跳属性路径找到 `CMP-17`，原图没有组件到项目的 `inProject` 直连；只在内存中误加直连后，OWL-RL 因该属性的域将组件推为设备，CQ-01 多出组件；主文件不改 |
| 第 6 章数量值扩展 | `python examples/shared/case/measurement_semantics.py --check` | 同一压力数值在 MPa/kPa 中可折算一致；规格、晚一小时读数和缺单位记录均不能作为同一次观测直接合并 |
| 第 12 章导入内容锁定 | `python examples/03-formalization/ch12-owl/import_demo/verify_import_lock.py --check` | 三份原创文件的摘要与锁定记录一致；沿用版本 IRI 的改写文件虽能解析，却被内容检查拒绝 |
| 第 12 章见证差别 | `python examples/03-formalization/ch12-owl/check_separate_witnesses.py --check` | 同过程和分开过程两组经本地 OWL-RL 都得到演示类；分开组的有限解释没有共同过程见证，缺输入组未取得类型。只运行自造表达式，不加载 IOF |
| 第 12 章主题词与类层级 | `python examples/03-formalization/ch12-owl/check_skos_boundary.py --check` | 两条资源都被主题路径检索到；只有有独立类断言与子类公理的修订版得到工程文档类型 |
| 第 8 章双时间反事实 | `python examples/shared/case/bitemporal_revisions.py --check` | 同一个业务日 3 月 5 日：按 3 月 5 日所知返回 `r2`，按 3 月 6 日迟录截止日更正后的所知返回空；脚本锁定仅 `effective_until` 变化、两段 `status=approved`，没有模拟撤销批准 |
| 第 9 章规则选版反例 | `python examples/shared/case/rule_version_contrast.py --check` | 3 月 31 日发生、4 月 2 日评估的事件按两种日期分别选 v1、v2；4 月 1 日边界事件都选 v2。选版政策未获批准，也没有业务动作 |
| 第 16 章审核时点对照 | `python examples/shared/maintenance-review/check_review_timeline.py --check` | 固定业务查询日，09:15:30 缺已审核生效起日故 CQ-02 为空，09:16:30 出现 `r2`；09:17:30 才有批准日期声明。账本无候选入库或数据库系统时间 |
| 第 16 章来源定位边界 | `python examples/04-applications/ch16-ingest/check_locator_bounds.py --check` | 原始 CSV 源行 2、文本行 6 通过；表头行 1、文本行 0、越界和布尔值等八种错误定位被拒绝。只检查本例简化 CSV 和逐字文本锚点，不检查业务语义 |
| 第 16 章审核后缀 | `python examples/04-applications/ch16-ingest/check_review_suffix.py --check` | 3 月 6 日合法撤回不改变 3 月 5 日的历史视图；更后的非法再次批准、倒序决定和缺审核员使整份账本在当前时点查询时被拒绝。只检查本书状态机，不验证真实审批或全部 PROV 约束 |
| 第 14 章推理配置对照 | `python examples/03-formalization/ch14-validation/compare_validation_modes.py --check` | 相同输入、本体和形状下：无推理时 1 条 `sh:class` 违规；RDFS 预推理后 0 条；显式类型仍不存在 |
| 第 14 章子类路径对照 | `python examples/03-formalization/ch14-validation/check_shacl_subclass.py --check` | `inference="none"` 且无额外本体图：子类边在数据图时，`sh:class` 通过、`sh:targetClass` 选中缺目标工单；只在形状图时均不发生；两个父类的直接类型仍不存在 |
| 第 14 章工单状态范围 | `python examples/03-formalization/ch14-validation/check_work_order_status_scope.py --check` | 同一份缺目标工单只切换 `open/closed`，现有形状两次都报告 `MinCount` 违规；主形状没有实现“只检查未关闭工单” |
| 第 14 章隔离的条件形状 | `python examples/03-formalization/ch14-validation/check_conditional_work_order.py --check` | 六组状态与目标对照：假设形状让 `closed` 缺目标通过，但仍拒绝已填的错误类型、缺状态与未知状态；主形状不变 |
| 第 14 章函数属性对照 | `python examples/03-formalization/ch14-validation/check_functional_vs_max_count.py --check` | 第二个工单目标在未展开图上触发一条 `sh:maxCount` 违规；临时函数属性让 OWL-RL 推出 `EQ-17 sameAs EQ-18`，再加临时相异声明才出现冲突诊断；主本体不变，未做写入门禁 |
| 第 14 章临时互斥对照 | `python examples/03-formalization/ch14-validation/check_disjointness_contrast.py --check` | 四组内存输入中，只有错误工单加临时互斥公理时，OWL-RL 7.6.2 写出 1 条指向 `CMP-17` 的互斥诊断；主本体不变 |
| 第 14 章显式否定对照 | `python examples/03-formalization/ch14-validation/check_negative_assertion.py --check` | 主图缺失、`CL-004` 被拒、假设图显式否定与同对正反并存分开报告；脚本只核对 RDF 编码，不运行 OWL 2 一致性推理器 |
| 第 14、16 章物化撤回对照 | `python examples/03-formalization/ch14-validation/check_retraction_materialization.py --check` | 只从旧 OWL-RL 展开图删除正向显式关系时，旧逆向结果仍在且再次展开可反推正向关系；从当前显式图重新展开则两者均无，若另有独立显式逆向关系则两者仍获支持。本例没有撤回真实账本或实现增量失效 |
| 第 13—14 章修订重叠反例 | `python examples/03-formalization/ch13-sparql/check_revision_conflict.py --check` | 临时加入重叠 `r4` 后，CQ-02 返回 `r2`、`r4` 两项；当前形状仍通过；独立 SELECT 查询与 Python 日期计算都检出一对重叠，范围对照均为空，回答策略要求人工处理冲突 |
| 第 10、12 章单项 | `python examples/03-formalization/ch12-owl/assemble_modules.py --check` 与 `python examples/03-formalization/ch12-owl/import_demo/verify_imports.py` | 五个本地源码模块与发布文件三元组相同；导入小例区分取件前、取件后和推理后 |
| 第 16 章 | `python examples/04-applications/ch16-ingest/verify_ingest.py --check`；`python examples/04-applications/ch16-ingest/identity_reconciliation.py --check`；`python examples/04-applications/ch16-ingest/sqlite_mapping.py`；`python examples/04-applications/ch16-ingest/prov_projection.py --check` | 早期 `CL-001`；当前九条合成声明；同名设备候选有两条，只有审核设定的链接使正确别名出现，错误链接污染工单与另一项目查询；另一个源行／设备反例错连时让工单目标多出 `ASSET-ROW-17`、设备获得 `SourceRecord` 类型；SQLite 两行映射；来源图十一条候选、十二次审核、历史十条发布和一条失效 |
| 第 18 章 | `python examples/04-applications/ch18-rag/evaluate.py --check`、`python examples/04-applications/ch18-rag/check_graph_projection.py --check`、`python examples/04-applications/ch18-rag/check_link_errors.py --check`、`python examples/04-applications/ch18-rag/check_access_scope.py --check`、`python examples/04-applications/ch18-rag/check_index_freshness.py --check` 和 `python examples/04-applications/ch18-rag/check_citations.py --check` | 四道有正例证据题：原始词面首条 3/4、事后 ID／日期加权 4/4、结构化路径 4/4；CQ-04 两种文本排序仍返回片段；三条相同的关系边在推迟生效日或改草稿后不变，但 CQ-02 由 `r2` 变为空；漏标后空结果、错标后选 `K09`；A 先取 top-1 再过滤为空，先限定可见范围则得 `K03`，B 的图答案需单独受控；分别撤回 `CL-003` 与 `CL-007`：前者使图答案和当前合格片段变空，旧索引仍选 `K03`；后者不改变本题图答案或 `K03` 的资格；九个引用样例中六条仅指针有效 |
| 第 18 章可选生成准备 | `python examples/04-applications/ch18-rag/generation_trial.py --check` | 五题两路共十条提示计划通过检查；**没有调用模型，也没有生成答案质量分数** |
| 第 19 章 | `python examples/04-applications/ch19-agent/simulate.py --check` | 十二个场景；规程重叠或执行前来源撤回阻止新任务，正常路径生成一张待人工复核任务，执行后来源撤回只留下历史重试结果 |
| 第 19 章响应丢失反例 | `python examples/04-applications/ch19-agent/check_unknown_outcome.py --check` | 同一 `no_response` 对应提交前 0 张或提交后 1 张；无服务端契约的盲重试使后者变 2 张；假服务按稳定键去重时回到原任务 ID，同键改内容报冲突。它不连接外部系统，也不重跑主动作前置检查 |
| 第 17 章 | `python examples/04-applications/ch17-services/dataset_scope.py --check`、`python examples/04-applications/ch17-services/validation_gate.py --check` 和 `python examples/04-applications/ch17-services/check_reviewed_relational_view.py --check` | 当前图只返回 `EQ-17`，扫描所有命名图还会看到旧图的 `EQ-18`；空默认图的 SHACL 合格但焦点为零，并集因混入旧关系而违规；先写后验留下错误工单，先验后发布拒绝它并接受另一份已补目标工单；`WO-RACE` 两份候选各自合格、盲目并入旧增量后违规；临时 SQLite 的审核时点视图从原始两行中分别选出旧值、空档、新值；没有测试真实 Fuseki、Ontop、R2RML、身份权限、事务或并发线程 |
| 第 15、22 章 | `python examples/03-formalization/ch15-quality/check_quality.py --check`、`python examples/05-engineering/ch22-governance/check_revision_contract.py --check`、`python examples/05-engineering/ch22-governance/change_impact.py --check` 和 `python examples/05-engineering/ch22-governance/class_migration.py --check` | 26 条定义存在；状态—类型映射、公理变更和删类迁移的隔离反事实与保存结果一致 |
| 设备检修实验的数据流 | `python examples/shared/maintenance-review/run_pipeline.py --check` | 九条审核声明进入查询图；CQ-02 返回 `r2`，选择 `K03` 供读者核对，八条声明支撑内存任务提案；`K03` 不进入审批摘要，排除状态或事件类型会使对应答案消失 |

所有 `--check` 命令将新算结果与仓库保存的预期比较；对应输出文件与输入解释在[案例](../../examples/shared/case/README.md)、[本体](../../examples/03-formalization/README.md)、[来源](../../examples/04-applications/ch16-ingest/README.md)、[架构](../../examples/05-engineering/ch21-architecture/README.md)、[检索](../../examples/04-applications/ch18-rag/README.md)、[动作](../../examples/04-applications/ch19-agent/README.md)和[治理](../../examples/05-engineering/ch22-governance/README.md)目录。两时间反事实的系统所知日期全由作者设定，只能教读者区分提问，不能还原真实系统历史。第 26 章的[迁移卡](../../examples/05-engineering/ch24-migration/nuclear-design.md)没有可执行行业实验。

**读者复现、固定题集回归和本体发布是三档不同证据。** 本书的短练习让读者看见一处输入变化怎样改变答案；总入口核对作者预置输入与预期是否仍一致，但题目、数据和预期均由作者选定。[OWLunit 原项目](https://github.com/luigi-asprino/owl-unit)把能力问题、SPARQL 查询、可选的教学输入数据和预期结果组织成可运行的单元测试；[ODK 原项目](https://github.com/INCATools/ontology-development-kit)还把质量控制、持续集成和发布组织成生命周期工作流。它们为扩大测试范围提供工程参照，本书没有运行这些工具，也没有因此完成术语审校、跨平台复现或正式本体发布。读者若要移植实验，应保留输入类别、查询和预期三者的绑定，并在目标平台重新检查推理、校验、导入及权限。

## E.3　遇到失败先定位哪一层

若模块等价检查失败，先看是否只编辑了 `modules/*.ttl` 而没有审查并更新 `ontology.ttl`；不要无条件覆盖发布文件，应确认新增公理对查询和推理的影响。若离线导入实验报告缺件，核对版本 IRI 是否在本地目录中有对应文档、文档头是否声明同一版本；不要把缺依赖当成空图继续推理。若内容锁定检查失败，先对照改动文件与已审查的[锁定记录](../../examples/03-formalization/ch12-owl/import_demo/catalog-lock.json)；合法更新应先审查新公理和推理后果，再发布新的版本 IRI 与摘要，不能只重算旧版本的哈希以求通过。若 RDF 映射与 JSON 预期不一致，先定位 ID、状态、日期和映射字段，再判断是样本变了还是程序错了。第 6 章数量值实验若给出意外的比较结果，应分别核对大小写敏感的单位、带时区的观测时间、记录角色和量种；不能只改换算系数让预期通过。若 SPARQL 多出一个修订版，优先看审批状态和生效期过滤，不要直接扩大预期答案；若区间审计与 Python 计算不一致，再看半开区间边界、开放终点、比较范围和查询引擎的日期比较行为。若 SHACL 错误样本意外通过，核对形状选中的焦点节点、数据图、额外本体图和 `inference` 配置；RDFS 值域蕴含可能使当前 `sh:class` 检查放行该样本。若身份反例多出意料外的别名，先看图里是否加入了被拒绝的设备链接，或误把源行与设备写成 `sameAs`；核对两端 IRI 的所指，不要把同名候选当成审核决定。若 SQLite 映射失败，核对 CSV 哈希、复合主键、参数查询结果与候选 ID 是否一致；若来源审核失败，核对文件哈希、行锚点、审核与撤回顺序。若旁路来源图与账本不一致，先看源片段、决策顺序与发布/失效关系；不能为了让 `CL-004`“查得到”而把它的业务三元组直接加入图。真实资料改版不能保留旧哈希而仍声称来源未变。

若物化撤回对照与保存结果不一致，先确认 `ontology.ttl` 的逆属性公理、`data.ttl` 的正向边，以及实验是否从未展开的显式图重新开始。不能把旧展开图里剩下的逆向边当作独立审核来源；反过来，新图缺边也不是现实中的否定证明。该实验没有测试推理服务的增量撤回机制。

检索结果差异需先核对九段语料和人工标注是否被更改；单次命中率并不构成模型生成评估。边表投影反例若不同，检查 `data.ttl` 中三条适用关系、`r2` 生效起日和状态，以及固定 `cq02.rq`；该脚本不运行 GraphRAG。可见范围反例若不同，还需检查两份作者预置的片段列表及图查询许可；它不是登录或真实 ACL 测试。索引滞后反例若不同，检查两份独立内存撤回的时点、`CL-003` 与 `CL-007` 的状态，以及手写的 `K03` 三条必要依赖；前者撤回应使本题的 `K03` 失去资格，后者撤回不应误伤它。该脚本没有运行真实索引器。引用指针检查失败时，先分清 ID 不存在、文本指纹不符和作者标为非当前三种状态；即使机器检查通过，也需人工阅读声明与被引文字是否匹配。动作实验差异需查看审批摘要、过期时间、状态版本、证据 ID 与幂等键。设备检修实验的流水线若失败，先检查来源哈希、当前批准声明与发布图是否一致，再看 SHACL、查询、候选片段、由结果生成的提案摘要和模拟审批；不要改预期报告让断开的数据流“通过”。总入口还会比对目录与书稿清单中 26 章和六个附录的编号标题；发现 Markdown 链接错误时，按报出的本地路径修复。总入口只检查本地文件存在；阅读站点构建额外检查 HTML 锚点，二者都不验证外网链接仍可访问或内容仍正确。

可选模型运行另见[第 18 章实验说明](../../examples/04-applications/ch18-rag/README.md)。它需要读者另行安装本地模型；`--check` 通过只能证明输入计划按当前合成资料生成，不能证明 Ollama 通信或模型表现。真实运行后先检查模型 digest、结束原因、输出 JSON 以及是否有未在 `claims` 中列出的实质断言，再按人工复核表审读语义支持。作者当前尚无真实模型运行记录。

读者有意改动样本做练习时，先复制工作目录或记录变更，改完后恢复或更新所有受影响的人工预期，并解释答案为什么应变化。对真实项目也应保持这种顺序：先判断业务预期，再调整测试与实现。

## E.4　下载全书与离线阅读

想离线阅读或打印时，从仓库首页下载全书 PDF。书签可以直接跳到各章和附录。动手练习时，从同一仓库的 `examples/` 目录取数据与程序。以第 26 章为例，进入 `examples/05-engineering/ch24-migration/` 就能找到书页上的目录查询程序。[下载全书 PDF](https://raw.githubusercontent.com/utopian-yuan/ontology-book/main/ontology-book.pdf) · [仓库首页](https://github.com/utopian-yuan/ontology-book)

想在本机浏览章节网页，可以用 Git 克隆仓库，安装 Pandoc，然后在仓库根目录运行下面的命令。

```bash
python scripts/build_site.py
```

用浏览器打开 `site/index.html`，从目录进入章节。章节配图和随书样本都在本地，链接到外部规范、论文和原公告时需要联网。

## E.5　本地 Agent 运行时的环境、测试数据与回放方法

在仓库根目录激活装有随书依赖的 Python 3.12 环境。第 20 章使用 RDFLib、Python 自带的 SQLite 和子进程管道。打开同目录的 `model.ttl` 与 `feedback.ttl`，分别找到 `concerns` 的定义域、F17 的证据与 D4 针对 E2 的确认。下面两条命令会为各用例创建临时数据库，打印结果后自动收起。默认固定选择器不需要账号或模型下载。[第 20 章本地程序](../../examples/04-applications/ch20-runtime/replay.py)

```bash
python examples/04-applications/ch20-runtime/replay.py normal --check
python examples/04-applications/ch20-runtime/replay.py all --check --brief
```

第一条看 `selector`、`context`、`proposal_candidate`、`first_session_requests` 与 `receipt`。第二条比较新增工单、成功回执与最终关联。单独把 `normal` 换成 `lost` 可观察服务断线后，第二个进程在同一份数据库中读回原请求 K17 的 T9。若要从已运行的本地 Ollama 取提案，用 `--ollama` 指定已安装的完整模型名，结果中的选择器会变为模型名。记录运行环境和候选原文，便于解释同一工具和数据为何得到不同提案。

## E.6　样本编号与四轮动手实验

把首读题和完整实验分开放置的做法，参考了李博杰开源书的学习入口。本节的材料、命令和输出对应本书自己的样本。[参考书的学习指南](https://github.com/bojieli/ai-agent-book/blob/main/docs/zh-CN/LEARNING.md) · [斯坦福《Ontology Development 101》](https://protege.stanford.edu/publications/ontology_development/ontology101.pdf)

书中反复出现的编号各指向不同层次，不是同一种“知识节点”：

| 看到的编号 | 在本书合成案例中指什么 | 不要读成什么 |
| --- | --- | --- |
| `PRJ-01`、`EQ-17`、`CMP-17`、`WO-04`、`EVT-04`、`PER-01` | 项目、设备、组件记录、工单、更换事件和人员的样本 ID；原始值见[案例记录](../../examples/shared/case/records.json) | 真实项目、设备或人员档案 |
| `PROC-07`、`PROC-07@r2` | 规程身份与它的一次具体修订；`r2` 的批准状态和生效期属于修订版 | “编号较大就必然当前适用” |
| `CL-003`、`K03`、`CQ-02` | 一条候选／审核声明、一个作者编写的检索片段、一道能力问题；它们分别见[审核账本](../../examples/04-applications/ch16-ingest/claims.json)、[教学语料](../../examples/04-applications/ch18-rag/corpus.json)与[问题表](../../examples/shared/case/README.md) | 三者是同一证据；`K03` 已通过用户阅读权限检查 |
| `R-01`、`APP-001`、`TASK-REV-001` | 作者设定的复核策略、预置模拟审批和内存中的待人工复核任务；见[动作说明](../../examples/04-applications/ch19-agent/README.md) | 行业规程、真实签字或外部任务系统回执 |

第一次阅读只需记住一条链：**样本记录提出问题，获审声明参与构图，查询返回修订版，文本片段供读者核对措辞，模拟动作另过审批关口。** 后面的实验会逐项展示哪些连接已经运行、哪些仍是作者假设。

### 最小实验地图

下面每行只给**第一次进入该主题**时的一个命令。从仓库根目录运行；除普通 JSON 基线外，先按[附录 E](E-实验环境与复现指南.md)安装固定依赖。`--check` 会重新计算并比对仓库中保存的教学结果，不表示检查了真实业务系统。每个入口的输入、反例和局限见对应说明；下方四次动手则给出适合连读的顺序。

| 主题与详细说明 | 第一次只跑 | 先核对什么 |
| --- | --- | --- |
| [普通数据基线](../../examples/shared/case/README.md) | `python examples/shared/case/answer_baseline.py` | CQ-02 为 `PROC-07@r2`，CQ-04 为空；还没有本体推理。 |
| [显式图查询](../../examples/03-formalization/README.md) | `python examples/03-formalization/ch13-sparql/run_queries.py --check` | 同一合成样本的五题仍是 5/5；要看新增的蕴含与约束，再运行下方第二次动手的另两条命令。 |
| [来源审核](../../examples/04-applications/ch16-ingest/README.md) | `python examples/04-applications/ch16-ingest/verify_ingest.py --check` | 当前视图有九条获审的**合成声明**；它们没有覆盖整张实例图。 |
| [证据片段选择](../../examples/04-applications/ch18-rag/README.md) | `python examples/04-applications/ch18-rag/evaluate.py --check` | 四道有指定证据的题中，原始词面路径命中 3/4，图辅助路径命中 4/4；第五道空答案题另算，不能据此比较真实 RAG 性能。 |
| [模拟行动](../../examples/04-applications/ch19-agent/README.md) | `python examples/04-applications/ch19-agent/simulate.py --check` | 正常路径在内存中生成 `TASK-REV-001`；还要看撤回、重试和拒绝情形，不能把 ID 当成外部回执。 |
| [设备检修实验复盘](../../examples/shared/maintenance-review/README.md) | `python examples/shared/maintenance-review/run_pipeline.py --check` | 沿九条获审声明找到 CQ-02 的 `r2`、展示片段 `K03` 和模拟任务；`K03` 不进入行动提案。 |

读完主线再检查维护问题：[命名图范围](../../examples/04-applications/ch17-services/dataset_scope.py)可先运行 `python examples/04-applications/ch17-services/dataset_scope.py --check`，比较空默认图、当前图与全部命名图；[术语质量](../../examples/05-engineering/ch22-governance/README.md)可先运行 `python examples/03-formalization/ch15-quality/check_quality.py --check`，查看 26 个术语的中文标签和定义是否齐备。这两项检查分别不能证明权限正确或定义已获专家认可。需要一次核对全部固定实验、目录和链接时，最后运行 `python examples/verify_all.py --check`；它是回归入口，不宜代替前述逐步观察。

从网页或章节 Markdown 可以直接复制代码。PDF 适合在代码旁对照说明；有些阅读器在复制相邻的英文引号和汉字时会多出一个空格。第 13 章的小图中，备注值是两个字“借入”。若自己输入的查询意外返回空，先对照本地章稿检查引号内第一个字符，再核对命名空间。原材料中本来存在的空格应按原样保留。

### 第一次动手：先用普通数据回答问题

从仓库根目录打开[合成记录](../../examples/shared/case/records.json)与[五题预期](../../examples/shared/case/expected-answers.json)，先找到快照日 `2026-03-05`。然后运行只用 Python 标准库的基线，不必安装 RDF 工具：

```bash
python examples/shared/case/answer_baseline.py
```

本地实际输出中，`CQ-02_effective_procedures` 是 `["PROC-07@r2"]`；`CQ-04_recorded_procedures_for_EQ-18` 是空列表。前者只在这份记录和日期筛选规则下成立；后者只表示**当前快照未记录把备用泵列为适用对象的修订版关系**，没有检查批准与有效期。基线脚本没有加载本体、运行推理或核对真实审批。完整五题及边界见[案例说明](../../examples/shared/case/README.md)。

再运行 `python examples/shared/case/answer_baseline.py --explain-all --check`：在[五题逐条报告](../../examples/shared/case/cq-explanations.json)中先找 CQ-01 的两个设备、CQ-03 被排除的已关闭工单、CQ-04 的三个非目标规程，以及 CQ-05 入选事件。单看 CQ-02 时，也可运行 `python examples/shared/case/answer_baseline.py --explain-cq02 --check`，在[单题报告](../../examples/shared/case/cq02-explanation.json)中核对 `r1` 的截止日、`r2` 的四项通过条件和 `r3` 的两个排除理由。记录位置和文件摘要只能让你复核**这份合成 JSON**，尚不能追到真实规程的批准来源。

若想检查 CQ-02 是否只是碰巧答对固定样本，运行 `python examples/shared/case/check_cq02_sensitivity.py --check`。它保留原始正例，再分别改查询日、改提问设备、仅在内存中改动批准状态；四个预期结果和测试盲区见[第 3 章](../01-理解问题/03-用业务问题定义项目范围.md)。

接着把 `r2` 的截止日改成查询当天。先预测当天是否还能命中，再做下面的实验。将这段 Python 保存为仓库根目录下的 `try_cutoff.py`，在同一目录运行 `python try_cutoff.py`。程序只改本次读进内存的副本。

```python
import json
from datetime import date
from pathlib import Path
from examples.shared.case.answer_baseline import effective_procedures

source = Path('examples/shared/case/records.json')
records = json.loads(source.read_text(encoding='utf-8'))
for revision in records['document_revisions']:
    if revision['id'] == 'PROC-07@r2':
        revision['effective_until'] = '2026-03-05'
print(effective_procedures(records, 'EQ-17', date(2026, 3, 5)))
```

预期输出是 `[]`：`r2` 在截止日当天不再命中，`r1` 已过期，`r3` 仍是草稿。这个反例由读者可见的一处条件变化造成；它既不证明现实中没有别的规程，也不改变主案例文件。若结果不同，先核对所运行脚本、输入文件、查询日和筛选条件，再去改预期。

### 第二次动手：只比较确实增加的能力

使用 Python 3.12 和[固定依赖](../../requirements.txt)准备环境，命令与解释器路径的排查见[附录 E](E-实验环境与复现指南.md)。环境就绪后，从根目录运行：

```bash
python examples/03-formalization/ch13-sparql/run_queries.py --check
python examples/03-formalization/ch12-owl/show_inference.py
python examples/03-formalization/ch14-validation/validate_shapes.py
```

第一条将五条 SPARQL 答案与同一份人工预期比对；它们仍是 5/5，**没有比普通 JSON 基线多答出一道题**。第二条观察类层级和逆关系带来的两项指定蕴含，还对照同一条资产查询在展开前后的不同答案；被推出来的类型不能当作源台账事实。第三条分别给正确、缺目标、目标类型错误和修正数据运行 SHACL；报告的是给定图与形状、给定推理配置下的符合情况。具体输入、输出和另一个“启用 RDFS 反而放行错误目标”的反例见[本体实验说明](../../examples/03-formalization/README.md)。

### 第三次动手：撤回一条依据后，答案是否一起失效

前两步只处理同一份固定样本；真实资料却会更新、被纠错或撤回。先确认本书的合成审核账本目前发布了什么，再运行一个**不写回文件**的撤回反事实：

```bash
python examples/04-applications/ch16-ingest/verify_ingest.py --check
python examples/04-applications/ch18-rag/check_index_freshness.py --check
```

第一条应列出九条当前批准并发布的合成声明，其中包括规程适用性 `CL-003`。第二条的报告以同一业务查询日 2026-03-05 为准：10:00 的审核视图中，CQ-02 返回 `PROC-07@r2`；在内存副本里于 10:15 撤回 `CL-003` 后，10:30 的图答案为空，**未更新的教学文本路径仍取 `K03`**，而作者手写的声明依赖检查不再允许它支持“现行适用”的回答。请在[保存的反事实报告](../../examples/04-applications/ch18-rag/index-freshness-results.json)中分别找到 `graph_answer`、`unchanged_index_exact_weighted_text_top1`、`missing_k03_dependencies` 和 `answer_policy`，解释它们为什么不能合并成一个“检索正确率”。

这一步比较合成审核记录、内存图与九段自写文本。`current=true` 和文本摘要未变，只说明该片段本身没有改。它能否继续支持现行答案，仍要查上游声明的当前资格。第 19 章另从一条独立时间线观察模拟动作。执行前撤回能阻止新任务，成功后撤回时旧请求的模拟报告仍指向原任务 ID。接下来如想设计自己的评价题，可以查第 15 章；若想追踪撤回实际传到哪一层，可以查第 24、25 章。这几章分别给图、检索材料、最终答复和外部动作规定了所需证据。 [评价模型质量](../03-形式化与验证/15-评价模型质量.md) · [版本与变更](../05-工程化与治理/24-质量、版本、变更与协同治理.md) · [从试点走向生产](../05-工程化与治理/25-从试点走向生产.md)

### 第四次动手：原任务 ID 能证明什么

现在只看第 19 章独立的合成动作时间线。从仓库根目录运行 `python examples/04-applications/ch19-agent/simulate.py --check`，将重算的结果与保存报告对照。接着把下面这段程序保存为同一目录下的 `read_actions.py`，运行 `python read_actions.py`。每一行依次输出场景、处理结果、本次返回的任务标识，以及该场景结束后的任务总数。 [动作模拟](../../examples/04-applications/ch19-agent/README.md)

```python
import json
from pathlib import Path

source = Path('examples/04-applications/ch19-agent/results.json')
report = json.loads(source.read_text(encoding='utf-8'))
wanted = {
    'source_retracted_before_action', 'approved_action', 'retry_same_request',
    'retry_after_source_retraction', 'retry_changed_request',
}
for row in report['audit']:
    if row['scenario'] in wanted:
        print(row['scenario'], row['outcome'],
              row['task_id'], row['tasks_after'])
```

预期依次看到：执行前撤回为 `insufficient_evidence / None / 0`；成功创建为 `applied / TASK-REV-001 / 1`；原样重试与成功后撤回再重试都为 `idempotent_replay / TASK-REV-001 / 1`；同键改参数为 `idempotency_conflict / None / 1`。最后一行的 `None` 只表示**这次被拒的请求不返回任务 ID**，已有任务仍留在合成状态中。请解释：为什么撤回前已创建的任务可以在历史请求记录里被找到，却不能因此断言它在撤回后仍有继续处理的当前依据？

这里的 `task_id` 由本地报告从内存请求记录反查；执行函数只返回理由码。它不是外部工单服务的回执，脚本也没有读取任务的实时状态、暂停既有任务或实现持久化事务。第三次练习的 10:15／10:30 与此处出现相同钟点，只是两份隔离的反事实，不能合并为一次端到端撤回测试。[AWS 关于安全重试的原始说明](https://aws.amazon.com/builders-library/making-retries-safe-with-idempotent-APIs/)可帮助理解为何“不重复创建”还不足以说明重试者收到了什么；本书只观察到固定合成输入下的上述报告。

若还想检查**创建成功但回执丢失**，再运行 `python examples/04-applications/ch19-agent/check_unknown_outcome.py --check`。它是另一份独立内存实验：同一个 `no_response` 在提交前代表 0 张任务、在提交后代表 1 张；调用者看不到这项差别。请先预测盲重试和服务端按键去重各会留下几张，再对照[保存结果](../../examples/04-applications/ch19-agent/unknown-outcome-results.json)。这不改变上面十二种主动作场景，也不构成真实外部接口的幂等验收。

以后读任何一章，都可以对照四个问题：**本次问题是什么；输入是哪一版；运行了哪种机制；什么反例或缺失资料会推翻结论？** [设备检修实验](../../examples/shared/maintenance-review/设备检修实验复盘.md)把这四个问题沿来源、查询、检索和模拟动作走一遍。总入口检查通过说明固定教学样本与保存结果一致，不能替代对真实组织的资料、权限、审批或行动验收。
