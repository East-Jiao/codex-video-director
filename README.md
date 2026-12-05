# Codex Video Director

**Turn a creative brief, project assets, or a reference film into a directed, rendered, and reviewable video workflow with Codex.**

一个面向 OpenAI Codex 的视频导演 Skill：从项目素材和创作目标出发，规划镜头、制作试片、渲染并验收；也可以对照参考影片与提示词，提炼带时间点、可用于后续创作的观察。

> This is a workflow and instruction set for Codex—not model training, a model change, or an official Claude feature. Claude Opus / Fable examples are treated as creative references; results depend on your brief, assets, tools, and review.

## What it helps with

- **Brief to film:** Turn a rough idea and available assets into a visual concept, shot plan, representative test, and finished video.
- **Creative revisions:** Improve a specific issue in an existing video while preserving the moments and decisions that already work.
- **Reference-film study:** Compare a reference clip with its prompt, note what happens at a timecode, why it reads well, and when that technique may transfer.
- **A practical production workflow:** Choose tools for the job—Remotion for reproducible compositions and timelines, FFmpeg for media inspection and editing, or Three.js when spatial interaction is useful. Use only what the project needs.
- **Reviewable deliverables:** Work toward an exported video and editable project, checking representative frames, timing, legibility, and final output rather than stopping at a concept.

The Skill guides Codex's work; it does not guarantee a particular aesthetic or replace human creative review.

## Install

Clone the repository into Codex's personal skills directory. The folder name `video-director` matches the Skill name:

**macOS / Linux**

```shell
mkdir -p ~/.codex/skills
git clone https://github.com/JiaqiChen-tju/codex-video-director.git ~/.codex/skills/video-director
```

**Windows PowerShell**

```powershell
New-Item -ItemType Directory -Force "$env:USERPROFILE\.codex\skills" | Out-Null
git clone https://github.com/JiaqiChen-tju/codex-video-director.git "$env:USERPROFILE\.codex\skills\video-director"
```

Start a new Codex conversation and invoke it with `$video-director`. If your Codex setup uses a custom `CODEX_HOME`, put the `video-director` folder under that directory's `skills` folder instead.

## Try it

Ask Codex for a concrete task, for example:

> Use these three sample photos and measured spectra to make a 30-second landscape research film showing how the peak position changes. Keep the data units visible and deliver an MP4 plus an editable project.

> Study 00:06–00:10 in this reference clip alongside its prompt. Explain what makes the information easy to read, then save one timecoded observation that could inform a product demo.

> The movement at 00:12 works, but the label disappears too quickly. Keep the direction of motion and give viewers enough time to read before the next shot.

## Render the included example

The repository includes an original 3-second, silent geometric animation project at [`examples/line-study`](examples/line-study). To render its 960 × 540, 24 fps MP4, install Node.js and npm, then run:

```shell
cd examples/line-study
npm ci
npm run render
```

The output is `examples/line-study/out/line-study.mp4`. Run `npm run studio` in the same directory to preview and edit the composition. The example is source code, not a pre-rendered demo; rendering downloads the project dependencies and Remotion's browser components.

To create a timecoded frame index and media probe report for a rendered clip, install Python 3.10+ and FFmpeg/ffprobe, then run this from the repository root:

```shell
python scripts/study_frames.py examples/line-study/out/line-study.mp4 work/line-review --frames 8
```

Open `work/line-review/index.html` in a browser. On systems where the command is `python3`, use that instead.

## How it works

1. **Understand the brief and assets.** Identify the audience, strongest visual moment, available evidence, and delivery requirements.
2. **Direct the sequence.** Decide what viewers see first, what changes, and what they should understand or feel by the end.
3. **Choose a suitable implementation.** Use the project's existing setup where possible; add rendering tools only when they help.
4. **Test and review.** Make a representative frame or short sequence, check it at the target size and normal speed, then refine and render.
5. **Verify delivery.** Check the exported media and provide the editable project when requested.

For reference study, compare a specific moment with its prompt, record the timecode and visible effect, and note the conditions under which the technique may transfer. Reference material informs decisions; it does not override the current project's brief.

## Project contents

- [`SKILL.md`](SKILL.md) — Skill definition and task-routing workflow
- [`references/`](references/) — Direction, rendering, delivery, and reference-study guidance
- [`examples/line-study/`](examples/line-study/) — Original Remotion example project
- [`scripts/study_frames.py`](scripts/study_frames.py) — Frame sampling and media inspection helper
- [`scripts/archive_skillry.py`](scripts/archive_skillry.py) — Reference-library utility

## License

The original text and code in this repository are provided under the [MIT License](LICENSE). Third-party software, fonts, source films, prompts, and trademarks remain subject to their respective owners' terms. See [Remotion's license information](https://www.remotion.dev/license) for its applicable terms.
