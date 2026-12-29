# 轻量生产

需要Python 3.10+与Pillow。`project.py`不调用生图服务，不检测故事理解或文字内容。脚本路径相对于本skill；实际执行用绝对路径，项目位置由当前工作区和用户要求确定。

## 初始化与恢复

```powershell
python <skill>/scripts/project.py init <project> "作品标题"
python <skill>/scripts/project.py status <project>
```

只有要制作项目时初始化；仅聊天讨论不建目录。已有项目直接读取 `story.md`、`project.json` 和提示词，确认文件仍在。`next_action`说明继续点；失败和等待原因写到对应 `issues`，不靠记忆猜阶段。

分镜确定后把全部计划图号按展示顺序写入 `project.json` 的 `order`，包括尚未生成的图号；交付检查因此能发现漏图。使用简单图号如S01，插镜可用S01b，顺序由order决定。

`decisions`简记用户已确认的故事和视觉方向，避免重复追问。不用哈希锁住所有文字文档。账本由执行者正常编辑；每次编辑保证JSON可读。

## 回收与采用

生成前保存实际prompt到 `prompts/S01-v1.txt`，并记录引用的参考图路径。先找真实工具输出，确认文件可读，再复制入项目：

```powershell
python <skill>/scripts/project.py register <project> S01 A <generated-file>
python <skill>/scripts/project.py register <project> S02 A <generated-file> --depends-on S01
```

register只添加唯一候选，保存原始字节、实际尺寸及SHA-256；不会自动采用，也不会覆盖旧图。生成调用串行。同一项目记录一次只由一个执行者写入，不承诺多人并发。

连看小段后，在每个shot填：

```json
{
  "selected": "base/S01-真实候选文件名.png",
  "needs_review": false,
  "issues": [],
  "review": {
    "file": "base/S01-真实候选文件名.png",
    "sha256": "从已核对候选复制的真实SHA256",
    "crop_box": null,
    "story": true,
    "continuity": true,
    "visual": true,
    "note": "写实际看图证据，例如门牌203与缺角可辨，接S01方向合理"
  }
}
```

`selected`只能指向该镜已登记的候选。故事、连续性、视觉三项结论必须来自实际图像检查；不能把程序解码成功写成视觉通过。审查需要绑定具体候选与哈希。失败保留问题，不伪造通过；若接受非关键差异，把理由写在note，再移除已处理issues。

## 修改与复查

```powershell
python <skill>/scripts/project.py impact <project> S02 --reason "门牌文字变更"
```

自动标记S02及依赖它的镜头；所有候选和采用路径保留。执行者检查同场景但漏登记依赖的镜头，必要时补入。受影响不等于必须重生：若现有图仍正确，复查说明理由后清除标记即可。若改用新图，更新selected和绑定的review；旧图继续保留。

共用人物或道具改动时先从分镜找直接使用者，再执行impact。仅改发布配文不必作废图片；但改动创造了新事实时要回看相关段落。

## 裁切与交付

9:16直接等比缩放。其他竖图先预览裁切，看过并确认关键证据及空间关系完整后，在对应候选填：

```json
{"crop":{"box":[50,0,950,1600],"source_sha256":"该候选的真实SHA256","reviewed":true}}
```

坐标针对EXIF旋转后的图，示例适用于1000×1600源图；不要照抄。横图拒绝转交付，不能安全裁切时扩图或重生并登记新候选。裁切后也要在实际观看大小复查，并把该框复制到该镜的review.crop_box；不裁切则为null。改变裁切框必须重新复查并更新绑定，不能沿用旧裁切的通过结论。

```powershell
python <skill>/scripts/project.py check <project>
python <skill>/scripts/project.py release <project>
```

check报告未采用、未审、受影响、文件变更、尺寸和漏图问题；release先检查再输出版本化 `final-时间-标识/`，包含1080×1920 RGB PNG及manifest，不覆盖旧发布包。生成过程中异常留下release-pending目录供诊断，不把它当成品。

`publication.notice`保留AI/虚构说明；description可空。逐图可选短句存story.md，交付需要时整理caption文本，不强制每张48字或不能为空。发布前由执行者再次核对成片顺序、可读性及可选短句；脚本不能证明观众理解或图片没有乱码。

交付报告只说采用图数、成片目录、仍需取舍的问题和说明；不把内部JSON、哈希和命令转嫁给创作者填写。
