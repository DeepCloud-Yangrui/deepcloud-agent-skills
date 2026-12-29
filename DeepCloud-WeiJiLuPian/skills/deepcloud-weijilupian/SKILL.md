---
name: deepcloud-weijilupian
description: Use when creating Chinese vertical continuous-image stories, character-POV visual narratives, suspense or folk-story photo sequences, or when a user asks for 角色所见、连续图像、分段审查、伪记录感、悬疑图文、9:16 故事图片。
---

# DeepCloud-WeiJiLuPian

把故事变成角色亲历的视觉证据链。默认让画面呈现角色在当下能看见的东西；故事需要真实设备时，才切换为 `recorded_media`。

## 默认契约

- `mode: character_pov`。不虚构手机、DV、监控或摄影者，也不强制做媒介真实性审批。
- `aspect_ratio: 9:16`，发布尺寸 `1080x1920`。
- 张数和结构由因果链决定，不套固定八段式或固定张数。
- 每张只有一个主阅读任务；任务可以是线索、动作、判断、停顿、关系变化或情绪压力，不要求每张新增线索。
- 先区分 `author_facts`、`visible_evidence`、`audience_inference`，再写分镜。
- 通常每 `3–5` 张组成一个叙事小段，完成一段就审查故事、连续性和画面技术质量。
- 未通过审查的图不能成为后续身份、空间、物件或光线锚点。

## 工作流

1. 把事件种子写成因果链，确认角色欲望、阻力、选择和代价。
2. 提交并批准故事稿；批准后若文件改变，后续生成和发布会被阻止。
3. 建立角色与关键物的可见特征表，编写 v7 分镜，并单独提交、批准分镜稿。只用画面可验证的特征做识别依据。
4. 提交并批准参考图方案，再选择普通代表镜头、连续性难点和关键叙事表达三类试片；短项目允许同一镜头兼任。
5. 生成试片并提交联系表，得到明确批准后，才按依赖顺序生成正片。
6. 完成一个小段后立即审查；独立小段可以继续，依赖失败锚点的镜头必须等待。
7. 汇总需修镜头，只请求一次返修授权。全部小段关闭后，检查逐图文案、可见验收标准和 AI/虚构声明，输出按故事顺序排列的 1080x1920 成片。

详细字段与判断见 [story-model.md](references/story-model.md)，执行阶段见 [workflow.md](references/workflow.md)，分段判定见 [review.md](references/review.md)，生成恢复见 [generation.md](references/generation.md)，发布规范见 [output-spec.md](references/output-spec.md)。

运行时从 `scripts/review_state.py create` 建项，依次通过 `submit-artifact` / `approve-artifact` 完成故事、分镜、参考图审批；未通过时用 `request-artifact-revision` 退回。试片候选齐备后使用 `submit-trial-review` 提交联系表，再执行 `approve-trials`；试片可用 `request-trial-rerun` 整体重跑一次。用 `transport_guard.py` 为单图建立项目级请求，候选回收后执行技术检查和 `record-candidate`。不要直接编辑状态文件；所有状态变更都通过脚本完成。

已批准内容需要改动时，使用 `reopen-design` 显式作废相应层级及全部下游生产状态；分镜结构在 `storyboard_design` 阶段通过 `replace-spec` 更新。状态机会在试片审批、段审和发布时重新验证候选文件哈希，防止同路径文件被替换。

## 常见偏差

| 偏差 | 修正 |
|---|---|
| “第一人称”自动写成手机镜头 | 角色所见不等于设备拍摄；没有设备事实就保持 `character_pov` |
| 先决定 7、9 或 18 张 | 先完成因果链，再按不可合并的阅读任务定张数 |
| 每张都塞新线索 | 为每张指定一个主阅读任务，允许停顿和确认 |
| 全部生成后再看 | 每个叙事小段完成即审查 |
| 用作者设定证明人物身份 | 把身份改写成发型、衣物、伤痕、动作习惯等可见证据 |

活动项目指针固定为 `.deepcloud-weijilupian-review.json`。
