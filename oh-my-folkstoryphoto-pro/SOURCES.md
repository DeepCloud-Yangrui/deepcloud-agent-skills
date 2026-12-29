# 来源与改编说明

本包于2026-10-16从用户本地的 oh-my-folkstoryphoto 独立复制，显示名称为 `oh-my-folkstoryphoto-Pro`，调用名为 `oh-my-folkstoryphoto-pro`。原版保留，未迁移或覆盖既有项目。

## oh-my 基础

- 原生产脚本、测试、采集质感锚点及原参考文档来自本地 oh-my-folkstoryphoto，版权声明为 copyright 2026 isliuyx，原 MIT 许可保存在 [LICENSE](LICENSE)。本版未改 schema、设备枚举、固定表结构或审批语义；三个脚本另有下述 Windows 兼容修正。
- 原人话规则借鉴 Humanizer-zh，原项目的 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) 一并保留；其中上游路径对应原仓库，本独立包入口为 `references/human-writing.md`。
- 继承的质感锚点按 `assets/capture-style-anchors/manifest.json` 的 learn/ignore 用途使用，不代表新研究作者的原图。

## 本次创作增强

`creative-methods.md`、`visual-profiles.md`、`research-index.md` 移植自用户的 theFinalStoryphoto-Max 方法库，并按本宿主改写。保留 M1–M8、V1–V6 的含义；新增适配说明明确拍摄来源、结尾结果段、节拍、字幕与提示词预算的边界。信息分层、跨图关系、图文责任与连载规则为本次面向 oh-my 的文字改写，不复制 Max 的生产脚本、项目模板或审批流程。

Max 的方法研究涉及鼠鼠脑洞批发、王子白日梦、查干湖各15篇，共45篇图文，含连载与五处缺失/不清页位；见 [研究索引](references/research-index.md)。这些是有限样本的创作归纳，不是作者自述方法、授权合作、训练模型或效果保证。新包不含三位作者原图、全文脚本、字幕集或作者标识。

上游 Max 的历史来源还包括 [POV-AI-Storytelling](https://github.com/5263jh/POV-AI-Storytelling)、xuanyituwen、用户提供的流程 PDF 及两份剧本技能。它们不是本包运行依赖；本次没有打包它们的源项目、原稿或图片。为保存 Max 方法脉络中的既有署名，附 [LICENSE-POV.txt](LICENSE-POV.txt) 与 [LICENSE-XUANYITUWEN.txt](LICENSE-XUANYITUWEN.txt)。POV 的既有改编文档按其 CC BY-NC 4.0 说明处理，不因本包基础为 MIT 就重新许可为 MIT；对应作者为 5263jh，2026，许可链接见附文。xuanyituwen 原署名为 AppApp777，2026。

本版没有启用三种作者模式。新的故事应重新建立人物、行动、证据和因果，而非替原作改名。本说明不对第三方作品或随后生成内容的权利作额外授权。

## Windows 兼容修正

本版单独修改 `transport_guard.py`、`review_state.py` 和 `workspace_layout.py`：候选与报告路径使用 schema 所需的正斜杠；提示词读取保留原始 CRLF/LF，使重试保持字节一致；工作区整理识别 Windows 相对路径并正确更新活动项目指针。新增独立的工作区路径回归用例。原版脚本未改，这些修正不改变故事规则、审批门槛、审查选择或返修次数。
