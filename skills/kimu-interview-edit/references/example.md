# 访谈示例 · 课堂上怎样留出思考时间

这是虚构练习。可以直接对助手说“把这段教研对谈剪成整期，开头列出两个问题，正片显示当前问题和进度，给我实拍同框封面候选。”

## 先定成片时间

先剪好原声预告、介绍和问答，再从成片零点标记章节。下例只演示导航，取已经剪好、介绍尚有四秒的横屏片段练习。正式长片的目录放在名片后、第一问前，按问题数量留足阅读时间。

| 成片秒数 | 画面 | 导航 |
|---|---|---|
| 0 至 4 | 双人介绍 | 显示目录，两个问题分别从 00:04、00:09 进入 |
| 4 至 9 | 主持人提问，教师回答 | 01 提问后等多久？ |
| 9 至 14 | 追问与回应 | 02 没人举手怎么办？ |

目录显示时间向下取整到秒。剪辑、播放器章节和进度仍使用精确起点。章内进度为 `(当前时间－本章起点) / (下一章起点－本章起点)`，末章终点用片尾。换机位不重置。下例中每章五秒，动画从 0 到 5000 毫秒。更改成片后，从一份章节表重新生成目录、标题、进度时长和跳转位置。

## 试做两层导航

复制本模块到可写的练习目录，进入副本根目录，新建 `demo` 文件夹，放入 `demo/source.mp4`。下面命令适用于音画起点均为零、至少 14 秒、1920×1080、25 fps、SDR 横屏，使用第一路画面和第一路声音。按[工具检查](delivery.md)准备环境。将下段存为 UTF-8 的 `demo/nav.ass`，把字体名换成本地已安装的中文字体。目录和标题为白字黑影，进度由半透明底线和逐渐变长的白线组成。

```ass
[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Nav,Source Han Serif CN Heavy,56,&H00FFFFFF,&H00FFFFFF,&H00000000,&H20000000,0,0,0,0,100,100,0,0,1,0,3,7,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
Dialogue: 0,0:00:00.00,0:00:04.00,Nav,,0,0,0,,{\pos(96,80)}00:04　提问后等多久？\N00:09　没人举手怎么办？
Dialogue: 0,0:00:04.00,0:00:09.00,Nav,,0,0,0,,{\pos(96,65)}01　提问后等多久？
Dialogue: 0,0:00:09.00,0:00:14.00,Nav,,0,0,0,,{\pos(96,65)}02　没人举手怎么办？
Dialogue: 0,0:00:04.00,0:00:14.00,Nav,,0,0,0,,{\pos(96,142)\shad0\1a&HAA&\p1}m 0 0 l 600 0 600 7 0 7
Dialogue: 1,0:00:04.00,0:00:09.00,Nav,,0,0,0,,{\pos(96,142)\shad0\fscx0\t(0,5000,\fscx100)\p1}m 0 0 l 600 0 600 7 0 7
Dialogue: 1,0:00:09.00,0:00:14.00,Nav,,0,0,0,,{\pos(96,142)\shad0\fscx0\t(0,5000,\fscx100)\p1}m 0 0 l 600 0 600 7 0 7
```

在模块副本根目录逐行执行。已有输出时换新文件名。最后一行从原片取一个候选帧，另选两个真实同框时刻做对比。

```sh
ffprobe -v error -show_streams -show_format -of json demo/source.mp4
ffmpeg -n -i demo/source.mp4 -t 14 -map 0:v:0 -map 0:a:0 -vf "ass=demo/nav.ass" -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a aac -b:a 192k demo/result.mp4
ffmpeg -n -ss 2 -i demo/source.mp4 -frames:v 1 -update 1 demo/cover-A.png
```

按[交付检查](delivery.md)核对成片，预期 14 秒、350 帧。第 2 秒能读目录，第 6.5 秒第一章进度约一半，第 9 秒重置，第 13.9 秒接近填满。实际项目去掉 `-t 14`，按全片时间改导航，按画面移动文字。对白与导航分轨，带字幕版再叠加校过的对白 ASS，无对白字幕版保留导航。另交同版 SRT 和可复制章节表。
