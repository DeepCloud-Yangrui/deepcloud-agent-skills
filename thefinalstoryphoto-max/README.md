# theFinalStoryphoto-Max

基于个人 Pro 的独立升级版：先把构想写成值得观看、能够画出来的故事，再展开分镜、匹配本篇质感、按小段制作。原 Pro 和原 final 可以继续分别使用。

在 Codex 中输入：

> 使用 $thefinalstoryphoto-max。我的构想是……先给我故事和分镜，暂时不生图。

也可直接使用显示名 `theFinalStoryphoto-Max`。目录和调用标识统一为 `thefinalstoryphoto-max`。

## 这次增加什么

- 八种可选故事方法：规则与证据、物件意义变化、空间关系交换、日常偏差重解、局部到整体、关系重估、情绪转向、同景变化。需要时使用，不要求每篇套公式。
- 六种可调整的视觉方案：当代生活、古代亲历、乡土民间、科考巨物、机构科幻、诗意温情。按时代环境、观看方式、成像氛围分别决定；历史不等于泛黄，恐怖不等于黑暗。
- 更明确的跨图关系、图文分工、连载承接与结束位置。发现篇在核心发现已经确认时结束；诗意、温情和日常不强制异常或反转。

沿用 9:16、最终 1080×1920、角色所见为主、可直接使用隐形客观机位、通常每段 3–5 张复查。保留候选版本、局部修改和实况服务器交接工具；不增加个人创作档案或多轮风格审批。

## 独立使用

把整个 `thefinalstoryphoto-max` 文件夹放入 Codex 的 skills 目录即可供技能发现使用，无需另外安装 Pro、POV、salt-story 或 script-master。如果当前会话尚未显示新技能，重新打开会话后调用。

故事与分镜可以直接使用。项目整理工具需要 Python 3.10+ 和 Pillow（见 requirements.txt）；实际生图需要宿主的 image_gen。服务器生成视频、人工审片、Live Photo 封装仍属于独立流程。Max 可以准备交接包，不自动连接服务器或添加设备水印。

创作入口见 [SKILL.md](SKILL.md)，方法见 [creative-methods.md](references/creative-methods.md)，质感见 [visual-profiles.md](references/visual-profiles.md)，来源见 [SOURCES.md](SOURCES.md)。按需读取，不必把整套研究资料塞进每次创作。

## 迁移与保留方案

配套的 `theFinalStoryphoto-Max-transfer-kit` 单独保存可迁移内容快照、oh-my 接入位置和冲突处理，以及“一个 skill，三种作者研究偏好模式”的后续设计。它不属于运行依赖；当前版本未启用三作者开关，也未修改 oh-my。作者研究转化为可解释的方法和质感，不承诺复现作者本人。

脚本测试：在本文件夹运行 `python -m unittest discover -s tests -v`。行为案例与验证范围见 [tests/evaluation.md](tests/evaluation.md)。文本场景和合成图片测试不能证明真实成片质量；本次升级未生成成套图片。
