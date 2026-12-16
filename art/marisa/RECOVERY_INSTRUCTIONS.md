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

## A01 dan seterusnya

Dari art/marisa selepas ekstraksi, buka semula tanpa menjalankan skrip terbenam. Arahan menggunakan direktori kerja baharu, tidak mengubah model.

```bash
set -euo pipefail
mkdir -p experiments/002/work
W=$(mktemp -d "$PWD/experiments/002/work/verify.XXXXXXXX")
export XDG_CONFIG_HOME="$W/config"
B=models/002/MARISA_001_blockout_v001.blend
blender -b --factory-startup --disable-autoexec -t 4 "$B" --python-exit-code 1 -P tests/inspect_002.py -- "$W/checked.json"
cmp review/002/geometry.json "$W/checked.json"
blender -b --factory-startup --disable-autoexec -t 4 "$B" --python-exit-code 1 -P src/002/render.py -- "$W/probe" 448 4 Front
```

Blender 4.3.2 pada CPU dengan fail .blend lengkap, tiada imej berpaut. Perbezaan hasil berangka pada mesin lain perlu disiasat dahulu. Buka fail sebenar dalam Blender untuk menyunting. Simpan suntingan sebagai nombor versi baharu selepas mandat. Jangan timpa v001. Untuk menghasilkan semula salinan kerja secara pilihan selepas mandat, gunakan Python 3.12.14 dengan NumPy 2.3.5 dan SciPy 1.17.0. Dari direktori dan pemboleh ubah yang sama jalankan arahan berikut hanya ke laluan yang belum digunakan.

```bash
python3 src/002/anatomy.py "$W/body.npz"
blender -b --factory-startup --disable-autoexec -t 4 --python-exit-code 1 -P src/002/build.py -- "$W/body.npz" "$W/rebuilt.blend"
```

SHA fail binaan semula boleh berbeza akibat metadata. Bandingkan ukuran dan bukti visual. Skrip preview.sh ialah pembantu iterasi di cabang tempatan, memerlukan body4.npz dalam work dan bukan keperluan pemulihan.

## A02 · semakan pakej lengkap

Jalankan arahan di atas dengan ZIP=Marisa_002_A02.zip. Dari art/marisa selepas pemulihan, uji `python3 tests/review_002.py` dengan NumPy 2.3.5, SciPy 1.17.0 dan Pillow 13.0.0. Uji model dengan Blender seperti A01. Bandingkan hash, kiraan dan enam pasangan sentuhan yang disenaraikan. Buka review/002/MARISA_002_v001.pdf. Uji bacaan imej render asal, bukan sekadar lakaran kecil PDF. Ujian pilihan berikut menghasilkan salinan di lokasi baharu dengan pemboleh ubah W dan B daripada langkah di atas.

```bash
blender -b --factory-startup --disable-autoexec -t 4 "$B" --python-exit-code 1 -P tests/sections_002.py -- "$W/sections.json"
cmp review/002/sections.json "$W/sections.json"
python3 review/002/tools/plates.py "$W/duplicate.pdf"
```

PDF menggunakan ReportLab 4.4.9 dan fon DejaVu. Untuk menjana semula pandangan selepas kebenaran, gunakan src/002/render.py dengan direktori keluaran bersih dan argumen 1120 112 Face Face34 Profile Clay, 1512 88 Front ThreeQuarter Right Left Back, 1512 8 Silhouette serta 2100 8 Wire, dalam empat panggilan berasingan. Tiada muat turun diperlukan untuk model. Ujian sejarah C03 tidak digunakan pada fail binari Fasa 002.
