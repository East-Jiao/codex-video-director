# Codex Video Director

*Plan and polish cinematic videos with Codex / 用 Codex 构思并打磨更有电影感的视频*

**Give Codex an idea, your footage, or a reference clip. Get a clear creative direction, practical shot-by-shot guidance, and help taking the video from first test to final export.**

给 Codex 一个想法、现有素材或参考片段，它会帮你明确创作方向、规划每个镜头，并从试做推进到最终导出。

This Skill was trained and refined through video-and-prompt case studies involving Claude Opus and Fable. It turns lessons from those examples into practical choices about framing (where people, objects, and text sit in the image), light, camera movement, pacing, typography, and animation.

这套 Skill 通过研究 Claude Opus 与 Fable 相关的视频和提示词案例训练、打磨而成。它会把案例中的做法转化为可执行的选择，例如主体和文字放在哪里、如何布光、镜头如何移动、节奏如何安排，以及字体和动效如何配合。

The training refined this Skill's instructions and workflow—not Codex's underlying model. The examples are creative references, not an official Claude or Fable feature. The goal is to help you work toward polished, cinematic results; every project is different, so review and refine the output.

训练和打磨的是 Skill 的指令与工作流，不是 Codex 底层模型。案例只作为创作参考，不代表 Claude 或 Fable 的官方功能。它旨在帮助你做出更精致、更有电影感的作品；每个项目都不同，成片仍需检查和调整。

## Less back-and-forth, clearer video work / 减少来回沟通，让制作更清楚

When a brief leaves the goal, shot order, or delivery checks unclear, you may need extra messages to restate or correct them. That takes time; with models billed per call or token, extra turns may also increase billable usage and cost. Video Director cannot guarantee fewer turns or lower costs, but a clearer process can help reduce avoidable back-and-forth.

如果简报没有说清目标、镜头顺序或交付检查方式，你可能需要多轮补充和修正。这会花费额外时间；如果使用按调用次数或 Token 计费的模型，增加的轮次也可能增加计费用量和成本。Video Director 不保证一定减少轮次或降低费用，但更清晰的流程有助于减少不必要的来回。

The Skill's first response analyzes your brief, materials and relevant production references. It asks about decisions that materially affect delivery or could cause significant rework. Reversible choices can be tested in a short preview with the assumptions stated.

Skill 首轮结合简报、项目素材与相关技术参考，分析镜头选择、实现方式和验收依据。对实质影响交付或可能造成明显返工的决定集中提问。可逆的选择可以先说明假设，再做短样验证。

### What Video Director does well / Video Director 的强项

- **Turn a description into a filmable plan:** Shape an idea and available material into a story, a sequence of shots, and clear directions for each moment.<br>
  **把描述变成可执行的片子：** 将想法和现有素材整理成故事、镜头顺序，以及每个画面的明确指导。
- **Choose tools to fit the material:** Use FFmpeg to inspect or cut video, Remotion to build animated scenes from code, or Three.js for 3D and spatial visuals—only when they suit the task.<br>
  **按素材选择合适工具：** 用 FFmpeg 检查或剪辑视频，用 Remotion 编写动画画面，或在需要 3D 与空间视觉时使用 Three.js；只选择适合当前任务的工具。
- **Test the difficult moment first:** Make a representative frame or short segment, review it at the intended size and normal playback speed, and refine it before building the full video.<br>
  **先试做最难的镜头：** 先制作一张代表帧或一小段片段，以目标尺寸和正常播放速度检查，再决定如何扩展到整部视频。
- **Check the finished video:** Review timing, readable titles, and the exported file; provide an MP4 and editable project when requested and supported by the project setup.<br>
  **检查成片：** 核对节奏、标题可读性和导出文件；根据用户需求和工程条件，交付 MP4 与可编辑工程。
- **Learn from references with timecodes:** Compare a video moment with its prompt, then note how framing, light, movement, or timing works and when that idea could transfer.<br>
  **带时间码研究参考案例：** 对照视频片段和提示词，记录构图、光线、运动或节奏为何有效，以及这种方法适合迁移到哪些场景。
