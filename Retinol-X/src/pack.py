"""Bundle the editable film, iris and audio separately from the large portrait and frame archives."""
from pathlib import Path
import argparse
import zipfile

ROOT = Path(__file__).resolve().parents[2]


def bundle(root, output):
    files = [
        "Retinol-CG9/README.md",
        "Retinol-X/README.md", "Retinol-X/project.json", "Retinol-X/prompts/direction.md",
        "Retinol-X/edit/Stroma.blend", "Retinol-X/audio/score.py",
        "Retinol-X/audio/music.wav", "Retinol-X/audio/sfx.wav", "Retinol-X/audio/mix.wav",
        "Retinol-X/reviews/timeline.jpg", "Retinol-X/reviews/qa.json",
    ]
    for folder in ("Retinol-CG9", "Retinol-X"):
        files += [f.relative_to(root).as_posix() for f in sorted((root / folder / "src").glob("*.py"))]
    missing = [f for f in files if not (root / f).is_file()]
    if missing:
        raise FileNotFoundError(f"Run this in an extracted project. Missing {missing}")
    output.parent.mkdir(exist_ok=True, parents=True)
    with zipfile.ZipFile(output, "x", zipfile.ZIP_DEFLATED, compresslevel=5) as z:
        for path in files:
            z.write(root / path, path)
    with zipfile.ZipFile(output) as z:
        if z.testzip() is not None:
            raise ValueError("Project ZIP did not pass its CRC check")
    print(f"Packed {len(files)} files into {output}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "Retinol-X/delivery/BLINK_Project.zip")
    bundle(ROOT, parser.parse_args().output)
