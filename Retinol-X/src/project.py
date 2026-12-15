"""Write the frame index for the seven shots in BLINK / Portrait IX.2."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FPS = 24
SHOTS = [
    (0, 36, "First blink", "第一次眨眼", "portrait"),
    (36, 72, "Clay", "灰模", "portrait"),
    (72, 108, "Gold grid", "金色网格", "portrait"),
    (108, 144, "Iris fibres", "虹膜纤维", "stroma"),
    (144, 180, "Profile", "侧面与睫毛", "portrait"),
    (180, 216, "Second blink and pullback", "第二次眨眼与拉远", "portrait"),
    (216, 288, "Both eyes and end credit", "双眼与片尾", "portrait"),
]


def describe(start, stop, title, zh, scene):
    tail = start == 216
    return {
        "title": title, "zh": zh,
        "start_frame": start, "end_frame_exclusive": stop,
        "start_seconds": start / FPS, "duration_seconds": (stop - start) / FPS,
        "scene": scene,
        "sequence": "../Retinol-CG9/optics/cg_%04d.png" if tail else "plates/f%03d.png",
        "first_source_frame": 59 if tail else start,
        "last_source_frame": 130 if tail else stop - 1,
    }


if __name__ == "__main__":
    project = {
        "title": "BLINK / Portrait IX.2",
        "fps": FPS, "resolution": [1920, 1080], "frames": 288, "seconds": 12,
        "scenes": {"portrait": "../Retinol-CG9/Portrait_IX_2.blend", "stroma": "edit/Stroma.blend"},
        "audio": {"mix": "audio/mix.wav", "stems": ["audio/music.wav", "audio/sfx.wav"],
                  "sample_rate": 48000, "channels": 2},
        "titles": ["Made in Blender.", "PORTRAIT   IX.2"],
        "edit": "src/cut.py",
        "delivery": ["delivery/BLINK_IX_2_X.mp4", "delivery/BLINK_IX_2_clean.mp4"],
        "timeline": [describe(*shot) for shot in SHOTS],
    }
    (ROOT / "project.json").write_text(json.dumps(project, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
