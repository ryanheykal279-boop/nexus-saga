# Pemulihan Fasa 001

**Sumber sandaran.** Ambil ZIP tonggak dan fail .sha256 sepadan. Arkib tempatan tidak menjamin kelangsungan apabila mesin dipadam. Simpan kedua-duanya di luar sesi. Pakej ialah dokumentasi kendiri. Tiada imej rujukan asal, kod permainan, fail Blender, GLB atau aset Hana di dalamnya.

Dalam direktori baharu yang mengandungi kedua-dua fail, tetapkan ZIP kepada nama arkib sebenar. Gantikan C00 dengan kod tonggak pada nama muat turun.

```bash
set -euo pipefail
ZIP=MARISA_001_Phase001_C00.zip
sha256sum --check "$ZIP.sha256"
python3 -m zipfile -t "$ZIP"
DEST=$(mktemp -d "$PWD/recovered.XXXXXXXX")
python3 -m zipfile -e "$ZIP" "$DEST"
cd "$DEST/art/marisa"
sha256sum --check --strict SHA256SUMS
cat AGENTS.md CHECKPOINT.md CURRENT_TASK_STATUS.md NEXT_TASK.md
cat PROGRESS.md DECISION_LOG.md KNOWN_ISSUES.md
```

SHA256SUMS meliputi semua fail biasa dalam art/marisa kecuali dirinya sendiri. Bandingkan juga inventori dengan ZIP dan periksa direktori kosong. Baca review/PREFLIGHT.txt serta bukti ujian. Jika hash gagal, jangan pulihkan ke atas kerja semasa. Cuba muat turun semula atau ambil arkib terdahulu ke direktori bersih. Simpan log dan perbezaan.

## Semak repositori tanpa mengubahnya

```bash
cd /workspace/nexus-saga
git status --short --branch
git rev-parse --show-toplevel HEAD
git ls-remote origin refs/heads/main refs/heads/phase-003-hana refs/heads/phase-004-marisa
blender --version
export XDG_CACHE_HOME=/workspace/.nexus/cache XDG_CONFIG_HOME=/workspace/.nexus/config XDG_DATA_HOME=/workspace/.nexus/data
godot --version
```

Bandingkan hash dengan CHECKPOINT.md. Jika berubah, periksa beza dan minta keputusan bagi pertindihan sebelum menggabungkan. Sahkan versi awan melalui environment_status. Gunakan tetapan sedia ada jika sepadan. Tiada keperluan memasang semula secara rutin. Dalam mesin baharu, uji bpy dan Cycles CPU dengan fail kilang jika perlu. Jika enjin atau kod berubah, jalankan semula import Godot dan kedua-dua suite mengikut README dalam checkout yang dibenarkan.

## Syarat menyambung

Baca semua lima helaian persendirian pada saiz asal sebelum keputusan visual akhir. Jika tidak tersedia, minta pengasas membekalkannya secara peribadi. Jangan isi ruang kosong melalui tekaan. Pakej ini boleh memulihkan dokumentasi walaupun tiada imej. Aset binari produksi dan ujian perpindahannya belum terpakai. Jika diteruskan kelak, padankan fail sebenar dengan manifes, buka .blend daripada laluan bersih dalam proses berasingan, sahkan tekstur, skrip, render dan GLB. Jangan mulakan fasa baharu berdasarkan kelulusan dokumen sahaja.

## Semakan khusus C03

Selepas semakan manifes dari art/marisa, jalankan `python3 tests/verify_phase001.py` tanpa mod -O. Buka review/MARISA_PANDUAN_PENGASAS.pdf dan review/MARISA_BUKU_FASA_001.html. Baca review/SEMAKAN_03.md. Arahan binaan semula dokumen tersedia dalam review/tools/README.md. Jangan jana semula aset. Skrip semakan ini khusus untuk pakej dokumen Fasa 001 dan tidak menilai mutu seni.
