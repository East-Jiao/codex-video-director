# 工具选型与最短验证路径

Skill 提供做事方法，MCP 让 agent 调用已连接的工具，CLI、渲染器或服务实际执行工作。查看 Skill 文件、看到 MCP 配置和导出第一段 MP4 是三种不同的验证。先检查工程已有依赖，按要交付的镜头选择工具。

| 任务 | 适用工具 | 使用前确认 |
| --- | --- | --- |
| 剪辑、拼接、代理、抽帧、响度、烧录字幕 | FFmpeg、ffprobe，或社区 ffmpeg-skill MCP | 两个程序均能运行，构建含项目所需编码器和滤镜 |
| 可编辑的图文、字幕、品牌动效 | Remotion、React、Remotion Studio | CLI、核心包和 renderer 同版本，配套浏览器能真正渲染 |
| 科学可视化、程序化几何与材质 | Three.js，按需求使用 WebGPU、TSL 或其他渲染后端 | 检查目标浏览器的实际输出、相机和光照；交互预览与离线渲染分别测试 |
| 旁白与转写 | OpenAI speech、transcribe；本地可选 faster-whisper、WhisperX | 云服务的授权、网络和所需密钥，本地模型的空间及首次下载。说话人区分另需相应模型支持 |
| 补视觉素材、复杂镜头或专业调色 | imagegen、ComfyUI、Blender、DaVinci Resolve，或用户已有生成视频服务 | 对应模型、GPU、桌面应用、连接器或账户可用性；有软件时也可走脚本或桌面操作 |

## 配置顺序

先按[环境与沙箱检查](environment.md)核对可用工具并确认安装范围。下面的安装、浏览器下载和 MCP 注册都在获得对应许可后执行。

- 在干净终端先运行 `ffmpeg -version`、`ffprobe -version`、`node --version`、`npm --version` 和 `python --version` 中这次要用的项。Windows 上 `py` 启动器与 `python` 可能指向不同环境。
- FFmpeg 缺失时可以用 Windows 的 `winget install --id Gyan.FFmpeg -e`、macOS 的 `brew install ffmpeg`、或 Linux 发行版的 ffmpeg 软件包。将**同时包含两个可执行文件的目录**加入用户 PATH，保留原有条目。重新打开终端及宿主应用，按名称分别运行两个版本命令。WinGet 包登记成功后仍需确认实际可执行文件的位置。
- 可从 Remotion 官方技能仓库选择 `remotion-create`、`remotion-best-practices`、`remotion-markup`、`remotion-multimedia`、`remotion-captions`、`remotion-render`、`remotion-studio`、`remotion-elements`、`remotion-interactivity`。用 Codex 的 skill-installer 安装时，先核对仓库路径；一次传多个目录时放在同一个 `--path` 参数之后，再查看每个安装目录。旁白与转写可从 OpenAI 技能库按名称安装。[Remotion Skills](https://github.com/remotion-dev/skills) · [OpenAI Skills](https://github.com/openai/skills)
- FFmpeg 的本地 CLI 已能执行大部分后期任务。用户确认需要额外的 MCP 时，可在运行 Codex CLI 的终端使用 `codex mcp add ffmpeg_skill -- npx --yes ffmpeg-skill@4.40.6 mcp`。Windows 若宿主找不到 npm 启动脚本，可改用实际可运行的 `npx.cmd` 路径。该命令配置的启动方式可能在首次调用时下载包。配置后验证工具是否出现在会话中，再用实际素材或测试片探测一次。[社区项目](https://github.com/kajisho5/ffmpeg-skill) · [Codex MCP](https://developers.openai.com/codex/mcp/)

## Remotion 的工程入口

在项目目录安装 React、React DOM、remotion、@remotion/cli、@remotion/renderer，用精确版本及项目锁文件管理依赖；随包示例给出一组经试片检查的直接依赖版本。Windows 的 PowerShell 环境有需要时可直接用 `npm.cmd`、`npx.cmd`。

1. 创建一个用 `registerRoot` 注册的入口，在 `Composition` 上定义 ID、分辨率、帧率和总帧数。以 `useCurrentFrame()` 驱动动画。将外部素材加入项目时检查最终渲染能否解析路径。
2. 用项目内 CLI 的 `studio` 预览，通过 `compositions` 检查入口和 ID。对最难段先渲染数帧或数秒，确认字体、透明度、着色器和合成效果。
3. 明确指定入口、ID、输出路径。示例的 `npm run render` 调用本地版本并标记为测试渲染；正式项目按用途设置渲染与许可选项。首次下载配套浏览器后用真实输出片验证。[渲染文档](https://www.remotion.dev/docs/cli/render)
