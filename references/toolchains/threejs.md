# Three.js

适合空间关系、几何解释和程序化动画。模板在 [templates/threejs](../../templates/threejs/Scene.jsx)。基础场景包含透视相机、点光、环境辅光、立方体和球。渲染使用 WebGL2 和 Remotion 浏览器帧采样，CLI 使用软件图形模式，便于在无需独立 GPU 的环境下验证。需要支持 WebGL2 的浏览器及相应系统库。

固定相机、帧号、模型姿态与输出尺寸。预览交互和离线采样分别检查。新 Shader 先用诊断输出验证 UV 和法线，再检查 sRGB 与线性处理。碰到光照差异时，使用相同镜头位置、灰卡和灯位比较，再标定强度。复杂材质、环境贴图与自定义通道由原生工程管理。 [WebGLRenderer](https://threejs.org/docs/pages/WebGLRenderer.html) · [色彩管理](https://threejs.org/manual/pages/color-management.html)
