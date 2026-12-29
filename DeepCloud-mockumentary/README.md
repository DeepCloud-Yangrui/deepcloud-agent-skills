# DeepCloud-mockumentary · 伪纪录片图文编排器

本版基于 AppApp777 的 xuanyituwen，参考《AI 伪纪录片制作流程》中的方法。公开仓库不附原 PDF，详见[方法来源与改写边界](references/provenance.md)。

**xuanyituwen 的方法论增强整合版。** 在原版「事件种子 → 三方向 → 故事控制稿 → 逐图卡与空间锚点 → 无字生图 → 归一化 → 验收」骨架上，整合《AI 伪纪录片制作流程》的方法，并额外提供 storyboard JSON 镜像。

> 图片交付保持**纯净无字**：9:16、final 1080×1920、RGB PNG。发布页配文、标题、话题由创作者自填（附可选模板）。

## 与原版 xuanyituwen 的关系

- **运行方式完全一致**：都是 Codex skill，都用内置 `image_gen` 一图一调用，无需 API key、不占本机 GPU；都保留三个确认点、故事控制稿、逐图卡、空间锚点、normalize、quality-gate。
- **本版新增（来自 PDF）**：
  - 阶段 0 选题五步/六项（可选）；
  - 阶段三逻辑检查十项；
  - 三种拍摄方式（第一视角/同伴代拍/隐形机位）与机位真实可达；
  - 清楚/不清楚（clarity）；
  - 电子屏幕规范（无字但规范设备本体/反光/噪点）；
  - 可选发布素材模板（不入图、不强制、不泄底）；
  - storyboard JSON Schema 与示例。

## 安装

```powershell
Copy-Item -Recurse -Force . "$env:USERPROFILE\.codex\skills\mockumentary"
```

或放进项目 `.agents/skills/` 目录，仅对该项目生效。依赖 Python + Pillow 用于归一化。

## 调用

```text
使用 $mockumentary 做一套伪记录悬疑图文。
事件种子：雪夜替姑父看供销社，后屋的灯关了又自己亮。
先给我三个故事方向，不要生图。
```

skill 在三个节点停下等确认：三方向后、故事控制稿（含逻辑检查）后、逐图卡与空间锚点后。确认后逐张调用 `image_gen`，底图存入 `base/`，经 `normalize_raster.py` 输出 `final/`（1080×1920）。

## 输出结构

```text
lines/ai-build/assets/pseudo-record/<slug>/
├── story-control.md
├── frame-plan.md
├── continuity-ledger.md
├── spatial-anchor-ledger.md
├── storyboard.json
├── prompts/
├── base/
├── final/
└── README.md
```

## 目录说明

| 路径 | 用途 |
| --- | --- |
| `SKILL.md` | 主流程与硬规则 |
| `references/01-topic-selection.md` | 选题五步/六项 |
| `references/logic-check.md` | 逻辑检查十项 |
| `references/story-control-sheet.md` | 作者控制稿 |
| `references/frame-card.md` | 逐图卡（含拍摄方式/clarity） |
| `references/spatial-anchor-ledger.md` | 场景母版与空间锚点 |
| `references/image-prompt-presets.md` | prompt 模块化组装 |
| `references/screen-and-devices.md` | 电子屏幕规范 |
| `references/publishing-kit.md` | 可选发布素材模板 |
| `references/quality-gate.md` | 验收门 |
| `schemas/` | storyboard JSON Schema 与完整示例 |
| `checklists/` | 逻辑检查/生图前/最终验收清单 |
| `scripts/normalize_raster.py` | 底图归一化到 1080×1920 |

## 许可证

MIT。
