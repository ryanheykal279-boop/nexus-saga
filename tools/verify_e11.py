"""Check the exported E11 APK and run its game data with desktop Godot."""
import argparse
import os
from pathlib import Path
import subprocess
import tempfile
from zipfile import ZipFile

PROJECT = Path(__file__).resolve().parents[1]
HANA = "art/hana/experiments/0035/mobile/"


def require(ok, message):
    if not ok:
        raise SystemExit("FAIL " + message)


def extract_game(apk, destination):
    with ZipFile(apk) as package:
        names = set(package.namelist())
        require(package.testzip() is None, "APK CRC")
        abis = {n.split("/")[1] for n in names if n.startswith("lib/") and n.endswith(".so")}
        require(abis == {"arm64-v8a"}, "unexpected native libraries")
        require("lib/arm64-v8a/libgodot_android.so" in names, "missing Godot runtime")
        require(not any(n.lower().endswith((".keystore", ".jks", ".pem", ".p12", ".key"))
                        for n in names), "possible signing material")
        for scene in ("select", "hana", "marisa", "prop"):
            require(f"assets/e11/{scene}.tscn.remap" in names, "scene " + scene)
        require(any(n.startswith("assets/.godot/imported/MARISA_001_E07_godot_v001.glb-")
                    and n.endswith(".scn") for n in names), "missing Marisa scene")
        files = [HANA + name for name in ("face.png", "cloth.png", "models/masked_low.glb",
                                          "models/masked_medium.glb", "models/masked_high.glb")]
        for path in files + ["roster/hana/lod.cfg"]:
            require(package.read("assets/" + path) == (PROJECT / path).read_bytes(), path)
            print("OK exact bytes", path)
        print("OK CRC, ARM64, Godot, scene remaps, Marisa, signing file extension check")
        with ZipFile(destination, "w") as game:
            for name in sorted(names):
                if name.startswith("assets/") and not name.endswith("/"):
                    game.writestr(name[7:], package.read(name))


def run(pack, *args):
    result = subprocess.run([os.environ.get("GODOT_BIN", "godot"), "--headless",
                             "--main-pack", str(pack), *args], cwd=pack.parent,
                            text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                            timeout=120)
    print(result.stdout, end="")
    require(result.returncode == 0 and "ERROR:" not in result.stdout, "Godot runtime")
    return result.stdout


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("apk", type=Path)
    with tempfile.TemporaryDirectory() as directory:
        pack = Path(directory) / "game.zip"
        extract_game(parser.parse_args().apk, pack)
        run(pack, "--quit-after", "5")
        log = run(pack, "--fixed-fps", "60", "--quit-after", "300", "--script",
                  str(PROJECT / "tests/e11/verify.gd"))
        require("E11 checks=67 failures=[]" in log, "incomplete exported-data checks")
