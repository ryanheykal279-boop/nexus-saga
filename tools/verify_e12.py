"""Inspect an E12 APK, then run its packed game data with headless desktop Godot."""
import argparse
import os
from pathlib import Path
import re
import subprocess
import tempfile
from zipfile import ZipFile

PROJECT = Path(__file__).resolve().parents[1]
HANA = "art/hana/experiments/0035/mobile/"
MARISA = "prototype/marisa/"
KEY_FILES = (".keystore", ".jks", ".p12", ".pfx", ".pem", ".key", ".pk8", ".jwk",
             ".idsig", "export_credentials.cfg", "local.properties")


def require(ok, message):
    if not ok:
        raise SystemExit("FAIL " + message)


def nonempty(package, path):
    try:
        return package.getinfo(path).file_size > 0
    except KeyError:
        return False


def check_link(package, path, extension):
    """Follow the remap stored in the APK, including the export-specific directory."""
    name = "assets/" + path
    require(nonempty(package, name), "missing " + path)
    match = re.search(rb'^path="res://([^"]+)"', package.read(name), re.MULTILINE)
    require(match is not None, "no resource path in " + path)
    dest = "assets/" + match.group(1).decode("utf-8")
    require(dest.endswith(extension) and nonempty(package, dest), "missing or empty target for " + path)


def check_assets(package):
    require(b"res://e12/select.tscn" in package.read("assets/project.binary"), "E12 entry scene")
    for scene in ("e12/select", "e12/hana", "e12/marisa", MARISA + "MarisaHero_E08"):
        check_link(package, scene + ".tscn.remap", ".scn")
    check_link(package, MARISA + "MARISA_001_E07_godot_v001.glb.import", ".scn")
    check_link(package, "e12/ui/aura.tres.remap", ".res")
    for script in sorted((PROJECT / "e12").rglob("*.gd")):
        check_link(package, script.relative_to(PROJECT).as_posix() + ".remap", ".gdc")
    for ext, dest in (("otf", ".fontdata"), ("svg", ".ctex")):
        for source in sorted((PROJECT / "e12/ui").glob("*." + ext)):
            check_link(package, "e12/ui/" + source.name + ".import", dest)
    for clip in sorted((PROJECT / MARISA / "sfx").glob("*.wav")):
        check_link(package, MARISA + "sfx/" + clip.name + ".import", ".sample")
    print("OK E12 scenes, scripts, UI, Marisa rig and SFX resource links")
    raw = [HANA + name for name in ("face.png", "cloth.png", "models/masked_low.glb",
                                    "models/masked_medium.glb", "models/masked_high.glb")]
    raw.extend(("roster/hana/lod.cfg", "assets/fonts/OFL.txt", "e12/ui/OFL.txt"))
    raw.extend(p.relative_to(PROJECT).as_posix() for p in sorted((PROJECT / "e12").rglob("*.gdshader")))
    for path in raw:
        name = "assets/" + path
        require(nonempty(package, name) and package.read(name) == (PROJECT / path).read_bytes(), path)
        print("OK exact bytes", path)


def extract_game(apk, destination):
    with ZipFile(apk) as package:
        names = set(package.namelist())
        require(len(names) == len(package.infolist()), "duplicate APK entries")
        require(package.testzip() is None, "APK CRC")
        abis = {n.split("/")[1] for n in names if n.startswith("lib/") and n.endswith(".so")}
        require(abis == {"arm64-v8a"}, "unexpected native libraries")
        for path in ("lib/arm64-v8a/libgodot_android.so", "AndroidManifest.xml", "classes.dex",
                     "assets/project.binary"):
            require(nonempty(package, path), "missing or empty " + path)
        require(not any(n.lower().endswith(KEY_FILES) for n in names), "possible signing material")
        require(not any(n.startswith("assets/tests/") for n in names), "test files in APK")
        print("OK CRC, ARM64, Godot runtime, manifest, DEX, test and signing file exclusions")
        check_assets(package)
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


def run_test(pack, script):
    return run(pack, "--fixed-fps", "60", "--quit-after", "600", "--script",
               str(PROJECT / "tests/e12" / script))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("apk", type=Path)
    parser.add_argument("--smoke", action="store_true",
                        help="After archive and asset checks, run only final_smoke.gd")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as directory:
        pack = Path(directory) / "game.zip"
        extract_game(args.apk, pack)
        if args.smoke:
            log = run_test(pack, "final_smoke.gd")
            require(len(re.findall("^PASS ", log, re.MULTILINE)) == 21 and
                    "WARNING:" not in log and "E12 FINAL SMOKE PASS" in log.splitlines(),
                    "packed smoke test")
        else:
            run(pack, "--quit-after", "5")
            suites = (("combat.gd", "E12", 108), ("verify.gd", "E12 scene", 69),
                      ("replacements.gd", "E12 replacement", 12))
            for script, label, count in suites:
                log = run_test(pack, script)
                require(len(re.findall("^PASS ", log, re.MULTILINE)) == count and
                        f"{label} checks={count} failures=[]" in log.splitlines(),
                        "incomplete packed checks in " + script)
