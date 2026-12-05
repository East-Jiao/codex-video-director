# FFmpeg 与音视频对齐

使用支持 `scale=...:reset_sar=1` 和从文件载入滤镜的 FFmpeg 8 或更新版本。安装同一套 FFmpeg 和 ffprobe，查看 `ffmpeg -filters` 和 `ffmpeg -encoders`。本流程需要 FFV1、libx264、AAC、PCM 及常用缩放和音频滤镜。

```sh
python scripts/video_director.py probe path/to/source.mp4
python scripts/video_director.py render path/to/project.json work/export
python scripts/video_director.py qa path/to/project.json work/export/final.mp4 --review-dir work/review
```

素材视频按项目帧率重采样、裁切、按比例缩放和补边，封面图流会被忽略。静态图保持剪辑指定时长。音频以对应源流的首个解码样本为基准，按 48 kHz 样本裁切、延迟、增益、淡入淡出并混合。用相同的动作瞬态验证音画对齐，有意错开的声音写入音频剪辑的起始帧。混合的浮点 WAV 便于检查音量或重新混音。

最后组装 FFV1 中间片，应用可选的简单调色并编码 SDR H.264/yuv420p MP4，有声音时写 AAC 双声道。技术报告核对流、帧时间戳、帧数、尺寸、片长与完整解码。混音响度、峰值、具体发布规范及可读性用成片另审。 [FFmpeg 滤镜](https://ffmpeg.org/ffmpeg-filters.html)