- **Improve an existing cut without losing what works:** Focus on the requested issue—such as a rushed title or unclear action—while preserving useful choices in the original.<br>
  **修改已有片子，同时保留有效部分：** 针对标题过快、动作不清等指定问题进行调整，不丢掉原片中有用的处理。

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

From a local checkout, run the installer with Git and Python 3.10+. It installs the current committed revision into `$CODEX_HOME/skills/video-director`, or `~/.codex/skills/video-director` when `CODEX_HOME` is unset. Existing installations are preserved.

在本地仓库根目录用 Git 和 Python 3.10+ 运行安装脚本。脚本将当前提交安装到 `$CODEX_HOME/skills/video-director`，未设置 `CODEX_HOME` 时使用 `~/.codex/skills/video-director`。已有安装会保留。

```sh
python scripts/install_skill.py
```

To install directly from GitHub, clone the branch you want into a folder named `video-director`. These examples select this project's `mod/change` branch.

也可以从 GitHub 直接将所需分支克隆到名为 `video-director` 的目录。以下示例使用本项目的 `mod/change` 分支。

**macOS / Linux**

```sh
mkdir -p "${CODEX_HOME:-$HOME/.codex}/skills"
git clone --depth 1 --branch mod/change https://github.com/East-Jiao/codex-video-director.git "${CODEX_HOME:-$HOME/.codex}/skills/video-director"
```

**Windows PowerShell / Windows 版 PowerShell**

```powershell
$videoDirectorCodexRoot = if ($env:CODEX_HOME) { $env:CODEX_HOME } else { Join-Path $env:USERPROFILE '.codex' }
$videoDirectorSkills = Join-Path $videoDirectorCodexRoot 'skills'
New-Item -ItemType Directory -Force $videoDirectorSkills | Out-Null
git clone --depth 1 --branch mod/change https://github.com/East-Jiao/codex-video-director.git (Join-Path $videoDirectorSkills 'video-director')
```

