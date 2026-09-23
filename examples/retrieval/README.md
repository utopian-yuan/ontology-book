# 第 10 章：证据片段选择与引用指针检查

其中的检索对照只比较**检索阶段**，不用大模型、向量嵌入、外部服务或真实企业文档。九段文本在 [corpus.json](corpus.json) 中由作者为教学手工合成；五个问题和人工指定的“可直接支持答案的片段”在 [questions.json](questions.json) 中固定。图路径读取第 6 章的合成 RDF 实例图和五条预写 SPARQL 查询；并没有做自然语言到 SPARQL 的自动转换。

同目录另有[片段实体链接反事实](check_link_errors.py)、[两份预置可见范围及一次撤权假设](access-scenarios.json)与[检索权限反例](check_access_scope.py)、[审核撤回后的索引滞后反事实](check_index_freshness.py)，以及[六个原创声明—引用样例（含反例）](citation-cases.json)和[指针检查脚本](check_citations.py)。链接反事实只在内存副本改动两段文本的人工 `entity_ids`；权限反例只比较事先写好的片段列表、旧索引权限副本与图查询许可，**没有登录身份、来源 ACL 同步或真实权限隔离**；索引滞后反事实只在内存修改一条审核决定，语料保持原样，**没有运行索引器或缓存**；引用脚本只检查 ID、作者标记的当前状态与文本指纹，**不做声明语义支持、来源真实性或模型归因判断**。

从仓库根目录、已安装[固定依赖](../ontology/README.md)的环境运行：

```bash
.venv/bin/python examples/retrieval/evaluate.py --check
.venv/bin/python examples/retrieval/check_link_errors.py --check
.venv/bin/python examples/retrieval/check_access_scope.py --check
.venv/bin/python examples/retrieval/check_index_freshness.py --check
.venv/bin/python examples/retrieval/check_citations.py --check
```

`evaluate.py` 复算 [results.json](results.json) 并比对。固定设置是九段文本、五题、每题只取第一段；有明确答案的四题中，原始简易文本特征检索命中指定证据 3/4，先查图再按答案 ID 选片段的路径命中 4/4。作者**看过原始结果后**又作一项探索性敏感性对照：只把精确匹配且含数字的 ID／日期特征权重从 1 加到 2，文本路径在同一四题也得到 4/4。这是样本内调整，不能作为独立验证或普遍性能比较。第五题在当前样本中没有已记录的规程：两种文本排序仍返回 `K09`，结构化路径返回空集合。空集合的意思是“所查图中没有这条记录”，不是证明现实中没有规程，也不是对任何生成模型的拒答表现进行测量。

检索方法明示如下：

- **文本路径**：对问句和所有九段文本取英文/数字/ID 词及汉字、相邻特征，用片段频率加权的重叠得分排序。探索性变体只对精确匹配且含数字的单项特征加倍权重，不加业务状态过滤。两者都不是向量 RAG 或成熟 BM25 实现，也不读取片段的 `current` 状态。
- **结构化路径**：运行事先写好的 SPARQL；从答案 ID 找包含该 ID 的 `current=true` 片段，再用 ID 重合数和文本得分排序。答案为空时不选片段。片段的 `entity_ids` 是手工标注的教学元数据。
- **评价**：人工指定每道有答案问题的一个直接支持片段，计算 top-1 是否命中。没有答案的问题单独报告是否返回片段，不算进“4 题命中数”。

两条概念路径的工程投入**不对等**，语料极小且由作者设计；同一文本路径只改特征权重就消除了四题上的差距，更不能归因于“本体天然优于文本检索”。结构化路径假定图、查询和片段实体标注都正确；若图旧了、ID 连接错了，甚至可能遗漏正确文本。检索对照没有回答生成、引用真实性核验、时延/成本和隐私权限测试。要评价真实 RAG，应在独立题集、相同语料与可见权限、相同模型和提示词、预先固定的人工判据下分别测检索、答案与引用，并报告失败样本。

[保存的链接反事实](link-error-results.json)把后一种风险变成可复核结果：图答案固定为 `PROC-07@r2`，正常标注选 `K03`；只把 `K03` 错标为 `r3` 后，图路径没有候选；只把 `K09` 错标为 `r2` 后，图路径首位变成讨论草稿的 `K09`。两次都没有修改原文、原始图或保存的语料。这个实验只证明本书检索函数对人工链接错误敏感，不测自动实体链接，也不推出真实系统的错误率。

