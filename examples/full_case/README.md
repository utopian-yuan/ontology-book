# 第 14 章：从一个入口复核贯穿案例

本目录把前面章节的固定合成实验串为一个总入口。它检查 15 章文件、目录与 180 个正文标题的一致性及本地 Markdown 链接，运行 JSON/RDF/SPARQL、OWL-RL、SHACL、模块等价、原创本体的离线导入闭包、合成来源审核、临时 SQLite 快照映射、检索阶段对照、引用指针检查、动作模拟和术语/变更影响实验，然后与 [results.json](results.json) 比对。各实验仍有自己的输入、预期与限制；总入口不会把局部结果合并成真实企业验收。

在 Python 3.12 环境从仓库根目录执行：

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements-ontology.txt
.venv/bin/python examples/full_case/verify_end_to_end.py --check
```

若已经按第 6 章安装过虚拟环境，直接执行第三条即可。`--check` 只读输入并对比已保存的结果，不改写源文件。要查看完整报告，可省略 `--check`；在审查输入、预期和变化理由后，使用 `--write` 原子更新保存的 `results.json`，随后再跑 `--check`。

实验数据全部是虚构教学资料。当前可以复现的只是：五个固定能力问题、主案例两条指定蕴含、导入小例的一条指定蕴含及缺依赖负例、四种 SHACL 输入、两条当前批准的来源事实、两行临时 SQLite 映射、九段文本上的证据选择、六个引用指针样例、九种纯本地动作情形和 26 条机器可读中文术语定义。没有外部数据库同步、真实文档解析、真实大模型问答、引用语义支持的自动判断、第三方本体导入、登录权限或生产业务动作。详细输入与负例请分别看 [本体实验](../ontology/README.md)、[来源审核](../ingest/README.md)、[检索与引用实验](../retrieval/README.md)、[动作模拟](../actions/README.md)和[质量检查](../governance/README.md)。
