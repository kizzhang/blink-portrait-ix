# BLINK　/　Film edit　·　剪辑与重渲

[Film](https://github.com/kizzhang/blink-portrait-ix/releases/download/v1.2.0/BLINK_IX_2_X.mp4) · [Clean master](https://github.com/kizzhang/blink-portrait-ix/releases/download/v1.2.0/BLINK_IX_2_clean.mp4) · [Shot notes](prompts/direction.md) · [Timeline JSON](project.json) · [Portrait](../Retinol-CG9/README.md)

![The film in 32 frames, from the first catchlight to the end credit](reviews/timeline.jpg)

## Re-cut from the finished frames　/　使用成片帧重剪

Run `python get_project.py --edit-only` from the [repository](https://github.com/kizzhang/blink-portrait-ix/tree/v1.2.0). The full download also works. Change into `BLINK-IX.2/Retinol-X`. The commands below overwrite the two output movies. Make a copy first if you want to keep the originals.

在仓库根目录执行下载命令，进入还原出的 `BLINK-IX.2/Retinol-X`。仅重剪需要 Python、NumPy、OpenCV、skia-python、FFmpeg 和 FFprobe。片尾使用 Windows 的 Baskerville 和 Century Gothic Bold。其他系统可在 [cut.py](src/cut.py) 中替换字体目录及文件名。

```sh
python -m pip install numpy opencv-python skia-python
python src/cut.py test
python src/cut.py
python src/qa.py
```

The first test writes `reviews/title.jpg`. The edit then produces the credited film and the clean master in `delivery/`. Both use the same stereo mix. To change the end card, edit the two text calls in `title()` in [cut.py](src/cut.py). To change the mix, replace `audio/mix.wav` with a 12-second, 48 kHz stereo file. The original [score generator](audio/score.py) also needs SciPy, SoundFile and pyloudnorm.

先检查片尾预览，再导出带署名与无字两个版本。声音分轨在 `audio/music.wav` 和 `audio/sfx.wav`，原始混音在 `audio/mix.wav`。运行 [qa.py](src/qa.py) 会逐帧解码、检查声画时长并输出[检测结果](reviews/qa.json)。

## Timeline　/　时间线

Frame numbers start at zero and the ends below are inclusive. The closing sequence uses the portrait scene’s own frame numbers.

| Time | Edit frames | Picture | Files |
| --- | --- | --- | --- |
| 0–1.5 s | 000–035 | First blink · 第一次眨眼 | `plates/f000.png` … `f035.png` |
| 1.5–4.5 s | 036–107 | Clay and gold · 灰模与金线 | `plates/f036.png` … `f107.png` |
| 4.5–6 s | 108–143 | Iris fibres · 虹膜纤维 | `plates/f108.png` … `f143.png` |
| 6–9 s | 144–215 | Profile and second blink · 侧面、眨眼与拉远 | `plates/f144.png` … `f215.png` |
| 9–12 s | 216–287 | Portrait · 双眼与片尾 | `../Retinol-CG9/optics/cg_0059.png` … `cg_0130.png` |

The gold grid is a shader driven by surface coordinates. The iris insert uses a separate fibre model. [scene.py](src/scene.py) maps both blinks to frame 32 of the same portrait rig, at edit frames 36 and 180.

## Render from Blender　/　从场景重渲

Start from a full download. Use the [portrait guide](../Retinol-CG9/README.md) first if changing the last 72 frames. The supplied render scripts target Blender 4.5 LTS with NVIDIA OptiX. The temporal pass requires OpenCV inside Blender Python. Its command accepts `modules "path/to/site-packages"` after `215`.

使用完整下载版，在 `Retinol-X` 下运行。第 108 至 143 帧由 [stroma.py](src/stroma.py) 独立生成。参数 `save` 会覆盖 `edit/Stroma.blend`，请保留自己的修改。皮肤镜头的部分帧经过运动补偿降噪，眼睑快速运动的区段保留原始采样。

```sh
blender -b --factory-startup ../Retinol-CG9/Portrait_IX_2.blend -P src/scene.py -- 0 107
blender -b --factory-startup -P src/stroma.py -- movie save
blender -b --factory-startup ../Retinol-CG9/Portrait_IX_2.blend -P src/scene.py -- 144 215
blender -b --factory-startup -P src/steady.py -- 0 215
blender -b --factory-startup -P src/grade.py -- 0 215
blender -b --factory-startup ../Retinol-CG9/Portrait_IX_2.blend -P src/scene.py -- poster
blender -b --factory-startup -P src/cover.py
python src/cut.py
python src/qa.py
```

Use [project.py](src/project.py) to regenerate the timeline index. [pack.py](src/pack.py) bundles the scripts, sound, iris and documentation in an extracted project. The portrait, film frames and review kit are distributed separately.
