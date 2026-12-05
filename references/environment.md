# 制作前的环境与沙箱检查

在计划探测、渲染或导出时，先确认命令实际在哪台机器或哪个远程工作区运行。Skill 提供工作流程，MCP 提供宿主已连接的工具入口。FFmpeg 和 Blender 是可执行程序，Remotion 和 Three.js 是项目的 Node.js 依赖。使用本仓库 CLI 时直接检查这些本地依赖。若计划用 MCP 完成某一步，检查当前会话有无该工具，以及它能否访问相关素材和输出目录。

## 只读探测

从技能目录运行 `doctor`。它会检查 FFmpeg/ffprobe 版本和本仓库使用的编码、缩放能力，读取模板所锁定的 Remotion 与 Three.js 包版本，以及运行 Blender 的版本命令。探测期间只读取文件和执行版本或能力查询。

```sh
python -B scripts/video_director.py doctor
python -B scripts/video_director.py doctor --backend ffmpeg
python -B scripts/video_director.py doctor --backend remotion --backend blender
```

省略 `--backend` 时，四项都计入检查结果。加参数后仍报告四项，只将本次所需项计入通过条件。FFmpeg 负责最终组装。内置 Remotion 和 Three.js 共用模板依赖，两者一起检查。已有独立工程时，在该工程目录检查其实际包版本和入口，按原有锁文件处理依赖。没有可用的 Python 时，可分别只读运行 `ffmpeg -version`、`ffprobe -version`、`node --version`、`npm --version` 和 `blender --version`，并查看项目已安装的包版本。

`available` 表示探测通过。浏览器启动、WebGL2、字体和图形设备需要用对应后端实际渲染一个代表段来确认。若已有 `VIDEO_DIRECTOR_BROWSER`，检查指向的可执行文件。若用 Remotion 管理浏览器，确认配套浏览器可用或将首次下载纳入安装授权。 [Remotion 浏览器说明](https://www.remotion.dev/docs/cli/browser)

## 缺失时如何处理

把缺失和版本不兼容的工具一起列在首轮沟通中，注明是否影响当次交付。对 FFmpeg、Remotion、Three.js 及缺失的配套运行时，说明准备访问的来源、写入位置及是否涉及系统安装或浏览器下载，然后征求用户许可。对可选工具也说明缺失，用户可选择以后再补装。已授权的相同安装范围继续执行即可。可以先使用可用环境完成独立工作。

| 工具 | 用户同意后的路线 |
| --- | --- |
| FFmpeg 和 ffprobe | 使用 [FFmpeg 官方下载页](https://ffmpeg.org/download.html)列出的对应系统发行源。能用便携版时优先放到工作区并临时加入本次进程的 PATH。需要包管理器、管理员权限或持久 PATH 改动时，先说明具体影响。 |
| Remotion 和 Three.js | 按 [锁文件](../templates/package-lock.json)运行 `npm ci --prefix templates`，Windows 可用 `npm.cmd`。已有 `node_modules` 时告知 `npm ci` 会重建该目录。依赖缺失时同时检查 Node.js 和 npm。浏览器优先复用现有程序，配套下载另计入明确的授权范围。 [npm ci 行为](https://docs.npmjs.com/cli/commands/npm-ci) |
| Blender | 请用户从[官网下载](https://www.blender.org/download/)并安装 Blender 4.5 LTS，或提供已经安装的可执行文件路径。优先从 PATH 查找，或在本次进程设置 `VIDEO_DIRECTOR_BLENDER`。如果此片需要 Blender 而当前不可用，和用户确认是否等安装完成，或改用现有后端。 |

授权后重新运行 `doctor`，并验证实际渲染。工具检查阶段避开可能隐式下载的 `npx --yes`、包管理器安装命令或首次自动下载浏览器的渲染。

## 如何向用户交代沙箱

用日常语言说明助手在哪个环境工作，能读取哪些相关文件，能把结果写到哪里，首次下载或启动渲染器需要什么权限。依据当前会话的权限信息和探测结果填写。对不清楚的权限说明尚未核实。仅当任务受影响时，让用户选择把素材放进可读位置、改用可写的输出目录，或审批一条具体操作。 [Codex 权限与安全](https://learn.chatgpt.com/docs/agent-approvals-security)

例如，本地 Windows 工作区可读素材并可写入项目内 `work/`，外网下载受限。若缺少 Node.js 依赖，可以询问“能否让我从 npm 下载锁定的 Remotion 和 Three.js，并写到项目的 `templates/node_modules/`？如果宿主需要审批，我会在发起该安装命令时提交。” 若 Blender 也未找到，另外请用户提供其安装路径。

用户同意安装后仍遵循宿主的实际审批。遇到目录、网络或浏览器本机通信被限制时，先看是否有同等的工作区路径或已安装工具。确实需要额外权限时，只申请对应命令、目标路径或网络用途。若宿主拒绝，说明受阻的动作并继续已获授权的部分。保持宿主当前的沙箱和权限配置。
