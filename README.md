# Codex Video Director

*A video direction and production workflow for OpenAI Codex / 面向 OpenAI Codex 的视频导演与制作工作流*

**Turn a creative brief, project assets, or a reference film into a directed, rendered, and reviewable video workflow with Codex.**

**让 Codex 从创意简报、项目素材或参考影片出发，规划视频、完成渲染，并交付可检查的作品。**

This is a workflow and instruction set for Codex—not model training, a model change, or an official Claude feature. Claude Opus / Fable examples are treated as creative references; results depend on your brief, assets, tools, and review.

这是供 Codex 使用的工作流与指令集，不会训练或更改模型，也不是 Claude 的官方功能。Claude Opus / Fable 的作品示例仅作为创作参考；实际结果取决于你的简报、素材、工具和审核。

## What it helps with / 能做什么

- **Brief to film:** Turn a rough idea and available assets into a visual concept, shot plan, representative test, and finished video.<br>
  **从简报到影片：** 将初步想法和现有素材整理成视觉构思、镜头计划、代表性试片和完整成片。
- **Creative revisions:** Improve a specific issue in an existing video while preserving the moments and decisions that already work.<br>
  **创意修改：** 针对现有影片中的具体问题进行调整，同时保留已经有效的镜头和创作决定。
- **Reference-film study:** Compare a reference clip with its prompt, note what happens at a timecode, why it reads well, and when that technique may transfer.<br>
  **参考影片研究：** 对照参考片段和提示词，记录特定时间点发生了什么、为何表达清晰，以及这种方法适用于哪些场景。
- **A practical production workflow:** Choose tools for the job—Remotion for reproducible compositions and timelines, FFmpeg for media inspection and editing, or Three.js when spatial interaction is useful. Use only what the project needs.<br>
  **实用的制作流程：** 按任务选择工具：用 Remotion 构建可复现的合成与时间线，用 FFmpeg 检查和剪辑媒体，在需要空间交互时使用 Three.js。只引入项目真正需要的工具。
- **Reviewable deliverables:** Work toward an exported video and editable project, checking representative frames, timing, legibility, and final output rather than stopping at a concept.<br>
  **可检查的交付物：** 以导出视频和可编辑工程为目标，检查代表帧、节奏、可读性和最终输出，而不止停留在创意构思。

The Skill guides Codex's work; it does not guarantee a particular aesthetic or replace human creative review.

这个 Skill 用于指导 Codex 的工作，不保证固定的审美效果，也不能取代人工创意审核。

## Install / 安装

Clone the repository into Codex's personal skills directory. The folder name `video-director` matches the Skill name:

将仓库克隆到 Codex 的个人 Skills 目录。文件夹名 `video-director` 与 Skill 名称一致：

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

Start a new Codex conversation and invoke it with `$video-director`. If your Codex setup uses a custom `CODEX_HOME`, put the `video-director` folder under that directory's `skills` folder instead.

重新开始 Codex 对话，并使用 `$video-director` 调用。如果你的 Codex 使用自定义 `CODEX_HOME`，请将 `video-director` 文件夹放进该目录下的 `skills` 文件夹。

## Try it / 试用

Ask Codex for a concrete task, for example:

给 Codex 一个明确的任务，例如：

> Use these three sample photos and measured spectra to make a 30-second landscape research film showing how the peak position changes. Keep the data units visible and deliver an MP4 plus an editable project.
>
> 用这三张样品照片和实测光谱制作一段 30 秒横屏研究短片，展示峰位如何变化。保留数据单位，并交付 MP4 和可编辑工程。

> Study 00:06–00:10 in this reference clip alongside its prompt. Explain what makes the information easy to read, then save one timecoded observation that could inform a product demo.
>
> 对照提示词研究这段参考片的 00:06–00:10，说明哪些处理让信息更容易读懂，并保存一条可用于产品演示的带时间码观察。

> The movement at 00:12 works, but the label disappears too quickly. Keep the direction of motion and give viewers enough time to read before the next shot.
>
> 00:12 的运动效果不错，但标签消失得太快。保留运动方向，并在进入下一镜头前留出足够的阅读时间。

## Render the included example / 渲染随附示例

