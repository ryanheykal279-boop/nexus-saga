"""Check a trusted E13 debug APK and run its game data with desktop Godot."""
import argparse
import hashlib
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


def check_android(apk):
    sdk = os.environ.get("ANDROID_HOME")
    require(sdk, "set ANDROID_HOME to the Android SDK with Build Tools 36.0.0")
    tools = Path(sdk) / "build-tools/36.0.0"
    signature = subprocess.check_output([tools / "apksigner", "verify", "--verbose", apk], text=True)
    for scheme in ("v2", "v3"):
        require(f"Verified using {scheme} scheme (APK Signature Scheme {scheme}): true"
                in signature.splitlines(), "signature " + scheme)
    require("Number of signers: 1" in signature.splitlines(), "expected one signer")
    print("OK apksigner v2 and v3, one signer")
    manifest = subprocess.check_output([tools / "aapt", "dump", "badging", apk], text=True)
    identity = ("package: name='com.neoframestudio.nexussaga' "
                "versionCode='113' versionName='0.13.0-debug'")
    require(manifest.startswith(identity + " "), "unexpected package ID or version")
    for field in ("application-debuggable", "application-label:'Nexus Saga'",
                  "native-code: 'arm64-v8a'", "sdkVersion:'24'", "targetSdkVersion:'36'"):
        require(field in manifest.splitlines(), field)
    xml = subprocess.check_output([tools / "aapt", "dump", "xmltree", apk, "AndroidManifest.xml"],
                                  text=True)
    for field in ("android.intent.action.MAIN", "android.intent.category.LAUNCHER",
                  "android:screenOrientation(0x0101001e)=(type 0x10)0x0",
                  "android:glEsVersion(0x01010281)=(type 0x11)0x30000"):
        require(field in xml, field)
    print("OK", identity)


def nonempty(package, path):
    try:
        return package.getinfo(path).file_size > 0
    except KeyError:
        return False


def check_link(package, path, extension):
    """Resolve the actual export remap, whose directory can vary between builds."""
    name = "assets/" + path
    require(nonempty(package, name), "missing " + path)
    match = re.search(rb'^path="res://([^"]+)"', package.read(name), re.MULTILINE)
    require(match is not None, "no resource path in " + path)
    dest = "assets/" + match.group(1).decode("utf-8")
    require(dest.endswith(extension) and nonempty(package, dest), "invalid target for " + path)
    if path.endswith(".import"):
        require(match.group(0) in (PROJECT / path).read_bytes().splitlines(),
                "wrong imported resource for " + path)
    elif path.endswith(".gd.remap"):
        require(dest == name[:-len(".remap")] + "c", "wrong script for " + path)
    if path.startswith("e13/") and not path.endswith(".gd.remap"):
        print("OK", path, "->", dest)


def check_assets(package):
    require(b"res://e13/main.tscn" in package.read("assets/project.binary"), "E13 entry scene")
    for scene in ("e13/main", "e13/hana", "e13/marisa", MARISA + "MarisaHero_E08"):
        check_link(package, scene + ".tscn.remap", ".scn")
    check_link(package, MARISA + "MARISA_001_E07_godot_v001.glb.import", ".scn")
    check_link(package, "e12/ui/aura.tres.remap", ".res")
    for font in ("Sans", "Serif"):
        check_link(package, f"e13/fonts/{font}.otf.import", ".fontdata")
    for hero in ("hana", "marisa"):
        check_link(package, f"e13/portraits/{hero}.png.import", ".ctex")
    check_link(package, "e13/stage/skyline.png.import", ".ctex")
    for pattern, extension in (("e13/**/*.gd", ".gdc"), ("e12/**/*.gd", ".gdc"),
                               ("e12/ui/*.otf", ".fontdata"), ("e12/ui/*.svg", ".ctex"),
                               (MARISA + "sfx/*.wav", ".sample")):
        sources = sorted(PROJECT.glob(pattern))
        require(sources, "no source files for " + pattern)
        for source in sources:
            suffix = ".remap" if source.suffix == ".gd" else ".import"
            check_link(package, source.relative_to(PROJECT).as_posix() + suffix, extension)
        print("OK", len(sources), "resource links for", pattern)
    raw = [HANA + name for name in ("face.png", "cloth.png", "models/masked_low.glb",
                                    "models/masked_medium.glb", "models/masked_high.glb")]
    raw.extend(("roster/hana/lod.cfg", "assets/fonts/OFL.txt", "e12/ui/OFL.txt", "e13/fonts/OFL.txt"))
    for folder in ("e12", "e13"):
        raw.extend(p.relative_to(PROJECT).as_posix() for p in sorted((PROJECT / folder).rglob("*.gdshader")))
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


def run_flow(pack):
    # The flow suite writes and reloads a fresh player profile.
    home = pack.parent / "home"
    home.mkdir()
    env = dict(os.environ, HOME=str(home), XDG_DATA_HOME=str(home / "data"),
               XDG_CONFIG_HOME=str(home / "config"), XDG_CACHE_HOME=str(home / "cache"))
    result = subprocess.run(
        [env.get("GODOT_BIN", "godot"), "--headless", "--main-pack", pack,
         "--fixed-fps", "60", "--quit-after", "5000", "--script", PROJECT / "tests/e13/flow.gd"],
        env=env, cwd=pack.parent, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
        timeout=180)
    log = result.stdout
    print(log, end="")
    require(result.returncode == 0 and "ERROR:" not in log and "WARNING:" not in log,
            "Godot runtime")
    count = re.search(r"^E13 checks=(\d+) ", log, re.MULTILINE)
    require("E13 FLOW PASS" in log.splitlines() and "FAIL " not in log and count
            and int(count[1]) == len(re.findall("^PASS ", log, re.MULTILINE)) > 0,
            "incomplete packed E13 flow")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("apk", type=Path)
    apk = parser.parse_args().apk.resolve()
    print(apk.name, apk.stat().st_size, "bytes")
    print("SHA-256", hashlib.sha256(apk.read_bytes()).hexdigest())
    check_android(apk)
    with tempfile.TemporaryDirectory() as directory:
        pack = Path(directory) / "game.zip"
        extract_game(apk, pack)
        run_flow(pack)
