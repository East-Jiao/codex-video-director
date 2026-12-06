# 导出与验收

## 按 Video IR 验收

运行 [脚本](../scripts/video_director.py) 的 `qa project.json final.mp4 --review-dir work/review`。技术报告检测视频帧时间戳、流、尺寸、帧数、编解码、时长和完整解码。抽帧页显示每个剪辑的首帧、中帧和末帧，`samples.json` 绑定项目帧、分镜、剪辑及场景或素材。脚本将视觉审看标为待审，持续运动、字读速、唇音同步及混音明晰度需要看与听。

把问题写成有帧号或帧区间、稳定 ID、观察证据、期望及修正层的记录，例如“项目帧 48–52，`label-cut`，标注被雾遮住，按分镜要求保持可读，把雾遮罩在 Blender 合成工程调整后重新替换镜头素材”。时序和素材引用回写 IR，Shader、模拟和原生合成修改源工程。用 `preview project.json work/recheck --frames 46 55` 复看区间及附近剪点，再检查完整导出。预览 `qa.json` 的 `projectFrame` 可对回原始项目帧。

## 播放与交付

按用途确定封装、编码、帧率、色彩和声音目标。常规网络预览可以用 H.264 / MP4、yuv420p，有声时加 AAC。用户要求透明通道、HDR、高质量中间片或竖屏时，以对应目标单独导出检查。平移、快字幕和高光渐变最容易暴露压缩问题。

**技术检查。** 用输出文件本身核对时长、流、尺寸、帧数和音轨。解释探测结果时区分容器时长、视频流时长、平均帧率与标称帧率。对可变帧率按时间戳剪辑。有声轨不等于有人声，有视频帧也不等于画面有运动。

```shell
ffprobe -v error -count_frames -show_entries stream=index,codec_type,codec_name,width,height,pix_fmt,avg_frame_rate,nb_read_frames,sample_rate,channels,duration:format=duration -of json final.mp4
ffmpeg -v error -i final.mp4 -map 0:v:0 -f null -
```

**看与听。** 在目标屏幕或等比例窗口按正常速度看一次。检查第一帧和末帧、最密的标签、最暗的画面、转场两端和音画同步。字幕有无裁切、声量是否突跳、主物件是否被效果遮住？循环片连放两遍检查接缝。响度有规范时按实际发布渠道测量；保持可懂度、峰值余量与节目动态。只有抽帧或只有电平检查时，按实际完成的验证写交付说明。

**交付。** 根据用户要求给出可播放文件、可重建的工程及必要素材引用。把可调的文案、时间和配色留在明确入口。交付说明写出分辨率、时长、有无声音、产物位置及会影响使用的限制。公开源码前核查外部素材授权，录屏、参考提示词、私人项目文件和 API 配置留在各自工作目录。
