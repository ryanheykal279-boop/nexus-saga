"""Verify a trusted E14 APK, then exercise extracted resources with desktop Godot.

The Android runtime is not executed. E13 flow checks use a different user profile
than the E14 restart test so that preferences cannot leak between test suites.
"""
import argparse
import hashlib
import os
from pathlib import Path
import re
import subprocess
import tempfile
from zipfile import ZipFile

from verify_e13 import PROJECT, MARISA, check_link, extract_game, require, run_flow

E13_SHA256 = "9d5d8406da2cadb93b4ce6c250ea4fe184bba63492e030fb98c10949c48cdee0"


def sha(path):
    with path.open("rb") as source:
        return hashlib.file_digest(source, "sha256").hexdigest()


def check_android(apk, previous):
    sdk = os.environ.get("ANDROID_HOME")
    require(sdk, "set ANDROID_HOME to the Android SDK with Build Tools 36.0.0")
    tools = Path(sdk) / "build-tools/36.0.0"

    def signer(path):
        summary = subprocess.check_output(
            [tools / "apksigner", "verify", "--verbose", "--print-certs", path], text=True)
        for scheme in ("v2", "v3"):
            require(f"Verified using {scheme} scheme (APK Signature Scheme {scheme}): true"
                    in summary.splitlines(), "signature " + scheme)
        require("Number of signers: 1" in summary.splitlines(), "expected one signer")
        cert = re.search(r"^Signer #1 certificate SHA-256 digest: ([a-f0-9]{64})$", summary, re.M)
        require(cert, "signing certificate fingerprint missing")
        return cert[1]

    digest = signer(apk)
    print("OK apksigner v2 and v3, one signer")
    if previous:
        require(sha(previous) == E13_SHA256, "unexpected reference APK")
        require(digest == signer(previous), "E13 signing certificate changed")
        print("OK signing certificate matches original E13 APK")
    manifest = subprocess.check_output([tools / "aapt", "dump", "badging", apk], text=True)
    identity = ("package: name='com.neoframestudio.nexussaga' "
                "versionCode='114' versionName='0.14.0-debug'")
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


def check_e14_assets(package):
    names = package.namelist()
    excluded = ("assets/tests/", "assets/tools/", "assets/design/", "assets/review/",
                "assets/release/", "assets/.git/", "assets/.github/")
    suffixes = (".gd", ".blend", ".pck", ".apk", ".zip", ".md", ".py", ".env", ".tscn")
    require(not any(n.startswith(excluded) or n.endswith(suffixes) for n in names),
            "unexpected tooling, test, source or optional archive in APK")
    print("OK", len(names), "entries, no standalone packs, raw scripts or project sources")
    binary = package.read("assets/project.binary")
    require(b"E14Monitor" in binary and b"res://e14/monitor.gd" in binary, "monitor autoload")
    for folder in ("e14", "prototype/marisa"):
        paths = list((PROJECT / folder).rglob("*.gd"))
        require(paths, "missing scripts in " + folder)
        for path in paths:
            check_link(package, path.relative_to(PROJECT).as_posix()+".remap", ".gdc")
        print("OK", len(paths), "compiled script links in", folder)
    for path in [PROJECT / "e14/render/marisa_costume.res",
                 *(PROJECT / MARISA).glob("*.gdshader"),
                 *(PROJECT / "e14").rglob("*.gdshader"),
                 PROJECT / MARISA / "voice.json", PROJECT / MARISA / "palette.json"]:
        rel = path.relative_to(PROJECT).as_posix()
        require(package.read("assets/" + rel) == path.read_bytes(), rel)
        print("OK exact bytes", rel)


def check_restart(pack):
    home = pack.parent / "restart"
    home.mkdir()
    env = dict(os.environ, HOME=str(home), XDG_DATA_HOME=str(home / "data"),
               XDG_CONFIG_HOME=str(home / "config"), XDG_CACHE_HOME=str(home / "cache"))
    for step in ("save", "restore"):
        result = subprocess.run(
            [env.get("GODOT_BIN", "godot"), "--headless", "--main-pack", pack,
             "--fixed-fps", "60", "--quit-after", "300", "--script",
             PROJECT / "tests/e14/android.gd", "--", step],
            env=env, cwd=pack.parent, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            timeout=45)
        log = result.stdout
        print(log, end="")
        require(result.returncode == 0 and "ERROR:" not in log and "WARNING:" not in log
                and "E14 PACKED " + step + " PASS" in log.splitlines(), "packed " + step)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("apk", type=Path)
    parser.add_argument("--previous", type=Path, help="check signing continuity with E13")
    args = parser.parse_args()
    apk = args.apk.resolve()
    print(apk.name, apk.stat().st_size, "bytes")
    print("SHA-256", sha(apk))
    check_android(apk, args.previous)
    with tempfile.TemporaryDirectory() as directory:
        pack = Path(directory) / "game.zip"
        with ZipFile(apk) as package:
            check_e14_assets(package)
        # Retain CRC, ABI, hero resources and 20-screen E13 regression checks.
        extract_game(apk, pack)
        run_flow(pack)
        check_restart(pack)
