# Blender

复杂建模、材质、光线追踪、模拟和合成适合 Blender。内置适配器使用 Blender 4.5 LTS 的相机、关键帧和 Cycles。把 `blender` 加入 PATH，或将 `VIDEO_DIRECTOR_BLENDER` 设置为可执行文件绝对路径。调用方式可参照 [适配器](../../scripts/rendering/backends.py)。

适配器将 IR 的 Y-up 坐标转换为 Blender Z-up，镜头本地帧 `0` 在 Blender 对应帧 `1`。保存原生 `scene.blend` 和 PNG 序列。打开生成的工程即可检查关键帧、灯、材质和机位。基本模板面向快速验证。正式制作时按需提高采样、设计灯光和材质，再决定原生中间格式和输出变换。跨后端比较优先核对构图与动画，相同材质和灯参数需要实测光照响应。

需要复杂的原生功能时，把自己管理的 .blend、外部纹理和模拟缓存一起交付。将导出的镜头加入 `assets`，用 `sourceInFrame` 指定源入点。 [Blender 4.5 命令行参数](https://docs.blender.org/manual/en/4.5/advanced/command_line/arguments.html)
