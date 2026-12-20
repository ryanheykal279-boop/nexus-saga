"""Verify E13 UI coverage. Rebuild with --build (Debian fonts-noto-cjk, fonttools)."""

import argparse
from pathlib import Path
from subprocess import run

from fontTools.ttLib import TTFont


PROJECT = Path(__file__).resolve().parents[1]
E13 = PROJECT / "e13"


def ui_codepoints():
    # Include E12 battle labels, runtime punctuation and printable ASCII.
    chars = set(range(32, 127))
    chars.update(map(ord, "✓←→◆×◇•●–—−▼▶△○★☆♫·…"))
    for path in [PROJECT / "e12/ui/locale.gd", PROJECT / "e14/monitor.gd", *E13.rglob("*")]:
        if path.suffix in {".gd", ".tscn", ".json", ".csv"}:
            chars.update(ord(c) for c in path.read_text("utf-8") if c.isprintable() or c == "　")
    return chars


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build", action="store_true")
    parser.add_argument("--source", type=Path, default=Path("/usr/share/fonts/opentype/noto"))
    args = parser.parse_args()
    required = ui_codepoints()
    for face in ("Sans", "Serif"):
        dest = E13 / "fonts" / f"{face}.otf"
        if args.build:
            run([
                "pyftsubset", args.source / f"Noto{face}CJK-Bold.ttc",
                "--font-number=0", "--name-IDs=0,1,2,3,4,5,6,13,14",
                "--unicodes=" + ",".join(f"{cp:04X}" for cp in sorted(required)),
                f"--output-file={dest}",
            ], check=True)
        with TTFont(dest) as font:
            missing = required.difference(font.getBestCmap())
            if missing:
                detail = " ".join(f"{chr(c)} U+{c:04X}" for c in sorted(missing))
                raise SystemExit(f"{dest.name} missing {detail}")
        print(f"{dest.name} covers all {len(required)} required UI code points.")


if __name__ == "__main__":
    main()