The repository includes an original 3-second, silent geometric animation project at [`examples/line-study`](examples/line-study). To render its 960 × 540, 24 fps MP4, install Node.js and npm, then run:

仓库在 [`examples/line-study`](examples/line-study) 中提供了一个原创的 3 秒无声几何动画工程。要渲染为 960 × 540、24 fps 的 MP4，请安装 Node.js 和 npm，然后运行：

```shell
cd examples/line-study
npm ci
npm run render
```

The output is `examples/line-study/out/line-study.mp4`. Run `npm run studio` in the same directory to preview and edit the composition. The example is source code, not a pre-rendered demo; rendering downloads the project dependencies and Remotion's browser components.

输出文件为 `examples/line-study/out/line-study.mp4`。在相同目录运行 `npm run studio` 可预览和编辑合成。仓库提供的是示例源代码，不是已渲染的演示视频；首次渲染会下载项目依赖和 Remotion 配套的浏览器组件。

To create a timecoded frame index and media probe report for a rendered clip, install Python 3.10+ and FFmpeg/ffprobe, then run this from the repository root:

要为已渲染的视频生成带时间码的画面索引和媒体探测报告，请安装 Python 3.10+ 与 FFmpeg/ffprobe，然后在仓库根目录运行：

```shell
python scripts/study_frames.py examples/line-study/out/line-study.mp4 work/line-review --frames 8
```

Open `work/line-review/index.html` in a browser. On systems where the command is `python3`, use that instead.

在浏览器中打开 `work/line-review/index.html`。如果你的系统使用 `python3` 命令，请相应替换命令中的 `python`。

## How it works / 工作方式

1. **Understand the brief and assets.** Identify the audience, strongest visual moment, available evidence, and delivery requirements.<br>
   **理解简报与素材。** 明确受众、最值得呈现的视觉瞬间、现有依据和交付要求。
2. **Direct the sequence.** Decide what viewers see first, what changes, and what they should understand or feel by the end.<br>
   **规划镜头顺序。** 决定观众先看到什么、画面如何变化，以及最终应理解或感受到什么。
3. **Choose a suitable implementation.** Use the project's existing setup where possible; add rendering tools only when they help.<br>
   **选择合适的实现方式。** 尽可能沿用项目已有配置；只在确有帮助时增加渲染工具。
4. **Test and review.** Make a representative frame or short sequence, check it at the target size and normal speed, then refine and render.<br>
   **试做并审核。** 制作代表帧或短片段，以目标尺寸和正常速度检查，再据此改进和渲染。
5. **Verify delivery.** Check the exported media and provide the editable project when requested.<br>
   **核对交付。** 检查导出的媒体，并在用户需要时提供可编辑工程。

For reference study, compare a specific moment with its prompt, record the timecode and visible effect, and note the conditions under which the technique may transfer. Reference material informs decisions; it does not override the current project's brief.

研究参考片时，对照某个具体片段及其提示词，记录时间码、可见效果和方法可能迁移的条件。参考素材用于辅助判断，不会取代当前项目的创作简报。

## Project contents / 项目内容

- [`SKILL.md`](SKILL.md) — Skill definition and task-routing workflow / Skill 定义与任务路由流程
- [`references/`](references/) — Direction, rendering, delivery, and reference-study guidance / 导演、渲染、交付与参考研究指南
- [`examples/line-study/`](examples/line-study/) — Original Remotion example project / 原创 Remotion 示例工程
- [`scripts/study_frames.py`](scripts/study_frames.py) — Frame sampling and media inspection helper / 抽取画面与检查媒体的辅助脚本
- [`scripts/archive_skillry.py`](scripts/archive_skillry.py) — Reference-library utility / 参考资料库工具

## License / 许可证

The original text and code in this repository are provided under the [MIT License](LICENSE). Third-party software, fonts, source films, prompts, and trademarks remain subject to their respective owners' terms. See [Remotion's license information](https://www.remotion.dev/license) for its applicable terms.

本仓库中的原创文本和代码依据 [MIT 许可证](LICENSE) 发布。第三方软件、字体、原始影片、提示词和商标仍受各自权利人的条款约束。Remotion 的相关条款请参阅[官方许可说明](https://www.remotion.dev/license)。
