# BLINK / Portrait IX.2

**Two blinks, twelve seconds.** The first reveals the clay sculpt beneath the skin. The second brings both eyes back into view.

[**Film + sound**][film] · [**Model**][portrait] · [Project](#get-the-project) · [中文版](README.zh-CN.md)

[![BLINK — a brown eye closes, reopens in clay and turns to gold. The camera moves through iris fibres and returns to both eyes.](media/BLINK_preview.webp)][film]

*Silent preview above. Both [the credited film][film] and [the text-free master][clean] include the original score and sound design.*

**Blender 4.5 LTS** · Cycles · 1080p · 24 fps

## Where to look

**Watch the inner corner as the eye opens.** The lower lid drifts slightly towards the nose during closure. As the upper lid lifts, the wet edge changes shape and the reflection breaks into smaller highlights.

[![A slow blink in a close crop of the inner corner, showing the tear line, lower lid and lash roots.](media/Canthus_IX_2.webp)][macro]

The [three-second close-up][macro] uses **72 separate Cycles renders** sampled a quarter of a scene frame apart. In the [portrait scene][portrait], scrub frames **27–45**. Both lids meet on frame **32**.

IX.2 rebuilds the pink tissue at the inner corner, softens its transition into the white of the eye, and moves the lashes with their roots. Compare the two revisions in the [synchronised film][compare] or [inspect the 4K still][still].

<details>
<summary><strong>IX.1 → IX.2</strong> · Compare the same frame at both inner corners</summary>

![The same eye in IX.1 on the left and IX.2 on the right. Below each portrait are enlarged crops of the two inner corners.](media/Corners_IX_2.jpg)

The [offline viewer][review] adds a draggable 4K split, single-frame stepping, a blink loop and a language switch. Extract the entire ZIP and open **Review.html**. Press **A** to switch portraits without changing the frame.

</details>

## Get the project

| I want to… | Download | Start here |
| --- | --- | --- |
| Watch the short | [With credit · 24.9 MB][film] or [without titles · 44.0 MB][clean] | Both are 12-second MP4s with stereo audio. |
| Inspect the model | [Portrait_IX_2.blend · 399 MB][portrait] | Open directly in Blender. All six image maps are packed. |
| Compare revisions | [Offline viewer · 188 MB][review] | Open `Review.html` after extraction. No installation needed. |
| Explore the iris and score | [Production kit · 22.7 MB][kit] | Open `Retinol-X/edit/Stroma.blend` or listen to the stems in `Retinol-X/audio/`. |

### Restore the full edit

Download the [versioned source ZIP][source], extract it, then run this command beside [get_project.py](get_project.py) with Python 3.10 or later.

```sh
python get_project.py
```

The script verifies the [SHA-256 checksums](SHA256SUMS) and restores both scenes, the offline viewer, the soundtrack, all 288 PNG frames and the finished films into `BLINK-IX.2/`. The full download is **1.35 GB**. Allow **3 GB** including the cache.

For a smaller **761 MB** edit without the portrait model or viewer, use `python get_project.py --edit-only`. The [release notes][release] also include manual download instructions.

## How the shot works

| Film time | On screen | In the project |
| --- | --- | --- |
| 0–1.5 s | The catchlight disappears behind the lid. | [Lid motion](Retinol-CG9/src/lid_motion.py) · [Inner corner](Retinol-CG9/src/canthus.py) |
| 1.5–4.5 s | The same blink opens in clay. Gold lines sweep across the surface. | [Camera and shader](Retinol-X/src/scene.py) |
| 4.5–6 s | Light moves across a separately modelled field of iris fibres. | [Iris geometry](Retinol-X/src/stroma.py) |
| 6–9 s | The camera passes the lashes and pulls back on the second blink. | [Optical finish](Retinol-X/src/grade.py) |
| 9–12 s | Both eyes settle into the final portrait. | [Edit](Retinol-X/src/cut.py) · [Score](Retinol-X/audio/score.py) |

The face, lashes and skin are modelled and shaded in Blender. Real eyes informed the design. No photographic face textures or AI-generated images appear in the film. The gold lines are a surface shader. Shape keys approximate the tear line’s movement.

[Portrait rig & references](Retinol-CG9/README.md) · [Re-cut & render guide](Retinol-X/README.md) · [Shot sheet](Retinol-X/reviews/timeline.jpg) · [Cover](media/BLINK_cover.jpg) · [Original IX release](https://github.com/kizzhang/blink-portrait-ix/releases/tag/v1.0.0)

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
