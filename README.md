# BLINK / Portrait IX

A 12-second study of a digital eye, rendered in Blender Cycles.

[![A brown eye blinks, revealing the sculpt, a golden surface grid and a close-up of the iris. The camera pulls back to both eyes.](media/BLINK_preview.webp)](https://github.com/kizzhang/blink-portrait-ix/releases/download/v1.0.0/BLINK_X.mp4)

[Download with sound](https://github.com/kizzhang/blink-portrait-ix/releases/download/v1.0.0/BLINK_X.mp4) · [Text-free film](https://github.com/kizzhang/blink-portrait-ix/releases/download/v1.0.0/BLINK_clean.mp4) · [Full-resolution cover](media/BLINK_cover.jpg) · [Full project / 完整工程](https://github.com/kizzhang/blink-portrait-ix/releases/tag/v1.0.0)

One blink takes us from the finished portrait to the clay sculpt. A gold grid follows the eyelid, then the camera moves into a separately modeled field of iris fibers. A second blink brings us back to the portrait.

The preview above is silent. Both films include the original score and sound design.

## Films

| File | Picture | Sound | Size |
| --- | --- | --- | --- |
| [BLINK_X.mp4](https://github.com/kizzhang/blink-portrait-ix/releases/download/v1.0.0/BLINK_X.mp4) | 1080p · 24 fps · English end credit | Stereo AAC · 48 kHz | 25.2 MB |
| [BLINK_clean.mp4](https://github.com/kizzhang/blink-portrait-ix/releases/download/v1.0.0/BLINK_clean.mp4) | 1080p · 24 fps · no titles | Stereo AAC · 48 kHz | 44.6 MB |

## 制作说明

这支短片用两次眨眼串起第九版的眼部模型、灰模、金色网格和虹膜微距。网格通过曲面着色器绘制，虹膜纤维为独立搭建的三维特写。人物由 Blender 建模和渲染，未使用真人照片贴图或 AI 生成画面。

[带英文署名的发布版](https://github.com/kizzhang/blink-portrait-ix/releases/download/v1.0.0/BLINK_X.mp4) · [无字版](https://github.com/kizzhang/blink-portrait-ix/releases/download/v1.0.0/BLINK_clean.mp4) · [封面](media/BLINK_cover.jpg)

Blender 4.5 LTS · Cycles · 288 frames · H.264 · 16:9

## Download the project / 获取工程

From a clone or an unpacked [main branch ZIP](https://github.com/kizzhang/blink-portrait-ix/archive/refs/heads/main.zip), run the following command with Python 3.10 or later.

```sh
python get_project.py
```

The [downloader](get_project.py) checks the [SHA-256 manifest](SHA256SUMS) and restores both scenes, the 288 final frames, audio stems, scripts and both films into a new `BLINK` directory. The download is about 1.23 GB. Allow 2.5 GB including the cache. For re-editing without the large portrait model, use `python get_project.py --edit-only`.

用 Python 3.10 或更高版本，在解压后的[主分支](https://github.com/kizzhang/blink-portrait-ix/archive/refs/heads/main.zip)目录执行上面的命令。完整下载约 1.23 GB，含缓存建议预留 2.5 GB。只想重剪时，运行 `python get_project.py --edit-only` 可跳过人物模型和成片。也可以[手动下载](https://github.com/kizzhang/blink-portrait-ix/releases/tag/v1.0.0)，将以下 10 个 ZIP 解压到同一个目录。成片可单独下载到 `Retinol-X/delivery`。

| Archive | Contents |
| --- | --- |
| [BLINK_Project.zip](https://github.com/kizzhang/blink-portrait-ix/releases/download/v1.0.0/BLINK_Project.zip) | 虹膜微距场景、配乐分轨、脚本及剪辑清单 · Iris, audio and edit |
| [BLINK_Portrait.zip](https://github.com/kizzhang/blink-portrait-ix/releases/download/v1.0.0/BLINK_Portrait.zip) | 第九版人物模型和打包贴图 · Portrait IX with packed textures |
| [Frame archives 01–08](https://github.com/kizzhang/blink-portrait-ix/releases/tag/v1.0.0) | 每包 36 帧无损 PNG · 288 frames in eight ZIPs |

## Rebuild the film

[Shot list](Retinol-X/prompts/direction.md) · [Timeline](Retinol-X/project.json) · [Rendering guide / 重渲说明](Retinol-X/README.md) · [Release files](https://github.com/kizzhang/blink-portrait-ix/releases/tag/v1.0.0)

| Time | Shot | Source |
| --- | --- | --- |
| 0–1.5 s | Catchlight and first blink | [Camera and lighting](Retinol-X/src/scene.py) |
| 1.5–4.5 s | Clay to gold surface grid | [Material sweep](Retinol-X/src/scene.py) |
| 4.5–6 s | Sculpted iris fibers | [Stroma generator](Retinol-X/src/stroma.py) |
| 6–9 s | Lashes, second blink and pullback | [Optical finish](Retinol-X/src/grade.py) |
| 9–12 s | Full portrait and credit | [Edit](Retinol-X/src/cut.py) · [Original score](Retinol-X/audio/score.py) |

The repository contains the production scripts. The [release](https://github.com/kizzhang/blink-portrait-ix/releases/tag/v1.0.0) carries the two Blender scenes, audio stems, all 288 rendered frames and both films. The grid is an animated shader built from the surface coordinates. The iris insert is a separate fiber model. Selected skin shots use motion-compensated denoising inside Blender Python.

仓库内可直接浏览拍摄、建模、合成、剪辑和声音脚本。要修改画面或重新剪辑，请从 Release 获取工程素材。第九版目录只含本片用到的原模型和渲染脚本。
