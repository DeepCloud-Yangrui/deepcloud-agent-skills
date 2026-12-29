# DeepCloud-WeiJiLuPian
融合了oh-my-folkstoryphoto和POV-AI-Story的精华

个人化的角色所见竖屏视觉叙事 skill。它把事件种子拆成作者事实、可见证据和观众推断，以角色动机与因果链决定张数和结构，并按叙事小段审查生成结果。

默认配置：

- `character_pov`，即角色亲眼所见；只有故事明确存在设备时才用 `recorded_media`。
- 9:16 候选图，1080x1920 发布图。
- 通常每 3–5 张完成一次 narrative、continuity、visual 三维审查。
- 故事、分镜、参考图和试片逐级审批，审批内容以哈希锁定。
- 三类试片校准、一次集中返修授权、项目隔离的生成请求和恢复。
- 发布包校验逐图文案、可见验收标准和 AI/虚构声明。

## 安装

预演插件安装：

```powershell
python scripts/install_local.py --target C:/Users/NAME/.agents --mode plugin --dry-run
```

确认目标后去掉 `--dry-run`。只安装 skill 时使用 `--mode skill`。安装器使用独立的 `deepcloud-weijilupian` 目录，不覆盖 `oh-my-folkstoryphoto`。

## 测试

```powershell
python -m pytest tests -q
python -X utf8 C:/Users/NAME/.codex/skills/.system/skill-creator/scripts/quick_validate.py skills/deepcloud-weijilupian
```

本项目改编了 POV-AI-Storytelling 的叙事概念，许可与修改说明见 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)。
