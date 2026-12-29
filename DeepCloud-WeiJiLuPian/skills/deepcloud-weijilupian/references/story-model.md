# Story model

## Three truth layers

- `author_facts`: 作者知道但画面未必证明的事实。
- `visible_evidence`: 当前图中能被指出位置和形态的证据。
- `audience_inference`: 观众根据已见证据可能形成的判断，可真可假。

不得把 `author_facts` 直接写成观众已经知道的结论。身份、关系和异常应通过多张图里稳定、具体、可见的特征逐步成立。

## Project fields

项目使用 `schema_version: 7`，至少包含：`title`、`mode`、`aspect_ratio`、`author_facts`、`audience_inference`、`characters`、`identity_evidence`、`segments`、`shots`。

`mode` 默认 `character_pov`，可显式改为 `recorded_media`。`aspect_ratio` 固定为 `9:16`。

## Shot fields

每个 shot 填写：

| Field | Meaning |
|---|---|
| `id`, `segment_id` | 唯一镜头和所属叙事小段 |
| `narrative_role` | 这一张在因果链中的作用 |
| `time_place` | 此刻时间与可见空间 |
| `pov_owner` | 谁在看 |
| `carrier` | `eyes`，或有故事依据的具体设备 |
| `observation` | 角色此刻直接看见什么 |
| `chosen_moment` | 动作过程中被截取的瞬间 |
| `body_visibility` | 姿态上合理可见的身体部分 |
| `must_see` | 完成主阅读任务必须看见的内容 |
| `withheld` | 此刻必须保留的信息 |
| `continuity` | 依赖的镜头、人物、物件、空间或光线锚点 |
| `state_changes` | 相对上一状态发生的变化 |
| `scene_native_text` | 场景真实存在的文字；没有则为空 |
| `caption` | 发布层文案，不进入底图 |
| `trial_role` | `ordinary`、`continuity`、`key_expression` 或空 |
| `visible_acceptance` | 可在图像上逐项判断的通过条件 |

`character_pov` 的 `carrier` 必须是 `eyes`。`recorded_media` 必须说明具体设备和持有者。一个 shot 只设一个主阅读任务，写在 `narrative_role`，其他字段服务于它。

## Segment fields

每段包含 `id`、`title`、`shot_ids`、`depends_on_segments`。通常 `3–5` 张；开场、尾声或极短故事可以更少，密集动作段可以更多，但要有叙事理由。
