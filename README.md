# Kimu Skills

Kimu 是一组面向商业思考、学习与内容工作的可组合 Agent Skills。教培和知识付费是其中的优势场景之一，但不是工具箱的唯一使用范围。统一入口是 `kimu`，日常使用不依赖某个 Agent 的专用斜杠或美元符号语法。

## 包含模块

| 模块 | 用途 |
|---|---|
| `kimu` | 理解当前任务并路由到合适模块 |
| `kimu-roundtable` | 多专家圆桌，比较理论分歧与决策条件 |
| `kimu-learning-coach` | 连续、自适应的主题学习与读书共学 |
| `kimu-concept-clarifier` | 把模糊说法变成有标准、有边界的工作定义 |
| `kimu-business-diagnosis` | 通用商业模式诊断，包含内容、知识产品与教培场景 |
| `kimu-case-bank` | 公共可核验案例与本机私有案例的分层管理 |
| `kimu-viewpoint-script` | 课程材料转观点提词稿 |
| `kimu-counter-consensus-reasoning` | Kimu 反共识推理（Kimu Counter-Consensus Reasoning），识别错误共识并建立更准确的判断 |
| `kimu-video-production` | 横屏口播与同版 SRT 转竖屏上下分屏审片，支持图解、截图和字幕 |
| `kimu-daily-edit` | 单人口播去口误、保留示范和停顿、校字幕、选真人封面 |
| `kimu-interview-edit` | 多人访谈的原声预告、选镜、章节导航、轻配乐和短切片 |

## 一句话安装

本仓库公开可访问。在终端运行：

```bash
npx -y skills add kimuxuezhang/kimu-skills -g --all
```

如果已下载到电脑，也可以从本地目录安装：

```bash
npx -y skills add /你的绝对路径/kimu-skills -g --all
```

以上方式需要 Node.js、网络和终端执行权限。`--all` 会把全部 Skill 安装到 Skills CLI 当前支持并检测到的 Agent；它不保证覆盖未被该 CLI 支持的 Agent。

### WorkBuddy

如果 Skills CLI 没有识别 WorkBuddy，请在 WorkBuddy 的「技能」页面选择「添加技能」，分别上传 `skills/` 下包含 `SKILL.md` 的模块文件夹或 ZIP。

## 日常口播和访谈剪辑

已有旧版的 Codex 用户可以只安装两项剪辑技能和更新统一入口。

```bash
npx -y skills add kimuxuezhang/kimu-skills --skill kimu-daily-edit --skill kimu-interview-edit --skill kimu -a codex -g
```

也可以下载[口播剪辑包](https://kimuxuezhang.github.io/studio/downloads/kimu-daily-edit.zip)、[访谈剪辑包](https://kimuxuezhang.github.io/studio/downloads/kimu-interview-edit.zip) 或[工作室整包](https://kimuxuezhang.github.io/studio/downloads/kimu-studio.zip)。工作室整包已含两个剪辑模块，任选一种安装方式即可。网页可以生成剪辑任务书，实际出片要在能读取素材、执行命令的本地 Agent 中完成。

- [日常口播剪辑](skills/kimu-daily-edit/SKILL.md)　「把这个目录里的两遍口播剪成一条。保留示范后的跟练时间，校对字幕，先给我三张实拍封面选帧。」
- [访谈视频剪辑](skills/kimu-interview-edit/SKILL.md)　「按说话人切镜，开场用原声预告，第一问前展示目录，正文加透明白字进度条。补录按语义放回对应话题。」
- 只改一句、只校对字幕或剪一段短问答时，指明版本和范围即可。明确要求上下分屏时使用原有分屏技能。

技能提供操作步骤、示例和质检脚本。先让本地 Agent 检查 Python 3、FFmpeg、ffprobe 和所用字体。烧录 ASS 需要 FFmpeg 支持 libass。语音识别、跟踪美颜或剪映草稿按需准备对应工具。安装包不含视频、字体、模型和音乐，素材留在本机。未获许可勿上传或发布。

## 上下分屏视频

可运行「Kimu：把这条 MP4 和同版 SRT 做成上下分屏」。先准备本机 Python 与 FFmpeg，具体用法见 [视频制作技能](skills/kimu-video-production/SKILL.md)。已装工具包的 Codex 用户可补装新模块并更新统一入口。

```bash
npx -y skills add kimuxuezhang/kimu-skills --skill kimu-video-production --skill kimu -a codex -g
```

## 统一使用方式

安装并启用后，直接用自然语言输入：

```text
Kimu：帮我判断现在该用哪个工具处理这个问题。
```

也可以直达模块：

```text
Kimu 圆桌会议：请推荐三位视角不同的专家讨论“低价产品是否适合早期增长”。
Kimu 学习教练：请带我学习《纳瓦尔宝典》这本书。
Kimu 概念澄清：拆解“个人品牌”这个概念。
Kimu 商业模式诊断：我们有客户但利润一直很低，帮我判断主要约束。
Kimu 案例库：为这个观点找一个可核验案例。
Kimu 观点提词稿：把这份课程材料提炼成授课观点大纲。
Kimu 反共识推理：检查这份文稿中的错误共识和因果问题。
```

Codex、Claude Code 等宿主可能额外提供 `$技能名` 或斜杠命令，但这些只是宿主快捷方式，不是 Kimu 的跨平台使用前提。

## 更新

### 从 v0.3.0 升级

v0.4.0 修改了两个已有模块的技术名称。先移除旧名称：

```bash
npx -y skills remove kimu-chatroom kimu-teacher-business-diagnosis -g -y
```

如果曾经单独安装过 `kimu-consensus-deconstruction`，再运行：

```bash
npx -y skills remove kimu-consensus-deconstruction -g -y
```

然后重新安装完整工具包：

```bash
npx -y skills add kimuxuezhang/kimu-skills -g --all
```

WorkBuddy 手动安装用户需要删除旧名称对应的模块，再重新上传新版 `skills/` 下的模块。

### 后续版本更新

已经安装 v0.4.0 或更高版本时，可运行：

```bash
npx -y skills update kimu kimu-roundtable kimu-learning-coach kimu-concept-clarifier kimu-business-diagnosis kimu-case-bank kimu-viewpoint-script kimu-counter-consensus-reasoning kimu-video-production kimu-daily-edit kimu-interview-edit -g -y
```

通过 WorkBuddy 手动上传的用户需要重新下载并覆盖旧版本。

## 许可证

当前版本为 `0.6.0`，采用 [CC BY-NC 4.0](LICENSE) 非商业许可。

- 可以下载、使用、分享和修改；
- 使用或修改后发布时必须署名 Kimu，并说明是否改动；
- 不允许商业使用。

完整条款以仓库中的 `LICENSE` 为准。