[保存的可见范围结果](access-scope-results.json)使用同一 CQ-02 和九段文本。初始时，读者 A 有权查看 `K03` 而无权查看词面排序第一的 `K09`：先取 top-1 再过滤得到空，先限定可见候选再排序得到 `K03`。读者 B 可见 `K09`，却无权得到当前规程图查询结果：只过滤片段仍可能把原始图答案 `r2` 泄出，教学程序因此不给 B 返回该图结果。独立撤权假设中，A 后来在来源端失去 `K03` 阅读权，但旧索引权限列表仍含 `K03`：按旧列表的结构化路径仍取它，按当前来源范围则为空。`current=true` 仅指片段当前标记，并非规程审批状态；B 的空授权答案也不证明图中或现实中没有 `r2`。这些读者、可见范围和旧索引副本均由作者写在 JSON 中，程序没有连接 ACL 引擎或实际同步索引权限。

[保存的索引滞后结果](index-freshness-results.json)把第 9 章 `CL-003` 的审核状态与第 10 章 `K03` 的检索片段放在同一时间线上：10:00 图答案是 `r2`；10:15 仅在内存撤回适用性声明；10:30 当前图答案变空，而未更新的文本路径仍返回 `K03`，其 `current=true` 未变。脚本用作者手写的 `K03` 所需四条审核声明映射发现 `CL-003` 已缺失，因此不让片段支持“现行适用”的断言。它没有真实索引重建、自动依赖追踪或缓存失效；空图答案也仅表示当前教学审核视图无法确认适用性。

引用检查的[保存结果](citation-results.json)有三条“仅指针有效”、一条 ID 不存在、一条指纹不符、一条片段被作者标记为非当前。即使 P4、P5 的指针检查通过，原文仍不能支持所附声明；这是读者需要逐字核对的教学判断，脚本没有自动给出。P3 的全零指纹是故意构造的不匹配，不表示我们真的观察到某个源文档改版。即使指纹相同，也只说明**片段文字相同**，不能证明来源、权限、业务时点或真实性。

## 可选：让同一个本地模型回答两条路径

[generation_trial.py](generation_trial.py)准备同一五题的十次模型输入：每题各用一次**原始词面**文本路径和结构化路径，交替安排先后顺序；事后 ID／日期加权变体不进入这些提示。两条路径使用同一个中文提示词、相同 JSON 结构和 `temperature=0`；差别只在提供的查询结果与首位片段。结构化路径已有预写 SPARQL、本体图和人工片段链接，不能把随后观察到的差别单独归因于 OWL 或图存储。

本书作者当前主机**没有安装或运行 Ollama，本仓库也没有保存模型答案**。以下命令供读者在自己愿意使用的本地模型上运行；先按 [Ollama 官方安装说明](https://docs.ollama.com/quickstart)准备服务和模型，再从[本地模型清单接口](https://docs.ollama.com/api/tags)取得完整名称与 digest。脚本只请求 `127.0.0.1:11434` 的[聊天接口](https://docs.ollama.com/api/chat)，不会自动安装模型，也不会向远程 API 上传资料。

```bash
.venv/bin/python examples/retrieval/generation_trial.py --check
.venv/bin/python examples/retrieval/generation_trial.py --prepare --output examples/retrieval/runs/plan.json
curl http://127.0.0.1:11434/api/tags
.venv/bin/python examples/retrieval/generation_trial.py --run --model '你实际安装的完整模型名' --output examples/retrieval/runs/trial.json
```

`runs/` 已被 Git 忽略，命令要求新文件名以免覆盖旧记录。准备阶段会核对当前检索结果并保存语料、问题、图数据和查询文件的 SHA-256；运行阶段用 Ollama 官方支持的 `stream=false`、JSON Schema `format` 和生成参数，记录模型 digest、返回正文、结束原因、耗时及可用的 token 数。输出中的 `checks` **只查结构和依据指针**，不自动判断回答正确、声明有无被原文支持或模型是否真的依赖引用；`Q` 只是该题在合成图上的查询结果标识。请用[人工复核表](generation-review.md)逐题核对后再讨论表现。`temperature=0` 也不保证不同机器或模型版本逐字一致。
