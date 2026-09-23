# 中文开源版发布前核查记录

> 核查日期：2026-09-23。文件路径与历史扫描以本地提交 `073e18e` 为基线；站点与案例复核还包含本记录本身。下列数量和结论只对应这次本地检查，发布前须对拟发布的最终提交重新运行。当前尚无 GitHub 远端、公开仓库或在线阅读站点。

本书的目标是让读者在 GitHub 按章阅读、运行合成案例，并清楚知道哪些结果经过本地验证。**目前达到的是作者本地预发布检查，不是已经开源发布。**正文仍是初稿，尚无外部读者、领域专家或真实企业场景的验收。第一版可以诚实标注为“作者自测初稿”，不必把外部审校冒充为已完成。

## 本地已有证据

| 核查项 | 本次结果 | 不能据此推断 |
| --- | --- | --- |
| 正文与案例 | 十五章、前后记和四份附录已写成初稿；五题查询、推理、SHACL、来源审核、检索对照和模拟动作由总入口复核 | 内容已获领域专家认可，或案例可直接用于企业生产 |
| 跟踪文件路径 | `python scripts/check_publication_files.py` 通过：116 个跟踪文件中没有该脚本禁止的 Word、密钥、环境文件和生成目录路径 | 文件正文及历史完全没有敏感信息 |
| 本地提交历史 | 18 个提交；295 次历史文件路径记录中未发现上述私有文档、密钥或环境文件后缀 | 所有可能的个人、组织或商业信息已被穷尽识别 |
| 启发式正文扫描 | 历史中 295 个小于 2 MB 的文本 blob：未匹配邮箱或中国大陆手机号；两处“凭据赋值”匹配分别来自 `evaluate.py` 中的正则常量名 `TOKEN`，以及本记录对它的引述，没有输出或核验任何凭据值 | 扫描器能识别所有凭据、私人信息或版权问题 |
| 阅读网站 | 本地 Pandoc 站点构建出 59 个 HTML 页面，本地链接与标题锚点通过检查 | GitHub Pages 已实际部署或外部链接长期有效 |
| GitHub Actions | `.github/workflows/checks.yml` 和 `pages.yml` 已写好；Pages 方案与 GitHub 官方推荐的自定义构建流程相符 | 工作流已在 GitHub runner 上成功运行，或仓库已设置 Pages 来源 |

路径检查脚本只检查**当前被 Git 跟踪的文件名**；它明确不承担正文和 Git 历史扫描。启发式正文扫描也只是辅助，首次公开推送前应对最终提交与完整历史做人工复核，尤其核对案例文档、注释、引用材料和任何新加入的图片或数据。当前示例和文档为合成教学材料；第三方规范、论文、产品和中文实践文章以链接与独立归纳的方式引用，仍需在发布版本复核每一处引文、图表和代码的来源与许可。

## 许可和署名：发布前的明确决定

计划中建议正文采用 **CC BY-SA 4.0**、原创示例代码采用 **Apache-2.0**，但这只是建议，仓库目前没有 `LICENSE` 文件，也没有生效的许可声明。GitHub 官方说明指出：公开仓库若不选择许可，其他人虽然能在 GitHub 查看和 fork，但不能据此获得通常意义上的复制、修改和再分发授权。拟公开前，需要由有权决定的人确认以下边界，并写入清晰的许可文件与 README：

1. **署名与权利方**：公开展示的作者名、版权归属，以及是否存在雇主、合作者或其他人对书稿、案例和代码的权利。
2. **文字与图示**：`book/`、说明性 Markdown、未来原创配图是否采用 CC BY-SA 4.0；如纳入第三方素材，逐项注明其原有许可和署名，不能简单套用本书许可。
3. **代码与机器可读样例**：`scripts/`、`.github/workflows/`、`examples/` 下的 Python、SPARQL、Turtle、JSON、CSV、TXT 等文件如何划界。混合目录中的说明文字和可执行文件不能仅凭目录名默认同一许可；合成数据也需明确适用许可。
4. **最终呈现**：选择后放置对应许可全文及范围说明，在仓库首页、阅读站点和发布包中让读者能找到；对未获授权的素材先删除或替换。

这个建议保留两种授权的不同目的：CC BY-SA 4.0 允许在满足署名与相同方式共享等条件下改编文字；Apache-2.0 是软件许可，规定代码再分发等条件。具体权利范围以各自的[正式许可文本](https://creativecommons.org/licenses/by-sa/4.0/legalcode)和[Apache 官方文本](https://www.apache.org/licenses/LICENSE-2.0)为准。选择许可应由权利方决定，本记录不代替法律审查。

## 首次公开发布的顺序

1. 冻结拟公开提交，复核正文、案例、外部引用、附件和完整 Git 历史；确认作者、权利方、许可范围，并补齐许可文件及 README 声明。
2. 对该提交重新运行 `python scripts/check_publication_files.py`、`python examples/full_case/verify_end_to_end.py --check` 和 `python scripts/build_site.py`，查看构建产物及首页、目录、章节和实验入口。网站构建通过只证明展示与本地链接，不证明所有技术断言或真实环境行为。
3. 确定 GitHub 账号或组织、仓库名和公开范围，建立远端并首次推送。公开仓库中的源码在推送时即对外可见；即使仓库设为私有，GitHub 官方也提示 Pages 站点可能公开，因此在 Pages 上线前须独立检查站点产物。
4. 在仓库设置中把 Pages 发布来源选为 **GitHub Actions**，允许 `pages.yml` 上传并部署本地构建的静态站点；按 GitHub 建议将 `github-pages` 环境限制为默认分支部署。查看 Actions 的实际运行记录、部署网址以及线上章节与下载文件。
5. 首版标签、README 与站点醒目标记“中文作者自测初稿”，列出已验证实验与未验证范围。后续外部审校、勘误和新资料复核应作为可追踪的修订，不把一次站点部署当作内容完稿。

目前第 1 步中的**署名、权利和许可决定**尚未完成；本机 `gh auth status` 显示未登录任何 GitHub 主机，本仓库也没有配置远端，第 3—4 步没有实际部署证据，因此尚不能称为“已在 GitHub 开源”。`pages.yml` 在推送到 `main` 后会自动执行；首次推送前应先完成上述材料核查。

## 本记录依据

- [GitHub：为仓库选择许可](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/licensing-a-repository)
- [GitHub：配置 Pages 发布来源](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site)
- [Creative Commons：CC BY-SA 4.0 摘要与正式文本入口](https://creativecommons.org/licenses/by-sa/4.0/)
- [Apache Software Foundation：Apache License 2.0](https://www.apache.org/licenses/LICENSE-2.0)
