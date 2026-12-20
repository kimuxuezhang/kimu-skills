"""Read-only delivery checks for a talking-head or interview master and UTF-8 SRT."""
import argparse
from fractions import Fraction
import json
from pathlib import Path
import re
import subprocess
import sys

STAMP = r"(\d{2,}:[0-5]\d:[0-5]\d[,.]\d{3})"
TIMES = re.compile(STAMP + r"\s*-->\s*" + STAMP + r"(?:\s+.*)?")


def millis(stamp):
    h, m, s, ms = map(int, re.split(r"[:,.]", stamp))
    return ((h * 60 + m) * 60 + s) * 1000 + ms


def check_srt(path, duration, errors):
    text = path.read_text(encoding="utf-8-sig").strip()
    if not text:
        errors.append("SRT 文件为空")
        return 0
    blocks = re.split(r"\n(?:[ \t]*\n)+", text)
    last_start = furthest = -1
    for index, block in enumerate(blocks, 1):
        lines = block.splitlines()
        label = f"SRT 第 {index} 段"
        if lines[0].strip() != str(index):
            errors.append(f"{label} 编号不连续")
        match = TIMES.fullmatch(lines[1].strip()) if len(lines) > 1 else None
        if not match:
            errors.append(f"{label} 时间码格式错误")
            continue
        start, end = map(millis, match.groups())
        if start >= end:
            errors.append(f"{label} 时长不为正")
        if start < last_start:
            errors.append(f"{label} 起点乱序")
        if start < furthest:
            errors.append(f"{label} 起点早于前面字幕的结束时间")
        if duration is not None and max(start, end) > round(duration * 1000):
            errors.append(f"{label} 超出视频时长")
        last_start, furthest = start, max(end, furthest)
        caption = "\n".join(lines[2:])
        if "-->" in caption:
            errors.append(f"{label} 疑似缺少空行")
        if not re.sub(r"<[^>]*>|\{\\[^}]*\}|[\u200b\ufeff]", "", caption).strip():
            errors.append(f"{label} 字幕为空")
    return len(blocks)


def seconds(stream, key):
    value = stream.get(key)
    return None if value in (None, "N/A") else float(value)


def check_media(args, result):
    if not args.video.is_file():
        raise ValueError(f"找不到视频 {args.video}")
    path = str(args.video.resolve())
    cmd = [args.ffprobe, "-v", "error", "-show_streams", "-show_format", "-of", "json", path]
    info = json.loads(subprocess.check_output(cmd, stderr=subprocess.PIPE))
    errors = result["errors"]
    streams = info["streams"]
    video = next((s for s in streams if s["codec_type"] == "video"
                  and not s.get("disposition", {}).get("attached_pic")), None)
    if not video:
        errors.append("没有视频画面")
        return
    duration = seconds(video, "duration")
    video_start = seconds(video, "start_time")
    container = seconds(info["format"], "duration")
    rate = video.get("avg_frame_rate", "0/0")
    if rate in ("0/0", "N/A"):
        rate = video.get("r_frame_rate", "0/0")
    fps = float(Fraction(rate)) if rate not in ("0/0", "N/A") else 0
    result.update(duration_s=duration, container_s=container, video_start_s=video_start,
                  fps=round(fps, 6), rate=rate, frames=video.get("nb_frames"),
                  size=[video["width"], video["height"]], audio=[])
    if not duration or duration < 0 or video_start is None or fps <= 0:
        errors.append("视频时长、起点或帧率无效，无法完整核验")
    for stream in streams:
        if stream["codec_type"] != "audio":
            continue
        index = stream["index"]
        start = seconds(stream, "start_time")
        length = seconds(stream, "duration")
        track = {"index": index, "duration_s": length, "start_s": start}
        result["audio"].append(track)
        if start is None or not length or length < 0:
            errors.append(f"音轨 {index} 无法核验时长或起点")
        elif duration and video_start is not None:
            # Positive means audio starts or ends later than video.
            head = round(1000 * (start - video_start), 3)
            tail = round(1000 * (start + length - video_start - duration), 3)
            track.update(start_delta_ms=head, end_delta_ms=tail)
            if max(abs(head), abs(tail)) > args.av_tol_ms:
                errors.append(f"音轨 {index} 首尾偏差超过 {args.av_tol_ms} ms")
    if not result["audio"]:
        errors.append("没有音轨")
    if args.srt:
        result["srt_cues"] = check_srt(args.srt, duration or container, errors)
    if args.decode:
        cmd = [args.ffmpeg, "-nostdin", "-v", "error", "-xerror", "-i", path,
               "-map", f"0:{video['index']}", "-map", "0:a?", "-f", "null", "-"]
        proc = subprocess.run(cmd, stderr=subprocess.PIPE)
        result["decode"] = "failed" if proc.returncode or proc.stderr.strip() else "ok"
        if result["decode"] == "failed":
            errors.append("解码报错 " + proc.stderr.decode("utf-8", "replace")[-1000:])


def main():
    parser = argparse.ArgumentParser(description="质检成片。退出码 0 通过，1 质检未通过，2 文件或工具异常。")
    parser.add_argument("video", type=Path)
    parser.add_argument("--srt", type=Path, help="UTF-8 单语 SRT，序号从 1 开始")
    parser.add_argument("--ffprobe", default="ffprobe")
    parser.add_argument("--ffmpeg", default="ffmpeg")
    parser.add_argument("--decode", action="store_true", help="完整解码主画面与全部音轨")
    parser.add_argument("--av-tol-ms", type=int, default=100, help="音轨相对视频首尾的容许偏差（毫秒）")
    args = parser.parse_args()
    if args.av_tol_ms < 0:
        parser.error("容许偏差应为非负整数")
    result = {"video": str(args.video), "errors": [], "decode": "not_run"}
    try:
        check_media(args, result)
        code = int(bool(result["errors"]))
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as exc:
        detail = (getattr(exc, "stderr", None) or b"").decode("utf-8", "replace")
        result["errors"].append(f"{exc} {detail}".strip())
        code = 2
    result["ok"] = code == 0
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return code


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
