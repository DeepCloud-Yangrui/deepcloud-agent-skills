"""Look up a Douyin music label and process an associated local file."""

import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

from share import lookup, resolve


LIBRARY_ROOT = Path(__file__).resolve().parent.parent.parent
HOME = Path(os.environ.get("DOUYIN_BGM_HOME") or LIBRARY_ROOT.parent / "抖音BGM").expanduser()
MODEL = HOME / "models" / "UVR-MDX-NET-Inst_HQ_4.onnx"
CHECKSUM = "3c4b5b9b05090fdf238f38ba5046813982d50e2a652e9cb3324ea79720c3c9c8"
EXTENSIONS = {".mp4", ".mov", ".m4v", ".mkv", ".webm", ".mp3", ".wav", ".flac",
              ".m4a", ".aac", ".ogg", ".opus", ".avi"}
INPUT = ["-protocol_whitelist", "file,pipe", "-format_whitelist",
         "mov,mp4,m4a,3gp,3g2,mj2,matroska,webm,mp3,wav,flac,aac,ogg,avi"]
RATE = 44100


def local_match(folder, post_id):
    if not folder.is_dir() or not post_id:
        return None
    pattern = re.compile(rf"(?<!\d){re.escape(post_id)}(?!\d)")
    matches = [f for f in folder.iterdir() if f.suffix.lower() in EXTENSIONS
               and pattern.search(f.stem) and f.is_file()]
    if len(matches) > 1:
        raise ValueError("有多份同编号素材，请用 --file 指定其中一份。")
    return matches[0] if matches else None


def run(program, *args):
    result = subprocess.run([program, "-v", "error", *args], stdin=subprocess.DEVNULL,
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False)
    if result.returncode:
        message = result.stderr.decode("utf-8", "replace").strip()[:450]
        raise ValueError(f"{program} 处理失败。{message}")
    return result.stdout


def probe(path):
    result = run("ffprobe", *INPUT, "-select_streams", "a:0", "-show_entries",
                 "stream=duration,codec_name,channels,sample_rate", "-of", "json", path)
    streams = json.loads(result).get("streams")
    if not streams:
        raise ValueError("文件没有音轨。")
    stream = streams[0]
    duration = float(stream.get("duration", 0))
    if not math.isfinite(duration) or duration <= 0:
        duration = 0
    return stream, duration


def predict(source, model, duration, temp):
    if not model.is_file():
        raise ValueError(f"缺少分离模型 {model}")
    with model.open("rb") as handle:
        if hashlib.file_digest(handle, "sha256").hexdigest() != CHECKSUM:
            raise ValueError("分离模型与指定版本的校验值不符。")
    import numpy as np
    from instrumental import separate

    # Back both long waveforms with temporary files in the output directory.
    raw, stem = temp / "source.f32", temp / "stem.f32"
    args = ["-nostdin", *INPUT, "-i", source, "-map", "0:a:0", "-ac", "2",
            "-ar", str(RATE), "-f", "f32le"]
    if duration:
        args.extend(["-t", str(duration)])
    run("ffmpeg", *args, raw)
    size = raw.stat().st_size
    if not size or size % 8:
        raise ValueError("未解码到音频样本。")
    shape = (size // 8, 2)
    samples = np.memmap(raw, dtype="<f4", mode="r", shape=shape)
    result = np.memmap(stem, dtype="<f4", mode="w+", shape=shape)
    try:
        separate(samples, model, result)
        if max(float(result.max()), -float(result.min())) < 1e-5:
            raise ValueError("分离后接近静音，未检测到可用伴奏。")
        result.flush()
    finally:
        del result, samples
    return stem


def export(source, folder, mode, fmt, model):
    if not all(shutil.which(tool) for tool in ("ffmpeg", "ffprobe")):
        raise ValueError("需要 FFmpeg 和 ffprobe。")
    if not source.is_file() or source.suffix.lower() not in EXTENSIONS:
        raise ValueError("请指定本地视频或音频文件。")
    source = source.resolve()
    _, duration = probe(source)
    folder = folder.resolve()
    folder.mkdir(parents=True, exist_ok=True)
    codec = ["-c:a", "libmp3lame", "-q:a", "2"] if fmt == "mp3" else ["-c:a", "pcm_s24le"]
    with tempfile.TemporaryDirectory(dir=folder) as temp:
        if mode == "bgm":
            stem = predict(source, model, duration, Path(temp))
            args = ["-f", "f32le", "-ac", "2", "-ar", str(RATE), "-i", stem]
            name = "伴奏"
        else:
            args = [*INPUT, "-i", source]
            if duration:
                args.extend(["-t", str(duration)])
            name = "完整音轨"
        output = Path(temp) / f"audio.{fmt}"
        run("ffmpeg", "-nostdin", "-n", *args, "-map", "0:a:0", "-map_metadata", "-1",
            "-vn", *codec, output)
        stream, actual = probe(output)
        if not actual or (duration and abs(actual - duration) > 0.15):
            raise ValueError("导出时长异常，未交付该文件。")
        base = f"{source.stem[:85]}_{name}"
        target = folder / f"{base}.{fmt}"
        seq = 1
        while target.exists():
            seq += 1
            target = folder / f"{base}_{seq}.{fmt}"
        output.rename(target)
    return {"file": str(target), "track": name, "seconds": round(actual, 3),
            "codec": stream["codec_name"], "channels": stream["channels"]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--share", help="单条抖音分享文案或 URL，传 - 从标准输入读取")
    parser.add_argument("--file", type=Path, help="用户提供的本地音视频")
    parser.add_argument("--library", type=Path, default=HOME / "素材")
    parser.add_argument("--out", type=Path, default=HOME / "导出")
    parser.add_argument("--model", type=Path, default=MODEL)
    parser.add_argument("--mode", choices=["info", "bgm", "mix"], default="bgm")
    parser.add_argument("--format", choices=["mp3", "wav"], default="mp3")
    opts = parser.parse_args()
    if not (opts.share or opts.file) or (opts.mode == "info" and not opts.share):
        parser.error("请提供 --share 或 --file，info 模式需要 --share。")
    result = {}
    try:
        if opts.share:
            try:
                text = sys.stdin.read() if opts.share == "-" else opts.share
                result.update(lookup(*resolve(text)))
            except (ValueError, OSError) as exc:
                if not opts.file or opts.mode == "info":
                    raise
                result.update(status="unavailable", reason=str(exc))
        if opts.mode != "info":
            source = opts.file or local_match(opts.library, result.get("post_id"))
            if source:
                result.update(export(source, opts.out, opts.mode, opts.format, opts.model))
            else:
                result["audio"] = "need_local_file"
                result["library"] = str(opts.library)
        code = 0
    except (OSError, ValueError, ImportError, RuntimeError) as exc:
        result["error"] = str(exc)
        code = 1
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return code


if __name__ == "__main__":
    sys.exit(main())
