# DeepCloud Agent Skills

用 Codex 写一个故事、检查一组分镜，或把一天的工作整理成日报。这里按任务收录我开发和改编的 Skill，也列出常用的第三方项目。

[快速开始](#快速开始) · [独立项目](#独立项目) · [图文与实况照片](#图文与实况照片) · [故事与分镜](#故事与分镜) · [图文工作流与改编版](#图文工作流与改编版) · [第三方参考](#第三方参考)

## 快速开始

**第一次用，建议先试一个纯文字任务。** 克隆仓库后，在仓库目录中打开 Codex，给它下面的请求。无需配置服务器或 Notion。

```sh
git clone https://github.com/DeepCloud-Yangrui/deepcloud-agent-skills.git
cd deepcloud-agent-skills
```

> 读取 first-person-ai-story/SKILL.md。我每天坐最后一班公交回家，今天司机却在终点站叫出了我小时候的小名。先给我三个可能的真相，每个真相配两条能被镜头拍到的线索。

选好方向后，可以把分镜表、视觉圣经和异常升级表交给 `$first-person-storyboard-review`，检查人物、道具和线索在前后镜头里是否一致。

想长期使用某一项时，把相应 Skill 的完整目录复制到个人技能库。保留其中的脚本、参考文档和许可文件。独立项目按各自 README 安装。涉及 Notion、音频处理、图像生成或服务器的功能需要相应的连接、依赖和素材权限。

<!-- catalog:start -->

**58 个技能条目** · 本仓库 17 个 · 其他项目 9 个 · 第三方参考 32 个

## 独立项目

| 技能 | 调用名 | 适合做什么 |
| --- | --- | --- |
| [任务错题本](https://github.com/DeepCloud-Yangrui/codex-agent-error-learning) | `error-learning` | 把任务错误脱敏后记入 Notion，复测和回归检查通过后，将解决办法写回对应的个人技能。 |
| [Notion 知识库管理](https://github.com/DeepCloud-Yangrui/codex-notion-manager) | `notion-knowledge-manager` | 分类收录笔记和视频总结，核对重复内容，维护个人知识库的导航与专题链接。 |
| [Codex 工作日报](https://github.com/DeepCloud-Yangrui/codex-daily-recap) | `daily-recap` | 将本机多个 Codex 会话合并成中文日报，支持预览和按日期归档。 |
| [项目会话进度汇总](https://github.com/DeepCloud-Yangrui/codex-project-session-monitor) | `project-session-monitor` | 汇总同一项目的 Codex 会话，生成要点树和关系图，识别重复工作、决策冲突与阻塞。 |
| [童年动画的直闪相册](https://github.com/DeepCloud-Yangrui/codex-flashback-photo-album) | `flashback-photo-album` | 每张直闪照都拍出代表人物和名场面，先送审 4–5 张，通过后完成全册 15–30 张。 |
| [MiniMax H3 视频工作流](https://github.com/DeepCloud-Yangrui/codex-minimaxh3-workflow) | `codex-minimaxh3` | 从关键帧、分镜预演到视频生成、审片与可编辑工程交付。 |

## 图文与实况照片

| 技能 | 调用名 | 适合做什么 |
| --- | --- | --- |
| [第一视角分镜导演](https://github.com/DeepCloud-Yangrui/deepcloud-story-to-livephoto/tree/main/first-person-adventure-director) | `first-person-adventure-director` | 把梗概或参考图拆成编号镜头和旁白，确认场景、人物与动作后再生成随拍图。 |
| [生活化图文叙事](https://github.com/DeepCloud-Yangrui/deepcloud-story-to-livephoto/tree/main/oh-my-shushu-storyphoto) | `oh-my-shushu-storyphoto` | 从人物的日常选择推进奇遇，安排画面揭示顺序与连载伏笔。 |
| [实况照片制作](https://github.com/DeepCloud-Yangrui/deepcloud-story-to-livephoto/tree/main/deepcloud-livephoto-server) | `deepcloud-livephoto-server` | 在配置好的 Linux 服务器上生成动态候选，复核后制作 iPhone 实况照片。 |

## 故事与分镜

| 技能 | 调用名 | 适合做什么 |
| --- | --- | --- |
| [第一人称故事](first-person-ai-story/) | `first-person-ai-story` | 从日常生活里一处反常的细节切入，把一句创意写成完整的第一人称故事。 |
| [分镜审查](first-person-storyboard-review/) | `first-person-storyboard-review` | 检查现有分镜的格式、可拍性和视觉连续性，列出具体镜号与修改建议。 |
| [民间探秘](adventure-story/) | `adventure-story` | 让普通人带着具体任务进村，从老人讲的禁忌追查到禁地背后的人为秘密。 |
| [恐怖故事续写](horror-story-continuation/) | `horror-story-continuation` | 沿用原文的口述或调查日志风格，每次续写 1000 至 2000 字，结尾留一个疑点。 |
| [失落文明考察](lost-civilization-expedition/) | `lost-civilization-expedition` | 用第一人称记录遗迹、测量与档案，在结尾保留一处无法解释的数据。 |
| [科幻灾变档案](sci-fi-apocalypse-documentary/) | `sci-fi-apocalypse-documentary` | 从未来某一天的事件出发，通过相互矛盾的文献和反复出现的数字揭开规律。 |
| [旅行奇遇日志](travel-vlog-misadventure/) | `travel-vlog-misadventure` | 从普通旅行视频的口吻开始，让路线、住宿和观众评论逐渐暴露异常。 |
| [案件档案叙事](true-crime-dossier/) | `true-crime-dossier` | 用两份材料之间的矛盾带出证据链，逐一解释前文埋下的线索。 |
| [都市怪谈续写](urban-legend-continuation/) | `urban-legend-continuation` | 从门禁、电梯和监控等城市设施中寻找异常，让人物逐步摸清背后的规则。 |

## 图文工作流与改编版

| 技能 | 调用名 | 适合做什么 |
| --- | --- | --- |
| [伪纪录镜头设计](DeepCloud-mockumentary/) | `mockumentary` | 明确拍摄者、机位和空间参照，检查镜头来源是否合理，可整理成 JSON 分镜。 |
| [竖屏伪纪录](DeepCloud-WeiJiLuPian/skills/deepcloud-weijilupian/) | `deepcloud-weijilupian` | 按主角实际所见设计 9:16 竖图，每三到五张分段检查，不强制画出拍摄设备。 |
| [角色视角竖图](DeepCloud-the-final-folkstoryphoto/) | `deepcloud-the-final-folkstoryphoto` | 以角色的实际视野组织 9:16 画面，按短段落生成和审查，逐段推进故事。 |
| [故事改编与镜头切换](the-final-folkstoryphoto-pro/) | `the-final-folkstoryphoto-pro` | 把已有故事扩写为具体场景，可在角色视角与不露出拍摄者的客观机位间切换。 |
| [跨题材图文](thefinalstoryphoto-max/) | `thefinalstoryphoto-max` | 适用于民俗、历史、恐怖和日常故事，按情节调整图片数量、画面质感与节奏。 |
| [三种叙事风格](3-style-storyphoto/) | `3-style-storyphoto` | 可选「鼠鼠脑洞批发」「王子白日梦」「查干湖」三种模式来安排故事和画面。 |
| [民俗长图集 Pro](oh-my-folkstoryphoto-pro/) | `oh-my-folkstoryphoto-pro` | 在长图集流程中加强故事铺垫，根据题材调整画面的材质、光线和氛围。 |

## 素材处理

| 技能 | 调用名 | 适合做什么 |
| --- | --- | --- |
| [配乐标签与本地音频](douyin-bgm/) | `douyin-bgm` | 查询公开配乐标签，从用户提供的本地授权视频中导出音轨或分离伴奏。 |

## 第三方参考

以下项目请从上游获取。即梦链接指向产品官网，具体组件以其安装包为准。

| 用途 | 来源 | 相关技能 |
| --- | --- | --- |
| 文档编写与交接 | [github](https://github.com/github/awesome-copilot/tree/main/skills/create-readme) | `create-readme` |
| 文档编写与交接 | [mattpocock](https://github.com/mattpocock/skills/tree/main/skills/productivity/handoff) | `handoff` |
| 项目复盘与求职 | [Hisn00w](https://github.com/Hisn00w/ASu-skills) | `evidence-recap`, `project-guide`, `contributor`, `great-resume`, `make-resume`, `job-match`, `job-apply`, `offer`, `interview` |
| 剧本与故事 | [yfge](https://github.com/yfge/salt-story) | `salt-story` |
| 剧本与故事 | 公开来源待核实 | `script-master` |
| 图文叙事 | [AppApp777](https://github.com/AppApp777/xuanyituwen) | `xuanyituwen` |
| 图文叙事 | [isLiuyx1](https://github.com/isLiuyx1/oh-my-folkstoryphoto) | `oh-my-folkstoryphoto` |
| H3 与分镜 | [seesee75-commits](https://github.com/seesee75-commits/ComfyUI-MiniMaxH3-Director) | `h3-director` |
| H3 与分镜 | 公开来源待核实 | `chizhuxia-h3-dialogue-director` |
| 即梦创作工具 | [即梦](https://jimeng.jianying.com/) | `dreamina-canvas-cli`, `jimeng-drama`, `jimeng-director-aesthetic`, `depth-motion-capture` |
| 剪辑与多轨 | [yolain](https://github.com/yolain/ComfyUI-Easy-Media) | `easy-media-multitrack-workflow` |
| HTML 视频制作 | [heygen-com](https://github.com/heygen-com/hyperframes) | `hyperframes`, `hyperframes-cli`, `hyperframes-registry`, `style-sampling`, `media-use`, `reverse-any-video` |
| 视频分析 | [JuneYaooo](https://github.com/JuneYaooo/rea-video) | `rea-video` |
| 视频分析 | [kunchenguid](https://github.com/kunchenguid/reav) | `reav` |
| 账号分析 | [JuneYaooo](https://github.com/JuneYaooo/social-account-doctor) | `social-account-doctor` |
| 浏览器视频工具 | [liulixiang1988](https://github.com/liulixiang1988/douyin-video-extension) | `douyin-download` |

<!-- catalog:end -->

## 署名与使用范围

- 各子目录的 `LICENSE`、`SOURCES.md` 和第三方声明分别适用。采用 [POV-AI-Storytelling](https://github.com/5263jh/POV-AI-Storytelling) 的改编文档保留 CC BY-NC 4.0 条件，请先阅读对应包的声明。
- 伪纪录与民俗系列保留 [xuanyituwen](https://github.com/AppApp777/xuanyituwen) 和 [oh-my-folkstoryphoto](https://github.com/isLiuyx1/oh-my-folkstoryphoto) 等上游项目的署名。图文工具依赖的六张校准图来自后者，使用方式见各包的素材清单。
- MiniMax H3 独立项目改编自 [JiaYang-BUAA 的视频技能](https://github.com/JiaYang-BUAA/codex-minimax-h3-video-skill)。Live Photo 工具的配对核心及修改记录见[来源说明](https://github.com/DeepCloud-Yangrui/deepcloud-story-to-livephoto/blob/main/deepcloud-livephoto-server/SOURCES.md)。
- 第三方参考仅为导航。未确认公开来源的条目只列名称。使用外部服务、模型或素材前，请核对相应的许可和使用条件。

## 维护目录

在 [catalog.json](catalog.json) 中维护公开条目。使用 Python 3.10+ 执行 `python tools/catalog.py` 更新目录，执行 `python tools/catalog.py --check` 检查名称、入口与 README 是否一致。工具只处理公开清单，不读取会话或发布文件。
