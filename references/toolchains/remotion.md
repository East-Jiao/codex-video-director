# Remotion

图文、字幕和可重复的二维时间线适合用 React 构建。模板在 [templates/remotion](../../templates/remotion/index.jsx)，从 IR 读取文字、矩形、位置、透明度和关键帧。用 `useCurrentFrame() + sourceInFrame` 计算镜头局部帧。模板文字使用浏览器系统无衬线字体，要求精确字体或复杂字幕排版时在原生工程固定字体文件并逐帧验证布局。

在库根目录运行 `npm ci --prefix templates`。混合渲染从项目的 `render` 命令进入。如果已经有本机 Chromium 或 Chrome，可设置 `VIDEO_DIRECTOR_BROWSER` 为可执行文件绝对路径。也可由 Remotion 管理浏览器。

用渲染目录中的镜头参数打开 Studio 修改源项目时，保存对应的 `project.json`，重新编译并渲染。

```sh
npm --prefix templates run studio -- --props=absolute/path/to/props.json
```

优先验证代表帧、最长文字和屏幕缩放。使用 `renderFrames` 输出逐帧图像，由 FFmpeg 保留项目的有理数帧率并组装。 [Remotion 离线帧接口](https://www.remotion.dev/docs/renderer/render-frames)
