# BLINK / Portrait IX.2

**十二秒，两次眨眼。** 第一次闭眼，皮肤切换成灰模。金线沿眼睑铺开，镜头推入虹膜纤维。第二次眨眼，画面从睫毛前退回双眼。

[**有声成片**][film] · [**人物模型**][portrait] · [完整工程](#还原完整工程) · [English](README.md)

[![眼睛闭合后露出灰模，金色网格扫过眼睑，镜头进入虹膜，最后回到双眼。](media/BLINK_preview.webp)][film]

*上方为静音预览。[署名版][film]与[无字版][clean]都保留了原创配乐和拟音。*

**Blender 4.5 LTS** · Cycles · 1080p · 24 fps

## 这一版，先看内眼角

留意眼睛刚睁开的几帧。闭眼时，下睑向鼻侧轻移。上睑抬起后，下方泪线逐渐恢复原来的弧度，亮点也跟着曲面变化。

[![内眼角慢放，可观察泪线、下睑和睫毛根部的运动。](media/Canthus_IX_2.webp)][macro]

[3 秒微距慢放][macro]由 **72 帧独立的 Cycles 渲染**组成，每隔四分之一帧采样一次。打开[人物场景][portrait]，在时间轴上拖动 **27–45 帧**。第 **32** 帧是上下眼睑刚好合拢的时刻。

IX.2 重新塑造了两侧泪阜与半月褶，让粉色组织更自然地过渡到眼白。睫毛随毛根一起转动。可查看[新旧版本同步对照][compare]或[下载 4K 静帧][still]。

<details>
<summary><strong>展开对比 IX.1 和 IX.2</strong> · 同一帧、同一机位，两侧内眼角放大</summary>

![左栏为 IX.1，右栏为 IX.2。每一栏下方分别放大了画面左右两侧的内眼角。](media/Corners_IX_2.jpg)

[离线审片包][review]支持 4K 滑动对比、逐帧查看、循环眨眼和中英文切换。完整解压后，打开 **Review.html**。按 **A** 在同一帧切换版本。

</details>

## 按用途下载

| 想看什么 | 下载 | 打开方式 |
| --- | --- | --- |
| 12 秒短片 | [署名版 · 24.9 MB][film] 或 [无字版 · 44.0 MB][clean] | 两版都是带立体声的 MP4。 |
| 可编辑人物模型 | [Portrait_IX_2.blend · 399 MB][portrait] | 用 Blender 直接打开，已内嵌 6 张贴图。 |
| 新旧版本对比 | [离线审片包 · 188 MB][review] | 完整解压后打开 `Review.html`，无需安装软件。 |
| 虹膜模型和原声 | [制作素材包 · 22.7 MB][kit] | 虹膜场景在 `Retinol-X/edit/Stroma.blend`，音乐与拟音分轨在 `Retinol-X/audio/`。 |

### 还原完整工程

下载并解压 [v1.2.0 源码包][source]。在 [get_project.py](get_project.py) 所在目录，用 Python 3.10 或更高版本运行以下命令。

```sh
python get_project.py
```

脚本按 [SHA-256 清单](SHA256SUMS) 逐个核验文件，然后将两份 Blender 场景、全部 288 帧无损 PNG、音轨、合成脚本、审片页和成片还原到 `BLINK-IX.2/`。完整下载约 **1.35 GB**，含缓存建议预留 **3 GB**。

只需重剪或改片尾时，运行 `python get_project.py --edit-only`。下载约 **761 MB**，跳过人物模型和审片包。[发布页][release]也提供手动下载说明。

## 镜头拆解

| 时间 | 画面 | 制作脚本 |
| --- | --- | --- |
| 0–1.5 秒 | 上睑落下，遮住眼球上的高光。 | [眨眼动作](Retinol-CG9/src/lid_motion.py) · [内眼角](Retinol-CG9/src/canthus.py) |
| 1.5–4.5 秒 | 同一次眨眼在灰模上睁开，金线扫过曲面。 | [相机与材质](Retinol-X/src/scene.py) |
| 4.5–6 秒 | 灯光掠过独立建模的虹膜纤维。 | [虹膜生成](Retinol-X/src/stroma.py) |
| 6–9 秒 | 镜头从睫毛侧面转向正面，第二次闭眼后拉远。 | [镜头合成](Retinol-X/src/grade.py) |
| 9–12 秒 | 双眼入画，片尾署名淡入。 | [剪辑](Retinol-X/src/cut.py) · [配乐与拟音](Retinol-X/audio/score.py) |

人物、睫毛和皮肤均在 Blender 中建模和着色。真人实拍仅供观察，成片没有使用真人面部照片贴图或 AI 生成画面。金线由曲面着色器绘制，泪液变化由形态键近似模拟。

[人物场景与参考资料](Retinol-CG9/README.md) · [重剪与重渲指南](Retinol-X/README.md) · [全片分镜](Retinol-X/reviews/timeline.jpg) · [封面](media/BLINK_cover.jpg) · [原版 IX](https://github.com/kizzhang/blink-portrait-ix/releases/tag/v1.0.0)

[film]: https://github.com/kizzhang/blink-portrait-ix/releases/download/v1.2.0/BLINK_IX_2_X.mp4
[clean]: https://github.com/kizzhang/blink-portrait-ix/releases/download/v1.2.0/BLINK_IX_2_clean.mp4
[portrait]: https://github.com/kizzhang/blink-portrait-ix/releases/download/v1.2.0/Portrait_IX_2.blend
[macro]: https://github.com/kizzhang/blink-portrait-ix/releases/download/v1.2.0/Canthus_IX_2.mp4
[still]: https://github.com/kizzhang/blink-portrait-ix/releases/download/v1.2.0/Portrait_IX_2_UHD.png
[compare]: https://github.com/kizzhang/blink-portrait-ix/releases/download/v1.2.0/Blink_IX_1_vs_IX_2.mp4
[review]: https://github.com/kizzhang/blink-portrait-ix/releases/download/v1.2.0/BLINK_Review.zip
[kit]: https://github.com/kizzhang/blink-portrait-ix/releases/download/v1.2.0/BLINK_Project.zip
[release]: https://github.com/kizzhang/blink-portrait-ix/releases/tag/v1.2.0
[source]: https://github.com/kizzhang/blink-portrait-ix/archive/refs/tags/v1.2.0.zip
