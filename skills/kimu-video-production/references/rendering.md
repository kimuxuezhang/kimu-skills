# 用本地工具渲染上下分屏

## 准备

需要 Python 3.10 或更新版本，以及支持 libass、libx264 和 AAC 的 FFmpeg 构建。ffprobe 随 FFmpeg 安装。使用设备上可用的中文字体，或通过 `--font-family` 与 `--font-file` 指定已有字体。两项工具也支持通过 `--ffmpeg` 与 `--ffprobe` 指定可执行文件。

上半屏保留原片比例并适应 1080×608，下半屏解释区为 1080×832。第一路音频用原片裁切后重编码。原片和字幕保留。Python 脚本只依赖标准库。

## 准备下半屏

内置方式使用 UTF-8 JSON 文件。每项必须有一行标题或一张图片。说明可选，图片路径相对于 JSON 所在目录。起、止时间单位为秒，以最终输出起点为零。各段有序且互不重叠。字幕仍以未裁切原片时间交入。

```json
[
  {"start": 0, "end": 2.8, "title": "课程怎样筛选学生？"},
  {"start": 2.8, "end": 6.5, "title": "先看实际数据", "image": "assets/stats.png"}
]
```

```bash
python3 scripts/render_split.py --video input.mp4 --srt input.srt --panels panels.json --output review.mp4
```

Windows 上可用已安装的 `python` 或 `py -3` 调用。以上命令从该 Skill 目录运行。若原片已经直接起口，默认保留全部视频；若准备段需裁去，传入现场确认的 `--trim-start 秒数`。脚本会同步换算普通字幕，JSON 的输出时点保持原值。

用独立动效轨时，把 `--panels panels.json` 改成 `--motion motion.mp4`。动效轨必须为 1080×832，覆盖整个输出时长，从裁切后的零点开始。动效轨中的音频不进入合成。外部动效工具由使用者按其安装说明和许可配置，例如自备 Motion Craft 或任意可导出同尺寸 MP4 的制作工具。

## 交付验收

渲染结果包括 `review.mp4` 以及单独的 `review_subtitles/` 子目录内的字幕。关键场景、字幕、原声和尾部应从实际成片检视。下半屏图片可以用本地获准素材，也可以使用可核对的真实发布页截图。保留分段 JSON 和其使用的素材，方便修订与复现。
