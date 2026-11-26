#!/usr/bin/env python3
"""Render a 1080x1920 talking-head review video and aligned subtitle files."""
from __future__ import annotations

import argparse
import json
import math
import re
import shutil
import subprocess
import tempfile
from dataclasses import dataclass
from pathlib import Path

WIDTH, HEIGHT = 1080, 1920
UPPER_Y, UPPER_H, LOWER_Y, LOWER_H = 180, 608, 788, 832
PAPER = "0xf7f3eb"
TIMECODE = r"(\d{2,}:\d{2}:\d{2}[,.]\d{3})"


@dataclass(frozen=True)
class Cue:
    start: int
    end: int
    text: str


def milliseconds(stamp: str) -> int:
    hour, minute, second, fraction = map(int, re.split(r"[:,.]", stamp))
    if minute >= 60 or second >= 60:
        raise ValueError(f"Invalid subtitle timestamp: {stamp}")
    return ((hour * 60 + minute) * 60 + second) * 1000 + fraction


def stamp(ms: int, ass: bool = False) -> str:
    if ass:
        ms = ((ms + 5) // 10) * 10
    h, remainder = divmod(ms, 3_600_000)
    m, remainder = divmod(remainder, 60_000)
    s, fraction = divmod(remainder, 1000)
    return f"{h}:{m:02}:{s:02}.{fraction // 10:02}" if ass else f"{h:02}:{m:02}:{s:02},{fraction:03}"


def read_cues(path: Path, trim_ms: int, duration_ms: int) -> list[Cue]:
    data = path.read_text(encoding="utf-8-sig").strip()
    cues = []
    previous = -1
    for block in re.split(r"\n[ \t]*\n", data):
        lines = block.splitlines()
        match = re.fullmatch(fr"{TIMECODE}\s*-->\s*{TIMECODE}", lines[1].strip()) if len(lines) >= 3 else None
        if not match or not lines[0].strip().isdigit():
            raise ValueError(f"Invalid SRT block: {block[:85]!r}")
        start, end = map(milliseconds, match.groups())
        if end <= start or start < previous:
            raise ValueError(f"Invalid or unordered SRT range: {lines[1]}")
        previous = start
        start, end = max(0, start - trim_ms), min(duration_ms, end - trim_ms)
        if end - start >= 10:
            text = " ".join(line.strip() for line in lines[2:])
            cues.append(Cue(start, end, re.sub(r"</?(?:b|i|u)>", "", text, flags=re.I)))
    if not cues:
        raise ValueError("No subtitle cues fall within the output")
    return cues


def ass_text(text: str) -> str:
    return text.replace("\\", "＼").replace("{", "｛").replace("}", "｝")


def font_name(value: str) -> str:
    if not value.strip() or any(c in value for c in ",\r\n"):
        raise ValueError("Font family must be a single nonempty ASS font name")
    return value


def ass_header(font: str) -> str:
    return f"""[Script Info]
ScriptType: v4.00+
PlayResX: {WIDTH}
PlayResY: {HEIGHT}
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Caption,{font},58,&H00FFFFFF,&H00FFFFFF,&H00000000,&H85000000,0,0,0,0,100,100,0,0,1,2,1,2,72,72,0,1
Style: Title,{font},80,&H00292616,&H00292616,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,0,0,8,65,65,0,1
Style: Note,{font},44,&H00565E21,&H00565E21,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,8,65,65,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""


def event(style: str, start: int, end: int, text: str, position: str, layer: int) -> str:
    return f"Dialogue: {layer},{stamp(start, True)},{stamp(end, True)},{style},,0,0,0,,{{{position}}}{ass_text(text)}\n"


def run(args: list[str], **kwargs) -> subprocess.CompletedProcess:
    return subprocess.run(args, check=True, **kwargs)


def executable(value: str) -> str:
    path = shutil.which(value)
    if path is None:
        raise ValueError(f"Tool not found: {value}. Install it or provide its executable path.")
    return str(Path(path).resolve())


def probe(tool: str, path: Path) -> dict:
    return json.loads(run([tool, "-v", "error", "-show_format", "-show_streams", "-of", "json", str(path)],
                          capture_output=True).stdout)


def panel_entries(path: Path, duration: float) -> list:
    value = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(value, list) or not value:
        raise ValueError("The panels file must contain a nonempty JSON array")
    entries = []
    previous_end = 0.0
    for row in value:
        start, end = float(row["start"]), float(row["end"])
        if not (0 <= start < end <= duration + .001 and start >= previous_end):
            raise ValueError("Panels must be ordered and non-overlapping, within output runtime")
        title, note = row.get("title", ""), row.get("note", "")
        if any(not isinstance(s, str) or "\n" in s or "\r" in s for s in (title, note)):
            raise ValueError("Panel titles and notes must each be one line")
        image = (path.parent / row["image"]).resolve(strict=True) if row.get("image") else None
        if not (image or title):
            raise ValueError("Each panel needs an image or a title")
        entries.append((start, end, title, note, image))
        previous_end = end
    return entries


def main(opts: argparse.Namespace) -> None:
    ffmpeg, ffprobe = executable(opts.ffmpeg), executable(opts.ffprobe)
    capabilities = run([ffmpeg, "-hide_banner", "-filters"], capture_output=True, text=True).stdout
    if not re.search(r"(?m)^\s*\S+\s+ass\s+V->V", capabilities):
        raise ValueError("FFmpeg is missing the ass filter. Provide a build with libass via --ffmpeg.")
    video, subtitle = opts.video.resolve(strict=True), opts.srt.resolve(strict=True)
    output = opts.output.resolve()
    if output.suffix.lower() != ".mp4":
        raise ValueError("Output must use .mp4")
    stem_dir = output.parent / f"{output.stem}_subtitles"
    destinations = (output, stem_dir / "captions.srt", stem_dir / "captions.ass")
    if any(p.exists() for p in destinations):
        raise ValueError("An output already exists. Choose a new output name.")
    info = probe(ffprobe, video)
    upper = next(s for s in info["streams"] if s["codec_type"] == "video")
    if not any(s["codec_type"] == "audio" for s in info["streams"]):
        raise ValueError("Input MP4 must contain the original speech track")
    source_duration = float(upper.get("duration") or info["format"]["duration"])
    if not math.isfinite(opts.trim_start) or not 0 <= opts.trim_start < source_duration:
        raise ValueError("Trim start must fall inside the source video")
    duration = source_duration - opts.trim_start
    cues = read_cues(subtitle, round(opts.trim_start * 1000), round(duration * 1000))
    font = font_name(opts.font_family)
    captions = ass_header(font)
    for cue in cues:
        captions += event("Caption", cue.start, cue.end, cue.text, r"\an2\pos(540,750)", 2)
    entries = panel_entries(opts.panels.resolve(strict=True), duration) if opts.panels else []
    if opts.motion:
        motion = opts.motion.resolve(strict=True)
        motion_info = probe(ffprobe, motion)
        motion_stream = next(s for s in motion_info["streams"] if s["codec_type"] == "video")
        motion_duration = float(motion_stream.get("duration") or motion_info["format"]["duration"])
        if (motion_stream["width"], motion_stream["height"]) != (WIDTH, LOWER_H) or motion_duration + .05 < duration:
            raise ValueError("Motion input must be 1080x832 and cover the output timeline")
    out_parent = output.parent
    out_parent.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix=".kimu-video-", dir=out_parent) as folder:
        work = Path(folder)
        cmd = [ffmpeg, "-hide_banner", "-loglevel", "warning", "-xerror", "-filter_complex_threads", "1",
               "-ss", str(opts.trim_start), "-i", str(video)]
        base = (f"[0:v]scale={WIDTH}:{UPPER_H}:force_original_aspect_ratio=decrease:"
                f"force_divisible_by=2,setsar=1,pad={WIDTH}:{UPPER_H}:(ow-iw)/2:(oh-ih)/2:color={PAPER},"
                f"pad={WIDTH}:{HEIGHT}:0:{UPPER_Y}:color={PAPER},setpts=PTS-STARTPTS[base]")
        filters = [base]
        canvas = "base"
        overlays = ""
        if opts.motion:
            cmd += ["-i", str(motion)]
            filters += ["[1:v]setpts=PTS-STARTPTS[motion]", f"[base][motion]overlay=0:{LOWER_Y}[layer0]"]
            canvas = "layer0"
        index = 1
        for start, end, title, note, image in entries:
            start_ms, end_ms = round(start * 1000), round(end * 1000)
            top = 816 if image else 1020
            if title:
                overlays += event("Title", start_ms, end_ms, title,
                                  fr"\an8\move(540,{top+14},540,{top},0,220)\fad(160,120)", 0)
            if note:
                overlays += event("Note", start_ms, end_ms, note, fr"\an8\pos(540,{top+110 if not image else 1510})\fad(200,120)", 1)
            if image:
                cmd += ["-i", str(image)]
                image_height = 520 if title or note else 744
                y = 942 if title else 816
                filters.append(f"[{index}:v]scale=940:{image_height}:force_original_aspect_ratio=decrease:force_divisible_by=2,setsar=1[img{index}]")
                filters.append(f"[{canvas}][img{index}]overlay=(W-w)/2:{y}:enable='gte(t,{start})*lt(t,{end})'[layer{index}]")
                canvas = f"layer{index}"
                index += 1
        if opts.font_file:
            font_file = opts.font_file.resolve(strict=True)
            (work / "fonts").mkdir()
            shutil.copy2(font_file, work / "fonts" / font_file.name)
        (work / "render.ass").write_text(captions + overlays, encoding="utf-8")
        filters.append(f"[{canvas}]ass=render.ass{':fontsdir=fonts' if opts.font_file else ''}[final]")
        rendered = work / "review.mp4"
        cmd += ["-filter_complex", ";".join(filters), "-map", "[final]", "-map", "0:a:0",
                "-c:v", "libx264", "-preset", opts.preset, "-crf", "19", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-b:a", "192k", "-t", f"{duration:.6f}", "-movflags", "+faststart", str(rendered)]
        run(cmd, cwd=work)
        aligned_srt = "".join(f"{i}\n{stamp(cue.start)} --> {stamp(cue.end)}\n{cue.text}\n\n"
                              for i, cue in enumerate(cues, 1))
        stem_dir.mkdir(exist_ok=True)
        destinations[1].write_text(aligned_srt, encoding="utf-8")
        destinations[2].write_text(captions, encoding="utf-8")
        rendered.rename(output)
    print(output)
    print(stem_dir)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--video", type=Path, required=True)
    parser.add_argument("--srt", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    lower = parser.add_mutually_exclusive_group(required=True)
    lower.add_argument("--panels", type=Path, help="JSON plan in output time")
    lower.add_argument("--motion", type=Path, help="1080x832 motion video in output time")
    parser.add_argument("--trim-start", type=float, default=0, help="Leading source seconds to remove")
    parser.add_argument("--font-family", default="Noto Sans CJK SC")
    parser.add_argument("--font-file", type=Path, help="Optional local font file")
    parser.add_argument("--ffmpeg", default="ffmpeg")
    parser.add_argument("--ffprobe", default="ffprobe")
    parser.add_argument("--preset", default="fast")
    try:
        main(parser.parse_args())
    except (ValueError, KeyError, StopIteration, OSError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"{error}\n")
