# 感谢你的贡献

感谢你愿意为本项目作出贡献！

我们相信开放协作的力量，也希望这本书、其中的实验和围绕它生长的工具，能够帮助更多人理解本体工程。项目仍处于早期阶段，你的阅读、反馈和分享都很珍贵。

你可以按自己的方式参与：试读、提出疑问、记录勘误、补充反例、改进实验、撰写文章、制作工具，或通过 Pull Request 分享你的修改。我们欢迎不同的思路，不要求遵循固定模板或既定路线；这份仓库也可以成为你的灵感与起点，而不是必须遵守的方向。

分享材料时，请确保自己有权发布，并避免包含真实客户资料、凭据、个人联系方式或未经许可的第三方内容。

再次感谢你让这个项目变得更好。探索未至之境。

## 提交案例与勘误

请写明主书资料号或实践篇底稿版本、章节和原句。改动判断规则时，附一条能让新旧规则给出不同结果的合成记录，并说明预期差异。涉及插图和摘录时，请写清出处和许可范围，见 [NOTICE](NOTICE) 与[实践篇使用说明](book/practice/LICENSE.md)。

## 本地复核

使用 Python 3.12、Pandoc 和 Poppler。在独立环境中安装依赖，新增的站点文件须先加入 Git 索引，构建程序只读取受版本管理的文件。

```sh
python -m pip install -r requirements.txt
python scripts/check_book_structure.py
python scripts/check_practice.py
python scripts/test_book_structure.py
python scripts/test_lab.py
python examples/verify_all.py --check
python scripts/build_site.py
python scripts/check_reader_edition.py
python scripts/check_publication_files.py
```

生成的阅读站入口为 `site/index.html`。进阶读本保留独立署名和许可。网页构建会生成与纸书分开的实验包，交付检查会逐一核对两种资料。旧版整书和内嵌资料按同一资料号保存，新修订以 Markdown 为准。