Open a new Codex chat and type `$video-director`. If your client discovers skills under `~/.agents/skills`, select that directory with `python scripts/install_skill.py --skills-dir ~/.agents/skills`. [Codex skill discovery](https://learn.chatgpt.com/docs/build-skills)

打开新的 Codex 对话，输入 `$video-director`。如果你的客户端从 `~/.agents/skills` 扫描用户技能，安装时可用 `python scripts/install_skill.py --skills-dir ~/.agents/skills` 指定该目录。 [Codex 技能发现路径](https://learn.chatgpt.com/docs/build-skills)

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

## Render an editable Video IR project / 渲染可编辑的 Video IR 工程

Before production, run `python -B scripts/video_director.py doctor --backend ffmpeg` for an FFmpeg project. It checks the current Python validation dependencies and the required renderer. Add `--smoke-test work` to verify a short render. Browser smoke tests use the installed executable specified by `VIDEO_DIRECTOR_BROWSER`. [Environment and sandbox guide](references/environment.md)

只用 FFmpeg 的项目可先运行 `python -B scripts/video_director.py doctor --backend ffmpeg`。它检查当前 Python 的校验依赖及所需后端。加 `--smoke-test work` 可验证能否实际渲染。浏览器后端试渲染会使用 `VIDEO_DIRECTOR_BROWSER` 指定的本机程序。 [环境与沙箱指南](references/environment.md)

The project JSON holds creative beats, scenes, timing, animation, assets and the render graph. The CLI validates those decisions, renders the picture, aligns audio by sample and checks the exported file. Keep the project JSON, registered media and any native shot projects together when delivering editable sources.

项目 JSON 记录分镜、场景、时间线、动画、素材和渲染图。命令行校验状态、渲染画面、按采样对齐声音并检测导出。交付可编辑工程时，保留项目 JSON、登记的素材与镜头原生工程。

Run these commands at the repository root with Python 3.10+ and FFmpeg/ffprobe 8+. [Required codecs and filters](references/toolchains/ffmpeg.md)

在仓库根目录运行以下命令。需要 Python 3.10+、FFmpeg 和 ffprobe 8+。 [所需编码器与滤镜](references/toolchains/ffmpeg.md)

```sh
python -m pip install -r requirements.txt
python scripts/video_director.py validate examples/ir-study/project.json
python scripts/video_director.py plan examples/ir-study/project.json --output work/ir-plan.json
python scripts/video_director.py preview examples/ir-study/project.json work/ir-preview --frames 20 29
python scripts/video_director.py render examples/ir-study/project.json work/ir-export
python scripts/video_director.py qa examples/ir-study/project.json work/ir-export/final.mp4 --review-dir work/ir-review
```

The renderer publishes `final.mp4`, `plan.json` and `qa.json` in a new output folder, alongside shot artifacts. Open `work/ir-review/index.html` to review the decoded cut boundaries and midpoints. The sample index links exact frames to storyboard, clip and scene IDs. Play the final video at normal speed to review movement and sound.

渲染目录提供 `final.mp4`、`plan.json`、`qa.json` 及镜头产物。打开 `work/ir-review/index.html` 查看切点前后与镜头中间的实际成片帧。索引将帧与分镜、剪辑和场景 ID 对齐。运动和声音需要按正常速度审看。

The preview command writes `preview.mp4`. It accepts a zero-based frame range with an exclusive end, or `--clip blue-cut` to render a single cut. Choose a new output directory on each run.

预览命令输出 `preview.mp4`。可以指定从零起算的帧区间，结束帧不包含在内，也可以用 `--clip blue-cut` 预览单个剪辑。每次运行使用新输出目录。

To render the example that combines Remotion, Three.js and Blender, install Node.js, run `npm ci --prefix templates` and use Blender 4.5 LTS on PATH. See the [Remotion](references/toolchains/remotion.md) and [Blender](references/toolchains/blender.md) guides for executable overrides.

多后端示例依次使用 Remotion、Three.js 和 Blender。安装 Node.js 后运行 `npm ci --prefix templates`，并把 Blender 4.5 LTS 加入 PATH。也可在 [Remotion](references/toolchains/remotion.md) 与 [Blender](references/toolchains/blender.md) 指南中查看如何指定程序路径。

```sh
python scripts/video_director.py render examples/renderer-study/project.json work/renderer-study
python -m unittest discover -s tests -v
node --test tests/test_animation.mjs
```

The built-in IR supports one picture track with hard cuts, sample-aligned audio clips, simple 2D and 3D scenes, and a basic grade. Build custom shaders, simulations and compositing in native projects, and register their rendered shots in the IR. See the [IR contract](references/video-ir.md) and [production evaluations](evaluations/production-cases.md).

内置 IR 支持单视频轨硬切、采样级音频片段、基础二维和三维场景，以及简单调色。自定义 Shader、模拟和合成在原生工程制作，渲染后的镜头登记回 IR。具体约定见 [IR 指南](references/video-ir.md) 与 [流程验收用例](evaluations/production-cases.md)。

## Project contents / 项目文件

- [`SKILL.md`](SKILL.md) — The Skill's instructions / Skill 的指令
- [`references/`](references/) — Guides for making, reviewing, and delivering videos / 视频制作、检查和交付指南
- [`schemas/`](schemas/) — Draft 2020-12 schemas for the Video IR / Video IR 模式
- [`scripts/video_director.py`](scripts/video_director.py) — Validate, compile, preview, render, probe and review / 校验、编译、预览、渲染、探测与验收入口
- [`templates/`](templates/) — Remotion, Three.js and Blender adapters / 渲染适配模板
- [`examples/line-study/`](examples/line-study/) — The example video project / 示例视频工程
- [`scripts/study_frames.py`](scripts/study_frames.py) — Creates the timestamped frame page / 生成带时间点的画面预览页
- [`scripts/archive_skillry.py`](scripts/archive_skillry.py) — Reference-library utility / 参考资料库工具

## License / 许可证

The original text and code in this repository are provided under the [MIT License](LICENSE). Third-party software, fonts, source videos, prompts, and trademarks remain subject to their owners' terms. See [Remotion's license information](https://www.remotion.dev/license) for its applicable terms.

本仓库中的原创文本和代码依据 [MIT 许可证](LICENSE) 发布。第三方软件、字体、原始视频、提示词和商标仍受各自权利人的条款约束。Remotion 的相关条款请参阅[官方许可说明](https://www.remotion.dev/license)。
