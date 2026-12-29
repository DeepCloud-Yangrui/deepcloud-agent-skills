# 图片到实况的手动交接

适用于已完成图片制作，希望手动上传文件夹给服务器 Claude Code 继续制作的用户。Pro 的故事、场景与分镜流程保持独立；只有用户请求实况时才启用此出口。

## 执行者准备

从 `project.py release` 生成的版本化发布目录读取已审图片及 manifest。先沿用分镜中已设计的微动作，缺少时再补；保持该镜已确定的角色所见或隐形客观机位、原阅读任务和小段节奏，不重新改写故事，不额外申请一次完整创作审批。动作有新剧情或会暴露后镜结果时先改到既有边界内；确需故事取舍再与用户对齐。

执行者写 `motion.json`，键与发布镜头 ID 完全一致：

```json
{
  "S01": {
    "motion": "视线保持门口，门把轻轻晃一下后停住",
    "keep": "门保持关闭；门牌203、手的数量与位置、走廊布局不变",
    "boundary": "不能开门，不能出现门后的人，不能提前展示下一镜线索",
    "audio": "轻微房间底噪，无人声无音乐；不自然则静音",
    "prompt": "Single continuous character POV shot. The door handle moves very slightly once and settles. The door stays closed. Preserve the exact door, room layout and the number 203 on the sign. No new people or objects. No cut, no zoom, no reveal. Quiet room tone only; no speech or music.",
    "duration": 5
  }
}
```

示例不代表所有镜头必须晃门把。人物镜头只选一个可控动作；纯环境可保持近乎静止。动作说明、锁定细节和边界必须来自本篇图组，不能复制通用动作到全部镜头。默认模型素材 4–5 秒，不强制首尾循环。`duration` 为生成素材秒数，不是最终实况长度。

```bash
python scripts/export_motion.py /已审发布目录 /motion.json /新的交接目录
```

脚本检查所有发布图哈希和镜头顺序，再导出 `images/`、`handoff.json`、`shots.md`。输入必须是 release 目录，不拿 base 中未采用候选冒充已审图。目标目录已存在会停止；创建新版本，不覆盖。

用户只需把交接目录完整上传到服务器，告诉 Claude Code 目录路径。`shots.md` 是可读说明，`handoff.json` 是机器入口，图片路径均相对包根目录。不得让用户手填 JSON。

交接到 `deepcloud-livephoto-server` 时，在 shots.md 和逐镜 prompt 明确本篇允许隐形客观机位；服务端默认角色所见不得覆盖逐镜既定机位。无需修改原服务器技能，仍使用 deepcloud-motion/1 接口。服务器接收后：先三镜试片 → 每 3–5 镜人工视频审查 → 通过版本选约 3 秒与封面帧 → 实况资源配对 → 首批验证 iPhone 相册与抖音。图片通过不等于视频通过。实况封面来自选定视频帧，原图作为视觉基准保留。
