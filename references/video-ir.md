# Video IR 1.0

`project.json` 是项目状态的编辑入口。分镜记录创意，时间线定义剪辑，场景与关键帧定义可执行镜头，渲染图描述确定性的输出顺序。可从 [最小示例](../examples/ir-study/project.json) 或 [多渲染器示例](../examples/renderer-study/project.json) 起步。

| 模块 | 数据和引用 |
|---|---|
| `storyboard` | 分镜 ID、意图、动作、可选构图与声音，及可观察的 `acceptance`。以 `clipId` 找到实际剪辑区间。 |
| `scenes` | 后端、场景总帧数、背景与根级节点列表。2D 节点的绘制顺序为数组顺序，3D 节点处于世界空间。 |
| `timeline` | 连续排布的视频轨和可重叠的音频剪辑。视频片段引用场景或素材，音频片段引用音频或含音轨的视频。源视频的音轨通过音频剪辑显式加入。 |
| `animations` | 场景 ID、节点 ID、属性和有序关键帧。每个节点属性对应一条轨。 |
| `assets` | 稳定 ID、素材类型、项目相对路径和可选署名。路径以项目 JSON 所在目录为根。 |
| `render` | `video` 和可选 `audio` 输入、任意串联的 `grade` 与一个 `encode` 出口。验证会检查输入类型、循环和不可达节点。 |

## 时间与空间

- `timebase.numerator / timebase.denominator` 是帧率，例如 `24000 / 1001`。所有 `*Frame` 和 `*Frames` 字段使用项目帧单位。帧号从零开始，区间左闭右开。视频必须从帧 0 连续铺满 `durationFrames`。
- `startFrame` 是项目时间，`sourceInFrame` 是素材或场景的局部时间。对于 VFR 源素材，FFmpeg 先按时间戳重采样到项目帧率，再按素材入点裁切。音轨的偏移从该流的首个解码样本计算。取同一实拍文件的音画时，用可见动作和可听瞬态校准各自的源流起点。
- 混音内部使用 48 kHz 双声道 PCM。项目时间端点单独换算到样本，四舍六入、恰好一半时取偶数。音频可叠加，按 `gainDb` 加权，`fadeInFrames`、`fadeOutFrames` 定义线性淡入淡出。混音保留指定增益，发布前复核峰值、响度与明晰度。
- 2D 单位为像素，原点为左上，X 向右、Y 向下。3D 使用右手坐标、Y 向上，长度按米解释。相机局部前向为 −Z，`fovY` 用度，`rotationY` 用弧度。Blender 映射使用 `(x, -z, y)`。颜色用 sRGB 十六进制值。
- 基础视频只有硬切。可将复杂叠加、转场、3D 模型、模拟、Shader 和后期特效在原生工程中烘焙后登记为镜头素材，同时交付源工程以保留细节可编辑性。

## 版本与校验

`schemaVersion` 为 `"1.0"`。`$id` 是仓库内模式的稳定标识，CLI 离线解析全部 `$ref`。JSON Schema Draft 2020-12 检查字段形状和类型，Python 另外检查 IDs、引用、时间与资产路径。升级格式时保留旧文件，先明确字段和计时转换，再写出并验证新副本。保留未变化的 ID，便于把验收结论和用户反馈对准同一个对象。 [JSON Schema 2020-12](https://json-schema.org/draft/2020-12)

```sh
python -m pip install -r requirements.txt
python scripts/video_director.py validate path/to/project.json
python scripts/video_director.py plan path/to/project.json --output work/plan.json
```

`--structure-only` 适用于规划阶段素材尚未入库的情况。执行渲染时必须有可读取文件和符合轨道要求的流。校验输出提供 `code`、JSON Pointer `path` 和可用的 ID 或帧号。由 `plan.json` 查执行顺序，由 `project.json` 调整状态。

## 局部预览

```sh
python scripts/video_director.py preview examples/ir-study/project.json work/one-cut --clip blue-cut
python scripts/video_director.py preview examples/ir-study/project.json work/cut-boundary --frames 20 29
```

`--clip` 使用视频剪辑 ID，`--frames START END` 使用项目帧号，包含起始帧、排除结束帧。每次使用新输出目录。预览只渲染选中的画面和相交音轨，保留源入点、动画、调色与音频淡入淡出。区间没有相交音轨时，`preview.mp4` 为无声。范围外的素材可以稍后入库。`qa.json` 中的 `frame` 是预览帧号，`projectFrame` 是原始项目帧号。正式交付使用 `render` 完整导出。
