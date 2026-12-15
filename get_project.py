"""Fetch and unpack the BLINK release. Only the Python 3.10+ standard library is required."""
from pathlib import Path, PurePosixPath
import argparse
import hashlib
import shutil
import time
import urllib.request
import zipfile

BASE = "https://github.com/kizzhang/blink-portrait-ix/releases/download/v1.2.0/"
ROOT = Path(__file__).resolve().parent


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for data in iter(lambda: f.read(1024 * 1024), b""):
            h.update(data)
    return h.hexdigest()


def fetch(name, sha, cache, offline):
    p = cache / name
    if p.is_file() and digest(p) == sha:
        return p
    if offline:
        raise ValueError(f"Missing or changed release file: {p}")
    part = cache / (name + ".part")
    for attempt in range(3):
        try:
            with urllib.request.urlopen(BASE + name, timeout=180) as response, part.open("wb") as stream:
                shutil.copyfileobj(response, stream, 1024 * 1024)
            if digest(part) != sha:
                raise ValueError(f"Checksum mismatch: {p}")
            part.replace(p)
            return p
        except (OSError, ValueError):
            if attempt == 2:
                raise
            time.sleep(3 * (attempt + 1))


def extract(p, dest):
    with zipfile.ZipFile(p) as z:
        for item in z.infolist():
            key = PurePosixPath(item.filename)
            if (not key.parts or ".." in key.parts or chr(92) in item.filename
                    or ":" in item.filename or (key.parts[0] not in ("Retinol-X", "Retinol-CG9", "Retinol-CG9.1")
                                                and item.filename != "Review.html")):
                raise ValueError(f"Unexpected archive member: {item.filename}")
            path = dest.joinpath(*key.parts)
            if not path.resolve().is_relative_to(dest):
                raise ValueError(f"Path outside project: {key}")
            if item.is_dir():
                path.mkdir(exist_ok=True, parents=True)
            else:
                path.parent.mkdir(exist_ok=True, parents=True)
                with z.open(item) as source, path.open("xb") as target:
                    shutil.copyfileobj(source, target, 1024 * 1024)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "BLINK-IX.2", help="New destination directory")
    parser.add_argument("--from-dir", type=Path, help="Use files already downloaded without network access")
    parser.add_argument("--edit-only", action="store_true", help="Get the edit, audio, iris and 288 frames. Skip the portrait scene and review kit.")
    args = parser.parse_args()
    dest = args.output.resolve()
    if dest.exists():
        raise SystemExit(f"Use a new --output directory to preserve your edits: {dest}")
    cache = args.from_dir if args.from_dir else ROOT / ".downloads" / "v1.2.0"
    if not args.from_dir:
        cache.mkdir(exist_ok=True)
    # The review kit already contains the two films, cover, portraits and 4K stills.
    required = {"BLINK_Project.zip"} | {f"BLINK_Frames_{i:02d}.zip" for i in range(1, 9)}
    if not args.edit_only:
        required.update(("BLINK_Review.zip", "Portrait_IX_2.blend"))
    parts = []
    for row in (ROOT / "SHA256SUMS").read_text(encoding="ascii").splitlines():
        sha, name = row.split()
        if Path(name).name != name or name in (".", ".."):
            raise ValueError("Unexpected release filename")
        if name not in required:
            continue
        required.remove(name)
        print(f"Checking {name}", flush=True)
        parts.append(fetch(name, sha, cache, args.from_dir is not None))
    if required:
        raise ValueError(f"Release manifest is incomplete. Missing {sorted(required)}")
    dest.mkdir(parents=True)
    for p in parts:
        if p.suffix == ".zip":
            extract(p, dest)
        elif p.name == "Portrait_IX_2.blend":
            model = dest / "Retinol-CG9" / p.name
            model.parent.mkdir(exist_ok=True, parents=True)
            shutil.copyfile(p, model)
    for directory in ("raw", "clean", "delivery", "test", "reviews"):
        (dest / "Retinol-X" / directory).mkdir(exist_ok=True, parents=True)
    frames = [dest / "Retinol-X/plates" / f"f{i:03d}.png" for i in range(216)]
    frames.extend(dest / "Retinol-CG9/optics" / f"cg_{i:04d}.png" for i in range(59, 131))
    for path in frames:
        if not path.is_file():
            raise FileNotFoundError(f"Missing frame {path}")
    print(f"Restored 288 frames. Edit guide: {dest / 'Retinol-X/README.md'}")
    if not args.edit_only:
        print(f"Open the portrait: {dest / 'Retinol-CG9/Portrait_IX_2.blend'}")
        print(f"Review the films: {dest / 'Review.html'}")


if __name__ == "__main__":
    main()
