"""Fetch and unpack the BLINK release. Only the Python 3.10+ standard library is required."""
from pathlib import Path, PurePosixPath
import argparse
import hashlib
import shutil
import time
import urllib.request
import zipfile

BASE = "https://github.com/kizzhang/blink-portrait-ix/releases/download/v1.0.0/"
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
            if not key.parts or key.parts[0] not in ("Retinol-X", "Retinol-CG9") or ".." in key.parts:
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
    parser.add_argument("--output", type=Path, default=ROOT / "BLINK", help="New destination directory")
    parser.add_argument("--from-dir", type=Path, help="Use files already downloaded without network access")
    parser.add_argument("--edit-only", action="store_true", help="Skip the portrait scene and finished MP4 files")
    args = parser.parse_args()
    dest = args.output.resolve()
    if dest.exists():
        raise SystemExit(f"Use a new --output directory to preserve your edits: {dest}")
    cache = args.from_dir if args.from_dir else ROOT / ".downloads"
    if not args.from_dir:
        cache.mkdir(exist_ok=True)
    parts = []
    for row in (ROOT / "SHA256SUMS").read_text(encoding="ascii").splitlines():
        sha, name = row.split()
        if Path(name).name != name or name in (".", ".."):
            raise ValueError("Unexpected release filename")
        if name.endswith(".jpg") or (args.edit_only and (name.startswith("BLINK_Portrait") or name.endswith(".mp4"))):
            continue
        print(f"Checking {name}", flush=True)
        parts.append(fetch(name, sha, cache, args.from_dir is not None))
    dest.mkdir(parents=True)
    for p in parts:
        if p.suffix == ".zip":
            extract(p, dest)
        elif p.suffix == ".mp4":
            delivery = dest / "Retinol-X" / "delivery"
            delivery.mkdir(exist_ok=True, parents=True)
            shutil.copyfile(p, delivery / p.name)
    frames = list((dest / "Retinol-X/plates").glob("f*.png"))
    frames += list((dest / "Retinol-CG9/optics").glob("cg_*.png"))
    if len(frames) != 288:
        raise RuntimeError("The sequence should contain 288 PNG frames.")
    print(f"Unpacked 288 frames. Start with {dest / 'Retinol-X/README.md'}")


if __name__ == "__main__":
    main()
