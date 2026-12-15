# Portrait IX.2　/　人物场景

[Open the scene · 人物模型](https://github.com/kizzhang/blink-portrait-ix/releases/download/v1.2.0/Portrait_IX_2.blend) · [4K still · 静帧](https://github.com/kizzhang/blink-portrait-ix/releases/download/v1.2.0/Portrait_IX_2_UHD.png) · [Review kit · 审片包](https://github.com/kizzhang/blink-portrait-ix/releases/download/v1.2.0/BLINK_Review.zip) · [Edit guide · 重剪](../Retinol-X/README.md)

## Inspect a blink

Open `Portrait_IX_2.blend` in Blender 4.5 LTS. The six maps are packed. In camera view, scrub the **scene** from frame 27 to 45. The finished film uses a different time mapping for each shot.

| Scene frame | What to inspect | 在 Blender 中观察 |
| --- | --- | --- |
| 1 | Resting pose and the transition into the sclera | 睁眼时泪阜与眼白的交界 |
| 30 | The upper lid follows the cornea | 上眼睑沿角膜弧面下落 |
| 32 | The two margins meet | 上下睑缘闭合 |
| 35 | The upper lid lifts before the lower lid settles | 上睑先抬起，下睑逐渐回位 |
| 45 | The highlight on the lower tear line | 复睁后下方泪线的反光 |

The scene retains its 360-frame timeline. The six-second portrait uses frames 1–144. The film ends with the 72 composited portrait frames numbered 59–130.

### Inside the scene

- [Inner corners](src/canthus.py) · Each `Caruncle` mesh uses a 178 × 87 grid. The edge follows a local fit to the globe. `Fornix` fades the edge, `Mucosa` carries the colour and `Tear return` weights the view-dependent highlight.
- [Lids and lashes](src/lid_motion.py) · The lid slides slightly towards the nose. Lash shafts inherit the motion at the root. The `Meniscus | relaxation` shape key adjusts the cross-section of the lower tear line as the eye reopens.
- [Material and rig](src/refine.py) · The saved scene already includes the changes. The builder takes the **original IX scene** as input. To reconstruct it, extract [the original portrait](https://github.com/kizzhang/blink-portrait-ix/releases/download/v1.0.0/BLINK_Portrait.zip) separately and run the builder in a fresh copy of this folder.

双眼的泪阜和薄褶分别贴合各自的眼睑与眼白。泪线形态键近似模拟眨眼后的曲率变化，高光还用材质节点辅助。这里的尺寸和强度为本片造型服务。实拍仅供观察，没有用作人脸贴图、背景或视频帧。

### Re-render the portrait　/　重新渲染

Use the restored `Retinol-CG9` directory. Work on a copy because the scripts replace outputs with matching names. Blender 4.5.15 LTS, an OptiX GPU and FFmpeg were used for the production render. The temporal pass needs an OpenCV build importable by Blender Python. You can append `modules "path/to/site-packages"` to the `steady.py` command.

在还原的 `Retinol-CG9` 目录运行以下命令。第一组输出 144 帧，保留眨眼附近的眼部细节，供宣传片的最后一段使用。第二组直接合成 Cycles 原始帧，可跳过跨帧降噪。第三组输出 4K 静帧和原生微距慢放。

```sh
blender -b --factory-startup Portrait_IX_2.blend -P src/render.py -- 1 144
blender -b --factory-startup -P src/steady.py -- 1 144
blender -b --factory-startup -P src/lens.py -- short
python src/encode.py optics

blender -b --factory-startup -P src/lens.py -- pure
python src/encode.py pure

blender -b --factory-startup Portrait_IX_2.blend -P src/still.py
blender -b --factory-startup -P src/lens.py -- hero
blender -b --factory-startup Portrait_IX_2.blend -P src/macro.py -- 0 71
python src/encode.py macro
```

[The macro](src/macro.py) renders a 1280 × 720 region of a 7680 × 4320 camera from frame 27 through 44.75. Each of its 72 frames is a fresh render at a quarter-frame interval. The [9-second comparison](src/compare.py) instead holds existing frames for four ticks in the middle section.

使用完整审片包可在这里运行 `python src/compare.py still` 和 `python src/compare.py`。缺少两版完整的前 60 帧 PNG 时，脚本读取两版 MP4。原对照片使用无损序列。重建排版还需 Windows 字体、NumPy、OpenCV、skia-python 与 FFmpeg。

## Visual references　/　观察依据

| Source | What informed the shot |
| --- | --- |
| [Live-action blink](https://www.pexels.com/video/close-up-video-of-a-woman-opening-and-closing-her-eyes-5336777/) · [Macro photography](https://www.pexels.com/photo/brown-eye-in-close-up-photography-5537110/) | Eye shape, lid overlap and reflected light · 内眼角形态与高光 |
| [Epic Digital Humans](https://dev.epicgames.com/documentation/en-us/unreal-engine/digital-humans?application_version=4.27) · [NVIDIA Claire](https://docs.omniverse.nvidia.com/workflows/latest/rtx_rt-dh-setup.html#eyes-caruncle-material) | Separate tissue, tear line and transition surfaces · 泪阜、睑缘和眼白之间的过渡 |
| [Disney Research, Modeling and Animating Eye Blinks](https://la.disneyresearch.com/wp-content/uploads/Modeling-and-Animating-Eye-Blinks-Paper.pdf) | Horizontal and vertical lid movement · 上下睑的多方向运动 |
| [Johnson & Murphy, Temporal changes in the tear menisci following a blink](https://pubmed.ncbi.nlm.nih.gov/16643896/) | The changing profile of the lower tear line · 复睁后下泪河的截面变化 |
