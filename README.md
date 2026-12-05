# Codex Video Director

*Plan and polish cinematic videos with Codex / 用 Codex 构思并打磨更有电影感的视频*

**Give Codex an idea, your footage, or a reference clip. Get a clear creative direction, practical shot-by-shot guidance, and help taking the video from first test to final export.**

给 Codex 一个想法、现有素材或参考片段，它会帮你明确创作方向、规划每个镜头，并从试做推进到最终导出。

This Skill was trained and refined through video-and-prompt case studies involving Claude Opus and Fable. It turns lessons from those examples into practical choices about framing (where people, objects, and text sit in the image), light, camera movement, pacing, typography, and animation.

这套 Skill 通过研究 Claude Opus 与 Fable 相关的视频和提示词案例训练、打磨而成。它会把案例中的做法转化为可执行的选择，例如主体和文字放在哪里、如何布光、镜头如何移动、节奏如何安排，以及字体和动效如何配合。

The training refined this Skill's instructions and workflow—not Codex's underlying model. The examples are creative references, not an official Claude or Fable feature. The goal is to help you work toward polished, cinematic results; every project is different, so review and refine the output.

训练和打磨的是 Skill 的指令与工作流，不是 Codex 底层模型。案例只作为创作参考，不代表 Claude 或 Fable 的官方功能。它旨在帮助你做出更精致、更有电影感的作品；每个项目都不同，成片仍需检查和调整。

## What this Skill helps you do / 这个 Skill 能帮你做什么

- **Make a new video:** Turn your idea and available material into a visual direction, a shot plan, a short test, and—when the tools and project are ready—a rendered video.<br>
  **制作新视频：** 将想法和现有素材整理成视觉方向、镜头计划和短片试做；在工具和工程具备条件时，继续完成渲染。
- **Improve an existing video:** Fix a specific problem—such as a rushed title, unclear action, or flat pacing—without losing the parts that already work.<br>
  **修改已有视频：** 解决标题一闪而过、动作看不清、节奏平淡等具体问题，同时保留原片中有效的部分。
- **Learn from a reference:** Compare a moment in a video with its prompt, then record what works and when that idea may suit another project.<br>
  **研究参考案例：** 对照视频片段和对应提示词，记录有效做法，以及它适合迁移到什么项目。
- **Shape the visual style:** Get concrete guidance on where to place the subject and text, how to use light and color, when to move the camera, and how long titles or animations should stay on screen.<br>
  **打磨画面风格：** 获得具体建议：主体和文字放在哪里、怎样使用光线与颜色、何时移动镜头，以及标题或动效应停留多久。

## How reference cases become useful / 参考案例如何变成实用指导

Rather than simply asking Codex to “make it beautiful,” the Skill studies a chosen moment alongside its prompt. It helps identify what the viewer sees, how the framing and light guide attention, how movement and timing support the message, and how text or animation stays readable.

这个 Skill 不只让 Codex “做得好看”，而是把选定片段和提示词放在一起研究：观众看到了什么、画面和光线如何引导注意力、运动与节奏怎样服务内容，以及文字和动效如何保持清楚易读。

Those observations become a short set of visual directions tailored to your brief and material—not a command to copy someone else's video. For example, a note might say to leave space beside the main subject for a label, reveal the key result before moving the camera, or hold a title until it can be read.

这些观察会结合你的简报和素材，整理成简短的画面指导，而不是照搬别人的影片。例如：在主体旁留出标签位置；镜头移动前先呈现关键结果；标题要停留到观众读完为止。

## What you can get / 你可以得到什么

- A concise plan for the video's message, mood, and visual direction.<br>
  一份简明方案，说明视频要表达什么、营造什么氛围、采用怎样的画面方向。
- Shot-by-shot instructions covering what appears, how it moves, and how long each moment lasts.<br>
  按镜头拆分的指导，说明画面出现什么、如何运动、每个瞬间持续多久。
- A small preview or test to review before building out the whole video.<br>
  一段先行预览或试片，供你在制作完整视频前检查。
- When requested and supported by the project setup, a rendered MP4 and an editable project.<br>
  根据你的要求和工程条件，交付渲染后的 MP4 与可编辑工程。
- Timecoded notes from reference-video studies.<br>
  参考视频研究笔记，并标明对应时间点。

These are working goals, not guaranteed results. The Skill does not promise a fixed style or remove the need for human review.

以上是工作目标，不是结果保证。Skill 不承诺固定风格，也不能取代人工审核。

## Install / 安装

Clone this repository into Codex's personal skills folder. The destination folder name `video-director` matches the Skill name:

将本仓库克隆到 Codex 的个人 Skills 文件夹。目标文件夹使用 `video-director`，与 Skill 名称一致：

