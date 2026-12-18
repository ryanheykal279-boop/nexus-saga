"""Check a fresh Mobile UX archive or clone with Godot 4.7.2 on PATH."""
import json
import os
from pathlib import Path
import tempfile

from package_e10 import check_paths, manifest
from verify_E09 import ROOT, run, verify


def check_mobile(cache):
    if (ROOT / ".godot").exists():
        raise SystemExit("Ekstrak ke folder kosong dahulu. Cache sedia ada dikekalkan.")
    verify("SHA256SUMS")
    rows = manifest(Path("SHA256SUMS").read_text(encoding="utf-8"))
    check_paths(rows)
    # The camera/aim overlays are in roster/. Of the original 41 shared
    # files, only the touch HUD has changed. All current hashes are above.
    verify("review/E09/BASE_41.sha256", ["game/ui/arena_hud.gd"])
    # These two label adaptations already existed in the E09 checkpoint.
    verify("review/E09/E08_SOURCE.sha256", [
        "prototype/marisa/effects.gd", "prototype/marisa/hud.gd"])
    if Path("art/hana/SHA256SUMS").is_file():
        verify("review/E09/HANA_500.sha256")
    for key in ("CONFIG", "DATA", "CACHE"):
        os.environ["XDG_" + key + "_HOME"] = str(cache / key)
    run(cache, "import", "--import")
    check_paths(rows, imported=True)
    run(cache, "Hero Select editor", "--editor", "res://roster/select.tscn", "--quit-after", "100")
    layout = Path(".godot/editor/editor_layout.cfg").read_text(encoding="utf-8")
    if 'current_scene="res://roster/select.tscn"' not in layout:
        raise RuntimeError("The editor did not open Hero Select")
    run(cache, "project", "--fixed-fps", "60", "--script", "tests/load_e10.gd")
    run(cache, "F5", "--quit-after", "12")
    for name in ("combat", "arena", "rules_E08", "arena_E08", "roster_E09", "mobile_ux"):
        args = ["--fixed-fps", "60", "--script", f"tests/{name}.gd"]
        if name.endswith("E08"):
            output = cache / f"{name}.json"
            run(cache, name, *args, "--", str(output))
            if json.loads(output.read_text()) != json.loads(Path(f"review/E09/base_{name}.json").read_text()):
                raise ValueError(f"Regresi berbanding E09 dalam {name}")
        else:
            run(cache, name, *args)
    run(cache, "reopen", "--quit-after", "10")
    verify("SHA256SUMS")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as folder:
        check_mobile(Path(folder))
