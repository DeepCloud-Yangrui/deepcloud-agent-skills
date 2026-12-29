# the final folkstoryphoto pro

独立的故事与分镜增强版。原 `DeepCloud-the final folkstoryphoto` 保留，可分别调用。

在 Codex 中使用：

> 使用 $the-final-folkstoryphoto-pro。我的构想是……先给我可读的故事和分镜，暂时不生图。

也可指定“继续生成首段”或“这篇还要制作实况，同时准备服务器交接包”。默认9:16，角色所见为主，允许隐形客观机位，按小段审查。支持志怪、恐怖、诡异、悬疑与日常关系，不强制反转、惊吓、完整谜底或固定图数。

Pro 增加：核心构想打磨、人物选择与观看期待、关键场景展开、观众和角色的信息分配，以及静图/实况适配。原有候选版本、局部复查、1080×1920发布和服务器交接工具保留。

文件夹可独立复制到 Codex 的 skills 目录，保持目录名 `the-final-folkstoryphoto-pro`。无需安装 salt-story 或 script-master。Python工具需要Python 3.10+和Pillow；实际生图需要宿主的 image_gen。实况视频生成与手机导入仍由独立服务器流程承担。

脚本测试：`python -m unittest discover -s tests -v`（在本文件夹运行）。创作规则见 SKILL.md，来源和继承许可见 SOURCES.md；不要把结构测试通过理解为故事质量已获实作品验证。
