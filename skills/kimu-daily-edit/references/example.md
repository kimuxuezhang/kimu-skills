# 讲题示例 · 怎样比较两个分数

这是虚构练习。可以直接对助手说“剪掉第二句的试讲，保留通分的理由，给我单排字幕版、无字版和三张原片封面候选。”

## 试剪九秒

复制本模块到可写的练习目录，进入副本根目录，新建 `demo` 文件夹，放入 `demo/source.mp4`。以下命令限起点为零、音画对齐、至少 12 秒的单机位 1080×1920、25 fps、SDR 竖屏，使用第一路画面与第一路声音。先按[工具检查](delivery.md)准备环境。真实素材请按试听结果换时码和台词，已有输出时换新文件名。

原片保留第 1 至 5 秒的提问，删掉第 5 至 7 秒的重录，接上第 7 至 12 秒的解释。成片第二句从第 4 秒开始。将下段存为 UTF-8 的 `demo/dialogue.ass`，字体名按实际安装替换。

```ass
[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Talk,Source Han Serif CN Heavy,79,&H00FFFFFF,&H00FFFFFF,&H00000000,&H20000000,0,0,0,0,100,100,0,0,1,0,3,5,45,45,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
Dialogue: 0,0:00:00.00,0:00:04.00,Talk,,0,0,0,,{\pos(540,1574)}这两个分数怎么比大小？
Dialogue: 0,0:00:04.00,0:00:06.40,Talk,,0,0,0,,{\pos(540,1574)}先通分，让分母相同
Dialogue: 0,0:00:06.40,0:00:09.00,Talk,,0,0,0,,{\pos(540,1574)}再比较分子
```

在模块副本根目录逐行执行。两路输出共用同一剪辑点，`clean.mp4` 无新增字幕，`result.mp4` 带字幕。最后一行从原片提取一个候选帧，实际选封面时另选两个时刻和文件名。

```sh
ffprobe -v error -show_streams -show_format -of json demo/source.mp4
ffmpeg -n -i demo/source.mp4 -filter_complex "[0:v:0]trim=1:5,setpts=PTS-STARTPTS[v1];[0:a:0]atrim=1:5,asetpts=PTS-STARTPTS[a1];[0:v:0]trim=7:12,setpts=PTS-STARTPTS[v2];[0:a:0]atrim=7:12,asetpts=PTS-STARTPTS[a2];[v1][a1][v2][a2]concat=n=2:v=1:a=1[v][a];[v]split[clean][cap];[cap]ass=demo/dialogue.ass[sub];[a]asplit[a3][a4]" -map "[clean]" -map "[a3]" -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a aac -b:a 192k demo/clean.mp4 -map "[sub]" -map "[a4]" -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a aac -b:a 192k demo/result.mp4
ffmpeg -n -i demo/dialogue.ass -c:s text -f srt demo/dialogue.srt
ffmpeg -n -ss 2 -i demo/source.mp4 -frames:v 1 -update 1 demo/cover-A.png
```

按[交付检查](delivery.md)分别检查两个视频，预期各 9 秒、225 帧，带字幕版对应三条 SRT。第 4 秒重点听接缝，检查字幕切换。只从对白轨导出 SRT，避免混入其他图层的文字。

## 按画幅调整

全幅竖屏实白字高可从短边约 4.8% 起调。若老师指定横屏原画加下方图解，可试用 1080×1920 画布，上留 180 像素，16∶9 原画等比放至约 608 像素高，下方图解 832 像素，底留 300 像素。对白试用 ASS 72，锚点 (540,750)，实白字高约 47 像素。按真实画幅和平台预览调整。

讲通分时先出现两条等长分数条，按原分母分格，再细分到相同单位，最后比较着色长度。动作贴合原声，避免挡住题目与右侧按钮。仅需包装时保留原片全长，不执行上面的删减命令。
