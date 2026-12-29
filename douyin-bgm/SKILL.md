---
name: douyin-bgm
description: 从抖音分享链接或整段分享文案查配乐标签、曲名和音乐页，匹配本地素材提取 BGM、去人声或导出完整音轨。适用于抖音找歌、原声查询、提取背景音乐和本地音视频分离伴奏。
---

# 抖音 BGM 提取

在技能目录用 PowerShell 调用脚本，读取返回的 JSON。分享文案当作数据处理，从中取出单条 URL 作为参数，保留短链大小写。一次有多条时分别处理。外链仅用于查询公开配乐标签。音频处理只使用用户提供或明确授权使用的本地素材，可以离线运行。

~~~powershell
$script = (Resolve-Path -LiteralPath './scripts/bgm.py').Path
python -B -X utf8 $script --share $url --mode info
python -B -X utf8 $script --file $video --format wav
~~~

数据目录默认是技能库旁的 `抖音BGM` 文件夹。脚本从自身真实路径定位技能库，目录联接不会改变默认位置。可设置环境变量 `DOUYIN_BGM_HOME` 自选数据目录。命令行参数 `--library`、`--out` 和 `--model` 分别优先于目录默认值。

- 只问歌名、谁唱的或音乐页时，用 `--share` 加 `--mode info`。查询只读公开网页。链接打不开可用作品长链接，页面无标注可看用户提供的音乐页截图。不要下载外链音视频。
- 要提取 BGM 时默认分离伴奏，输出 MP3。若视频已上传或用户指定了本地文件，传 `--file`，可同时传 `--share`。单独给链接且已授权使用本地素材时，在数据目录的 `素材` 子目录第一层按完整作品编号匹配唯一文件，如 `1234567890123456789.mp4`。用户指定了素材目录就传 `--library`。不要按标题或相似文件名猜测。
- 只要完整音轨、保留说话声或歌声时加 `--mode mix`。要无损格式或剪辑素材时加 `--format wav`。需要两种版本就分别运行。`--out` 指定输出目录，默认放在数据目录的 `导出` 子目录。优先沿用用户的项目目录。

## 结果判断

- `song_in_label` 使用 `song_credit` 中的整段歌曲署名。`platform_label` 给出平台标签和署名。`original_sound` 只代表创作者原声，`sound_author` 不一定是歌手。`unavailable` 表示未查到标签。有 `music_page` 就附上音乐页。不要把标注称为听歌识别结果。
- `audio` 为 `need_local_file` 时，先给已查到的信息。如需音频，请用户上传视频、提供本地路径或把视频按返回的 `post_id` 命名放入素材目录。已有明确对应的文件直接处理。
- 有 `file` 才交付音频，附路径、时长和类型。分离伴奏可能同时削弱歌声，也可能保留音效。要去口播又保留歌声时先说明局限。若失败，保留成功的查询信息，如实说明原因，不能将完整音轨当成伴奏。

## 环境

查询只需 Python 3.11+ 标准库。音轨导出需 FFmpeg 和 ffprobe。分离另用 NumPy、SciPy、ONNX Runtime CPU 和 [Ultimate Vocal Remover](https://github.com/Anjok07/ultimatevocalremovergui) 的 Anjok07、aufr33 团队训练的 [Inst HQ 4 模型](https://github.com/TRvlvr/model_repo/releases/tag/all_public_uvr_models)。模型默认位于数据目录下的 `models/UVR-MDX-NET-Inst_HQ_4.onnx`。换位置用 `--model` 指定同一版本，脚本会核验 SHA-256。
