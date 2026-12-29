# Segment review

## Three decisions per image

- `narrative`: 主阅读任务是否一眼成立，因果是否承接。
- `continuity`: 人物特征、物件状态、空间方位、时间与光线是否连续。
- `visual`: 9:16 构图、肢体、遮挡、意外文字和主体可读性是否合格。

三个维度均通过才可 `accept`。任何一项失败都应 `revise`，失败候选不得成为后续锚点。

## Runtime commands

```powershell
python scripts/review_state.py create PROJECT_DIR storyboard.json
python scripts/review_state.py submit-artifact PROJECT_DIR story story.md
python scripts/review_state.py approve-artifact PROJECT_DIR story
# 若不批准：python scripts/review_state.py request-artifact-revision PROJECT_DIR story
python scripts/review_state.py submit-artifact PROJECT_DIR storyboard storyboard.md
python scripts/review_state.py approve-artifact PROJECT_DIR storyboard
python scripts/review_state.py submit-artifact PROJECT_DIR reference reference.md
python scripts/review_state.py approve-artifact PROJECT_DIR reference
python scripts/review_state.py record-candidate PROJECT_DIR S01 output/S01.png checks.json
python scripts/review_state.py submit-trial-review PROJECT_DIR trial-contact-sheet.png
python scripts/review_state.py approve-trials PROJECT_DIR S01 S07 S12
# 若试片不批准：python scripts/review_state.py request-trial-rerun PROJECT_DIR
python scripts/review_state.py open-review PROJECT_DIR SEG01
python scripts/review_state.py close-review PROJECT_DIR SEG01 decisions.json
python scripts/review_state.py authorize-repairs PROJECT_DIR S04 S09
python scripts/review_state.py status PROJECT_DIR
```

三个设计工件和试片联系表均以 SHA-256 绑定审批内容；审批后修改文件或已批准的分镜数据会阻止生成与发布。设计工件可退回修改；试片可整体重跑一次，且每张必须提交不同的新候选。通常一段为 3–5 张，但状态机不把数量写死。段落依赖必须全部通过；没有依赖的段可以继续。首轮审查结束后，把全部 `revise` 镜头一次性提交 `authorize-repairs`。每个获准镜头只有一次返修候选机会。

已批准的设计需要改变时，用 `reopen-design PROJECT_DIR story|storyboard|reference` 回到对应阶段。该操作清除所选层级及其下游审批、试片、候选、段审和发布状态。修改结构化分镜时，在 `storyboard_design` 阶段执行 `replace-spec PROJECT_DIR storyboard.json`，再重新提交分镜工件。标题、模式、作者事实、可见证据、观众推断、人物和身份依据属于故事审批；这些字段有变化时必须先重开故事，只重开分镜不能绕过故事批准。不要直接编辑状态文件。