**macOS / Linux**

```shell
mkdir -p ~/.codex/skills
git clone https://github.com/JiaqiChen-tju/codex-video-director.git ~/.codex/skills/video-director
```

**Windows PowerShell / Windows 版 PowerShell**

```powershell
New-Item -ItemType Directory -Force "$env:USERPROFILE\.codex\skills" | Out-Null
git clone https://github.com/JiaqiChen-tju/codex-video-director.git "$env:USERPROFILE\.codex\skills\video-director"
```

Start a new Codex conversation and type `$video-director` to use the Skill. If you have set a custom `CODEX_HOME`, put the `video-director` folder inside its `skills` folder instead.

重新开始 Codex 对话，输入 `$video-director` 即可使用。如果你设置了自定义 `CODEX_HOME`，请将 `video-director` 文件夹放进该目录下的 `skills` 文件夹。

## Try it / 试着这样提需求

Give Codex a real brief, for example:

给 Codex 一个具体任务，例如：

> Make a 30-second landscape research video from these three sample photos and measured spectra. Show how the peak position changes, keep the data units visible, and provide an MP4 plus an editable project.
>
> 用这三张样品照片和实测光谱制作一段 30 秒横屏研究视频，展示峰位如何变化，保留数据单位，并交付 MP4 和可编辑工程。

> Study 00:06–00:10 in this reference clip and compare it with its prompt. Explain what makes the information easy to follow, then save one timecoded note that could help with a product video.
>
> 对照提示词研究这段参考片的 00:06–00:10，说明哪些处理让信息更容易看懂，并保存一条可用于产品视频的带时间码笔记。

> The movement at 00:12 works, but the label disappears too quickly. Keep the movement direction and give viewers enough time to read before the next shot.
>
> 00:12 的运动效果不错，但标签消失得太快。保留运动方向，并在进入下一镜头前留出足够的阅读时间。

## Render the included example / 渲染随附示例

An original, silent, 3-second geometric animation is included in [`examples/line-study`](examples/line-study). To render a 960 × 540 video at 24 frames per second, install Node.js and npm, then run:

仓库在 [`examples/line-study`](examples/line-study) 中提供了一个原创的 3 秒无声几何动画。要渲染为 960 × 540、每秒 24 帧的视频，请安装 Node.js 和 npm，然后运行：

```shell
cd examples/line-study
npm ci
npm run render
```

The video is saved to `examples/line-study/out/line-study.mp4`. Run `npm run studio` in the same folder to preview and edit it. The repository includes the example project, not a pre-rendered demo; the first render downloads its dependencies and Remotion's browser components.

视频会保存到 `examples/line-study/out/line-study.mp4`。在相同文件夹运行 `npm run studio` 可预览和编辑。仓库提供的是示例工程，不是已渲染的演示视频；首次渲染会下载所需依赖和 Remotion 配套的浏览器组件。

You can also make a webpage of sample frames with timestamps and basic video details. Install Python 3.10+ and FFmpeg/ffprobe, then run this command from the repository root:

你还可以生成一个网页，查看带时间点的画面截图和视频基本信息。安装 Python 3.10+ 与 FFmpeg/ffprobe 后，在仓库根目录运行：

```shell
python scripts/study_frames.py examples/line-study/out/line-study.mp4 work/line-review --frames 8
```

Open `work/line-review/index.html` in a browser. If your system uses the command `python3`, use that instead.

在浏览器中打开 `work/line-review/index.html`。如果你的系统使用 `python3` 命令，请相应替换命令中的 `python`。

## Project contents / 项目文件

- [`SKILL.md`](SKILL.md) — The Skill's instructions / Skill 的指令
- [`references/`](references/) — Guides for making, reviewing, and delivering videos / 视频制作、检查和交付指南
- [`examples/line-study/`](examples/line-study/) — The example video project / 示例视频工程
- [`scripts/study_frames.py`](scripts/study_frames.py) — Creates the timestamped frame page / 生成带时间点的画面预览页
- [`scripts/archive_skillry.py`](scripts/archive_skillry.py) — Reference-library utility / 参考资料库工具

## License / 许可证

The original text and code in this repository are provided under the [MIT License](LICENSE). Third-party software, fonts, source videos, prompts, and trademarks remain subject to their owners' terms. See [Remotion's license information](https://www.remotion.dev/license) for its applicable terms.

本仓库中的原创文本和代码依据 [MIT 许可证](LICENSE) 发布。第三方软件、字体、原始视频、提示词和商标仍受各自权利人的条款约束。Remotion 的相关条款请参阅[官方许可说明](https://www.remotion.dev/license)。
