# 3-style-storyphoto

基于 Max 的独立三作者模式版本：先把构想写成值得观看、能够画出来的故事，再展开分镜、匹配本篇质感、按小段制作。更新前的 Max 保留原名和原内容，个人 Pro 和原 final 也可以继续分别使用。

在 Codex 中输入：

> 使用 $3-style-storyphoto。我的构想是……先给我故事和分镜，暂时不生图。

显示名、目录和调用标识统一为 `3-style-storyphoto`。使用 `$thefinalstoryphoto-max` 则调用保留的更新前 Max。

## 继承 Max 的创作能力

- 八种可选故事方法：规则与证据、物件意义变化、空间关系交换、日常偏差重解、局部到整体、关系重估、情绪转向、同景变化。需要时使用，不要求每篇套公式。
- 六种可调整的视觉方案：当代生活、古代亲历、乡土民间、科考巨物、机构科幻、诗意温情。按时代环境、观看方式、成像氛围分别决定；历史不等于泛黄，恐怖不等于黑暗。
- 更明确的跨图关系、图文分工、连载承接与结束位置。发现篇在核心发现已经确认时结束；诗意、温情和日常不强制异常或反转。

沿用 9:16、最终 1080×1920、角色所见为主、可直接使用隐形客观机位、通常每段 3–5 张复查。保留候选版本、局部修改和实况服务器交接工具；不增加个人创作档案或多轮风格审批。

## 独立使用

把整个 `3-style-storyphoto` 文件夹放入 Codex 的 skills 目录即可供技能发现使用，无需另外安装 Max、Pro、POV、salt-story 或 script-master。如果当前会话尚未显示新技能，重新打开会话后调用。

故事与分镜可以直接使用。项目整理工具需要 Python 3.10+ 和 Pillow（见 requirements.txt）；实际生图需要宿主的 image_gen。服务器生成视频、人工审片、Live Photo 封装仍属于独立流程。本技能可以准备交接包，不自动连接服务器或添加设备水印。

创作入口见 [SKILL.md](SKILL.md)，方法见 [creative-methods.md](references/creative-methods.md)，质感见 [visual-profiles.md](references/visual-profiles.md)，来源见 [SOURCES.md](SOURCES.md)。按需读取，不必把整套研究资料塞进每次创作。

## 迁移与保留方案

配套的 `theFinalStoryphoto-Max-transfer-kit` 保存首版内容快照与设计，不属于运行依赖。后续已据此创建独立的 oh-my-folkstoryphoto-Pro，原版 oh-my 保留。

“一个 skill，三种作者模式”由本技能承载，共用同一故事、分镜与生产流程，无需安装三个技能：

| 模式 | 主要侧重 | 示例 |
|---|---|---|
| 鼠鼠脑洞批发 | 生活偏差的关联、世界与关系重估 | 使用 $3-style-storyphoto，启用鼠鼠脑洞批发模式。我的构想是…… |
| 王子白日梦 | 角色体验、近距离行动、可辨物证 | 使用 $3-style-storyphoto，启用王子白日梦模式，写当代故事…… |
| 查干湖 | 连续行动、空间前后对照、物件与状态变化 | 使用 $3-style-storyphoto，启用查干湖模式，写雨后赏花，无反转…… |

不选时默认关闭；可以说“关闭作者模式”。讨论作者不会自动开启模式，具体题材、结尾与禁区始终按你的要求。模式规则见 [author-modes.md](references/author-modes.md)，它们是本项目的研究归纳，不承诺复现作者本人。

脚本测试：在本文件夹运行 `python -m unittest discover -s tests -v`。行为案例与验证范围见 [tests/evaluation.md](tests/evaluation.md)。文本场景和合成图片测试不能证明真实成片质量；本次升级未生成成套图片。
