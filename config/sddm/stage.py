#!/usr/bin/env python3
"""Assemble a self-contained local SDDM theme without installing it."""

import argparse
from pathlib import Path
import shutil
import sys

HERE = Path(__file__).resolve().parent
DEFAULT_PACK = Path.home() / "Downloads/ChaacUX-Three-Realms"
DEFAULT_THEME = HERE / ".local-build/chaacux-three-realms"
REALMS = ("celestial", "terrestrial", "xibalba")


def stage(pack: Path, destination: Path) -> None:
    if destination.exists() or destination.is_symlink():
        raise FileExistsError(f"Destination already exists: {destination}")
    sources = {realm: pack / realm / "composite.png" for realm in REALMS}
    for source in sources.values():
        if not source.is_file():
            raise FileNotFoundError(f"Missing local panorama: {source}")

    destination.mkdir(parents=True)
    for source in (HERE / "theme").iterdir():
        if source.suffix in {".qml", ".desktop", ".conf"}:
            shutil.copyfile(source, destination / source.name)
    for realm, source in sources.items():
        artwork = destination / "artwork" / realm
        artwork.mkdir(parents=True)
        shutil.copyfile(source, artwork / source.name)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pack", type=Path, default=DEFAULT_PACK)
    parser.add_argument("--output", type=Path, default=DEFAULT_THEME)
    args = parser.parse_args()
    try:
        stage(args.pack.expanduser(), args.output.expanduser())
    except OSError as error:
        print(f"stage.py: {error}", file=sys.stderr)
        return 1
    print(args.output.expanduser().absolute())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
