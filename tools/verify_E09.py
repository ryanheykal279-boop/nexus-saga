"""Run from an unused extraction or clone. Keep caches outside the release."""
import hashlib
import json
from pathlib import Path
import os
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
os.chdir(ROOT)


def verify(path, differences=()):
    changed = []
    rows = Path(path).read_text().splitlines()
    for row in rows:
        digest, file = row.split("  ", 1)
        if hashlib.sha256(Path(file).read_bytes()).hexdigest() != digest:
            changed.append(file)
    if sorted(changed) != sorted(differences):
        raise ValueError(f"{path} unexpected differences {changed}")
    print(path, len(rows), "checked", changed, flush=True)


def run(out, label, *args):
    result = subprocess.run(
        ["godot", "--headless", "--audio-driver", "Dummy", "--path", str(ROOT), *args],
        stderr=subprocess.STDOUT, text=True, stdout=subprocess.PIPE, timeout=130)
    if result.returncode or any(x in result.stdout for x in ("ERROR:", "WARNING:", "SCRIPT ERROR:", "Leaked instance:")):
        raise RuntimeError(f"{label} {result.returncode}\n{result.stdout[-2400:]}")
    print(label, (result.stdout.strip().splitlines()[-1])[:125], flush=True)


def suite(cache):
    if (ROOT / ".godot").exists():
        raise SystemExit("Use a clean extraction. Existing cache left untouched.")
    verify("SHA256SUMS")
    verify("review/E09/BASE_41.sha256")
    verify("review/E09/E08_SOURCE.sha256", ["prototype/marisa/effects.gd", "prototype/marisa/hud.gd"])
    if Path("art/hana/SHA256SUMS").is_file():
        verify("review/E09/HANA_500.sha256")
    for key in ("CONFIG", "DATA", "CACHE"):
        os.environ["XDG_" + key + "_HOME"] = str(cache / key)
    run(cache, "import", "--import")
    run(cache, "F5", "--quit-after", "12")
    for name in ("combat", "arena", "rules_E08", "arena_E08", "roster_E09"):
        output = cache / (name + ".json")
        run(cache, name, "--fixed-fps", "60", "--script", "tests/" + name + ".gd", "--", str(output))
        if name.endswith("E08"):
            ref = Path("review/E09/base_" + name + ".json")
            if json.loads(output.read_text()) != json.loads(ref.read_text()):
                raise ValueError("E08 comparison failed: " + name)
    run(cache, "reopen", "--quit-after", "10")
    verify("SHA256SUMS")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as folder:
        suite(Path(folder))
