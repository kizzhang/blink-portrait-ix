> GitHub edition · [Download the project files and finished films](https://github.com/kizzhang/blink-portrait-ix/releases/tag/v1.0.0). Extract all ten ZIPs into one directory. The two optional MP4 files belong in Retinol-X/delivery.
>
> GitHub 发布包按模块拆分。将 10 个 ZIP 解压到同一目录，两个视频另下载到 Retinol-X/delivery 即可还原完整交付结构。

# BLINK / Portrait IX

12 秒的 X 横版作品展示。第九版眼球、睫毛、皮肤、鬓发和动画由 Blender Cycles 渲染。片中没有真人照片或 AI 生成画面，也没有护肤功效宣称。

- [发布版](https://github.com/kizzhang/blink-portrait-ix/releases/download/v1.0.0/BLINK_X.mp4) 含英文片尾、原创器乐和拟音。
- [无字版](https://github.com/kizzhang/blink-portrait-ix/releases/download/v1.0.0/BLINK_clean.mp4) 保留声音，以便自行署名。
- [封面](https://github.com/kizzhang/blink-portrait-ix/releases/download/v1.0.0/BLINK_cover.jpg) 将同一次曝光构图下的两种材质对齐。
- [分镜](prompts/direction.md) 与 [时间线清单](project.json) 记录各段用途和帧号。
- [剪辑脚本](src/cut.py) 负责按帧组接、片尾排版及最终编码。
- [声音文件](https://github.com/kizzhang/blink-portrait-ix/releases/download/v1.0.0/BLINK_Project.zip) 位于解压后的 `Retinol-X/audio` 目录。原创音乐、拟音和混音均为 48 kHz 立体声。[score.py](audio/score.py) 是音频合成源文件。

## 画面说明

金线使用自定义网格着色器沿模型网格参数分布，便于在手机上看清曲面转折。虹膜镜头单独建模，采用放大的立体纤维和移动灯光。这两段属于造型展示。片中没有录制 Blender 界面。镜头柔光、暗角和封面用 Blender 合成器制作。部分皮肤镜头在 Blender Python 内使用 OpenCV 作运动补偿降噪，未补帧。最终字幕用 Skia 排版，经 FFmpeg 编码。

## 修改与重建

制作包中 Retinol-X 是工作目录，Retinol-CG9 保留打包的第九版模型和最后 72 帧的合成结果。所有交付视频可直接播放。文件使用相对路径。建议在副本内改动，输出会覆盖同名文件。

改字或重剪只需编辑 `src/cut.py` 并运行 `python src/cut.py`。片尾使用本机 Windows 字体 Baskerville 和 Century Gothic Bold，其他机器可替换。需要 Python、NumPy、OpenCV、skia-python 和可调用的 FFmpeg。

完全重渲需要 Blender 4.5 LTS、支持 OptiX 的 NVIDIA GPU 和能由 Blender Python 导入的 NumPy 与 OpenCV。以下命令在 Retinol-X 根目录执行。若 OpenCV 不在 Blender 的模块搜索路径中，可在 steady.py 命令的 215 后面加入 modules 和兼容的 site-packages 位置。两个眼部镜头均从同一个打包模型重新加载。

```powershell
blender -b --factory-startup ../Retinol-CG9/Portrait_IX.blend -P src/scene.py -- 0 107
blender -b --factory-startup -P src/stroma.py -- movie save
blender -b --factory-startup ../Retinol-CG9/Portrait_IX.blend -P src/scene.py -- 144 215
blender -b --factory-startup -P src/steady.py -- 0 215
blender -b --factory-startup -P src/grade.py -- 0 215
blender -b --factory-startup ../Retinol-CG9/Portrait_IX.blend -P src/scene.py -- poster
blender -b --factory-startup -P src/cover.py
python src/cut.py
python src/qa.py
```

最后 72 帧衔接第九版原工程的第 59 至第 130 帧。若需重渲这部分，在解压后的 `Retinol-CG9` 目录执行以下命令。这里重建 144 帧，让降噪程序能读取镜头前后的相邻帧。完成后回到 `Retinol-X` 运行 `python src/cut.py`。

```powershell
blender -b --factory-startup Portrait_IX.blend -P src/render.py -- 1 144
blender -b --factory-startup -P src/steady.py -- 1 144
blender -b --factory-startup -P src/lens.py -- short
```
