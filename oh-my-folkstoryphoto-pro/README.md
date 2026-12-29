# oh-my-folkstoryphoto-Pro

独立的 oh-my 增强版。保留原有生产流程，在故事与分镜阶段接入八种可选创作方法、六套题材质感，以及信息分层、跨图关系、图文分工和连载承接。原版仍可单独使用；本文件夹不依赖本机的 Max 或原版目录。

显示名称：**oh-my-folkstoryphoto-Pro**。文件夹和调用名：`oh-my-folkstoryphoto-pro`。

```text
使用 $oh-my-folkstoryphoto-pro。我的构想是……
请先做真实性方案，把适合这个故事的质感一起说明，暂时不生图。
```

需要搬到另一台 Codex 设备时，复制整个 `oh-my-folkstoryphoto-pro` 文件夹到该设备的技能目录，保留 `scripts/`、`references/`、`assets/` 与许可文件。运行生产工具需要 Python 3.10+ 和 Pillow；可以使用 Codex Desktop 提供的捆绑 Python。实际生图仍需要可用的 `$imagegen` 技能及图片工具。文件夹本身不含模型，也不配置远程服务器。

## 本版如何增强

方法库帮助把灵感发展成能被看见的过程，可不用或只取适合本篇的条目。质感按时代环境、观看距离和成像成因决定，历史不固定泛黄、恐怖不固定昏暗。方法与质感写进已有故事、真实性方案和分镜，不增加审批文件。

生产仍是 schema v6、竖版4:5、1080×1350；默认30–39图，用户可指定其他图数。五个批准门槛、三张校准、全审/指定/跳过首审选择、一次内容返修以及原图保存均延续。字幕仍非空且每图不超过48个可见字符。

本版保留严格的拍摄来源，不默认允许隐形客观机位；保留末2–4图结果/余波与三处回扣，以及“首次重大异常”校准。因此单一末镜发现后立即断截、纯古代无来源摄影、纯停留或完全无异常的日常整篇，与本版仍有兼容边界。发现现场可以承载结果，但不能为了凑结构补返程；普通花开不能虚标重大异常。详见 [创作适配说明](references/pro-creative-adapter.md)。

三种作者模式不在本版启用；来源研究只帮助理解方法。实际入口为 [SKILL.md](SKILL.md)，来源与许可见 [SOURCES.md](SOURCES.md)。

## 本地检查

```text
python -m pip install -r requirements.txt
python -m unittest discover -s scripts -p "test_*.py" -v
```

Windows 下建议先启用 Python 的 UTF-8 模式，以保持测试及其子进程的中文输出编码一致。自动测试覆盖继承的生产脚本，不证明剧本质量或生成图片效果；本轮实际范围见 [VALIDATION.md](VALIDATION.md)，实际内容仍按当前项目的文档、校准和用户所选审查判断。
