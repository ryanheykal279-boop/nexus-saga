# Pulih Marisa Fasa 002

Simpan ZIP bersama fail .sha256 di lokasi bebas daripada mesin ini. Guna nama sebenar arkib yang diterima, contohnya A00 di bawah. Ekstrak hanya ke direktori baharu.

```bash
set -euo pipefail
ZIP=Marisa_002_A00.zip
sha256sum --check "$ZIP.sha256"
python3 -m zipfile -t "$ZIP"
DEST=$(mktemp -d "$PWD/restore.XXXXXXXX")
python3 -m zipfile -e "$ZIP" "$DEST"
cd "$DEST/art/marisa"
sha256sum --check --strict SHA256SUMS
cat AGENTS.md CHECKPOINT.md CURRENT_TASK_STATUS.md NEXT_TASK.md
cat review/002/MANDAT.md PROGRESS.md DECISION_LOG.md KNOWN_ISSUES.md
```

Bandingkan git status --short --branch, git rev-parse HEAD dan git ls-remote origin dengan checkpoint. Jangan pulihkan terus ke atas checkout. Tiada cabang jauh Marisa sewaktu A00. Pastikan cawangan tempatan phase-004-marisa berasal daripada main 92ba39b. Hanya art/marisa dibenarkan. Fail dalam snapshots dan experiments/002/work ialah salinan pemulihan dan data sementara yang tidak dimasukkan semula ke dalam arkib. Sahkan Blender 4.3.2. Jangan teruskan melepasi skop NEXT_TASK. Guna arkib C03 asal jika perlukan dokumen Fasa 001 dengan status lama.
