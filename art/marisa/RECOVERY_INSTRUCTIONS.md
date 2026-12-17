# Pulih E08 · Godot 4.7.2

[ZIP, checksum dan bukti](recovery/E08_RESTORE.md). Ekstrak ke direktori kosong. Dari art/marisa jalankan `sha256sum --strict --check SHA256SUMS` dan buka `godot/E08/project.godot` di Godot. Tekan F5. [Kawalan](documentation/MARISA_SKILL_SYSTEM.md).

---

# Pulih E07 · Godot 4.7.2

Semak [SHA-256, cara ekstrak dan bukti pemulihan](recovery/E07_RESTORE.md). Ekstrak ZIP E07 ke direktori kosong. Dari `art/marisa` jalankan `sha256sum --check --strict SHA256SUMS` sebelum membuka `godot/E07/project.godot`. Tekan F5. [Kawalan](documentation/ANIMATION_MAPPING.md) · [Bina semula](documentation/GODOT_IMPORT_NOTES.md).

---

# Pulih E06 · Blender 4.3.2

1. Muat turun recovery/Marisa_E06.zip dan recovery/Marisa_E06.zip.sha256 daripada commit E06 yang sama. Dalam folder muat turun, jalankan `sha256sum --strict -c Marisa_E06.zip.sha256` dan `python3 -m zipfile -t Marisa_E06.zip`. Berhenti jika semakan gagal.
2. Ekstrak dengan `python3 -m zipfile -e Marisa_E06.zip pulih_E06` ke destinasi baharu. Masuk ke `pulih_E06/art/marisa`. Jalankan `sha256sum --strict -c SHA256SUMS`. Manifes dalaman merangkumi kandungan arkib. Manifes repositori turut meliputi ZIP dan rekod pascapembungkusan.
3. Buka `models/MARISA_001_E06_rig_refined_v001.blend` dengan autoexec dimatikan. Pilih armature MARISA_001 • E06 dan ikuti [panduan pelaras serta Action](documentation/RIG_REFINEMENT.md). Simpan suntingan dalam versi lain. Model ini boleh dibuka tanpa E05 atau sumber luaran.
4. Untuk semakan berulang, gunakan terminal dalam art/marisa dan destinasi kosong. Semakan fail hasil ekstrak menggunakan cap jari E05 dan D04 dalam review/E06/reference.json. Pembinaan dari sumber dengan build.py memerlukan model E05 asal di commit d4c3da64083849353f08311421b4f20b8377e685. Arkib ini hanya membungkus model E06.

```bash
set -eu
model=models/MARISA_001_E06_rig_refined_v001.blend
mkdir semak_E06
blender -b --factory-startup --disable-autoexec -t 4 "$model" --python-exit-code 1 -P tests/verify_E06.py -- semak_E06/verify.json
blender -b --factory-startup --disable-autoexec -t 4 "$model" --python-exit-code 1 -P src/E06/review.py -- semak_E06/render poses 12 idle_neutral attack ik_pole
python3 tests/renders_E06.py semak_E06/renders.json semak_E06/render
```

Perbandingan piksel tepat menggunakan binaan Blender, CPU dan tetapan yang sama. Python sistem memerlukan NumPy dan Pillow untuk ujian PNG. Di GitHub, semak recovery/E06_RESTORE.md bagi keputusan yang direkodkan selepas ZIP ditutup. Arahan fasa terdahulu di bawah terpakai hanya untuk arkib masing-masing.

---

# Pemulihan E05 · MARISA_001

Semak cabang phase-004-marisa, commit penerbitan E05 dan GitHub melalui `git ls-remote origin refs/heads/phase-004-marisa`. Jika cabang sudah bergerak, gunakan klon khusus commit E05. Asas sebelumnya ialah 3017ca1de132b3f3a9c4e67c9de902ccebc380e4. Dari art/marisa dalam klon baharu, jalankan `sha256sum --check --strict SHA256SUMS` dan baca fail status serta isu semasa.

Muat turun `Marisa_E05.zip` dan `Marisa_E05.zip.sha256` daripada recovery. Bandingkan SHA arkib dengan laporan penerbitan. Arkib mengandungi model sumber D04, E05, 15 PNG, kod E05, audit geometri, rekod status, sejarah dokumentasi dan manifest dalaman khusus pakej. Git, model lebih awal, arkib lama, salinan percubaan, gambar rujukan asal serta bukti pascapembungkusan kekal di luar ZIP. Pautan sejarah lain merujuk kepada klon penuh. Lihat recovery/E05_RESTORE.md di GitHub.

Gunakan Blender 4.3.2. Untuk membuka model sahaja, tiada pemasangan tambahan diperlukan. Semakan PNG menggunakan Python 3.12.14, NumPy 2.3.5 dan Pillow 13.0.0. Mulakan dari direktori yang mengandungi ZIP serta fail sha256.

```bash
set -eu
sha256sum --check --strict Marisa_E05.zip.sha256
python3 -m zipfile -t Marisa_E05.zip
RESTORE=$(mktemp -d "$PWD/restore-E05.XXXXXXXX")
python3 -m zipfile -e Marisa_E05.zip "$RESTORE"
cd "$RESTORE/art/marisa"
sha256sum --check --strict SHA256SUMS
E=models/MARISA_001_E05_rig_v001.blend
Q=$(mktemp -d "$PWD/check-E05.XXXXXXXX")
blender -b --factory-startup --disable-autoexec -t 4 "$E" --python-exit-code 1 -P tests/verify_E05.py -- "$Q/verify.json"
cmp review/E05/verify.json "$Q/verify.json"
blender -b --factory-startup --disable-autoexec -t 4 "$E" --python-exit-code 1 -P src/003R/audit.py -- "$Q/geometry.json"
cmp review/E05/geometry.json "$Q/geometry.json"
blender -b --factory-startup --disable-autoexec -t 4 "$E" --python-exit-code 1 -P src/E05/review.py -- "$Q/img" 100 24 blink_left knee_test
python3 tests/renders_E05.py "$Q/renders.json" "$Q/img"
cmp review/E05/renders.json "$Q/renders.json"
```

SHA-256 E05 ialah `9ee53b27619ac03a64c5b5417952910f459bb6387f771a7d241cedac0af82675`. Fail disimpan neutral dengan 35 tulang dan 15 pelaras. Semak resolusi dan piksel, kerana metadata PNG Blender boleh berubah. Jika ujian berbeza, simpan hasil dalam Q dan semak versi CPU, Blender dan pengurusan warna. Elakkan menulis ke atas mana-mana keluaran terdahulu.

Untuk mengulang semua ujian pose atau membina semula model secara berasingan, gunakan folder Q yang sama. Panggilan terakhir menghasilkan fail baharu dengan metadata sendiri. Gunakan fail E05 dalam ZIP sebagai sumber pemulihan sebenar.

```bash
blender -b --factory-startup --disable-autoexec -t 4 "$E" --python-exit-code 1 -P tests/poses_E05.py -- "$Q/poses.json"
cmp review/E05/poses.json "$Q/poses.json"
blender -b --factory-startup --disable-autoexec -t 4 "$E" --python-exit-code 1 -P tests/cage_E05.py -- "$Q/cage.json"
cmp review/E05/cage.json "$Q/cage.json"
blender -b --factory-startup --disable-autoexec -t 4 "$E" --python-exit-code 1 -P src/E05/review.py -- "$Q/all" 100 24
blender -b --factory-startup --disable-autoexec -t 4 "$E" --python-exit-code 1 -P src/E05/review.py -- "$Q/portraits" 100 10 expressions
blender -b --factory-startup --disable-autoexec -t 4 --python-exit-code 1 -P src/E05/sheet.py -- "$Q/portraits" "$Q/all/expression_sheet.png"
blender -b --factory-startup --disable-autoexec -t 4 models/MARISA_001_D04_materials_v001.blend --python-exit-code 1 -P src/E05/rig.py -- "$Q/rebuilt.blend"
```

Berhenti untuk pengasas selepas E05. Rekod lebih awal di bawah ialah sejarah pemulihan.

---

# Pemulihan D04 · MARISA_001

Gunakan cabang `phase-004-marisa` dan semak SHA penerbitan yang dilaporkan dengan `git ls-remote origin refs/heads/phase-004-marisa`. Jika cabang sudah bergerak, semak commit khusus D04 dalam klon baharu. Asas terdahulu ialah `9e93c00756ebb3eed1a771516cfb1c39673eb7fd`. Dari art/marisa dalam klon, sahkan `sha256sum --check --strict SHA256SUMS` dan baca CHECKPOINT.md, CURRENT_TASK_STATUS.md, NEXT_TASK.md, DECISION_LOG.md dan KNOWN_ISSUES.md.

Untuk pemulihan tanpa Git, muat turun kedua-dua fail dalam recovery, iaitu `Marisa_D04.zip` dan `Marisa_D04.zip.sha256`. Mulakan dalam folder yang mengandungi kedua-duanya. Semak juga SHA arkib dengan nilai yang dilaporkan pengasas. Pakej mengandungi model sumber 003R Clean dan D04, 11 PNG D04, siluet dan audit 003R, skrip, dokumentasi serta manifest khusus arkib. Fail Git, sejarah binari lain, ZIP lama, rujukan asal dan folder kerja tempatan kekal di luar pakej. Bukti ujian selepas pembungkusan disimpan berasingan dalam `recovery/D04_RESTORE.md` di GitHub.

Gunakan Blender 4.3.2, Cycles CPU, Python 3.12.14, NumPy 2.3.5 dan Pillow 13.0.0 bagi ujian ini. Untuk membuka model sahaja, hanya Blender diperlukan.

```bash
set -eu
sha256sum --check --strict Marisa_D04.zip.sha256
python3 -m zipfile -t Marisa_D04.zip
RESTORE=$(mktemp -d "$PWD/recovered-D04.XXXXXXXX")
python3 -m zipfile -e Marisa_D04.zip "$RESTORE"
cd "$RESTORE/art/marisa"
sha256sum --check --strict SHA256SUMS
D=models/MARISA_001_D04_materials_v001.blend
Q=$(mktemp -d "$PWD/check-D04.XXXXXXXX")
blender -b --factory-startup --disable-autoexec -t 4 "$D" --python-exit-code 1 -P src/003R/audit.py -- "$Q/geometry.json"
cmp review/D04/geometry.json "$Q/geometry.json"
blender -b --factory-startup --disable-autoexec -t 4 "$D" --python-exit-code 1 -P tests/verify_D04.py -- "$Q/verified.json"
cmp review/D04/verified.json "$Q/verified.json"
blender -b --factory-startup --disable-autoexec -t 4 "$D" --python-exit-code 1 -P src/D04/review.py -- "$Q/img" 100 32 face_material_closeup silhouette moba_scale
python3 tests/renders_D04.py "$Q/renders.json" "$Q/img"
cmp review/D04/renders.json "$Q/renders.json"
```

SHA-256 model D04 ialah `2edda2408dc5c082dfbba29d75cd716bd9381ea9b93340d02b9253d534974da3`. Semak 236 mesh, 28 bahan dan 13 warna. Ujian render membandingkan piksel RGB tanpa metadata. Jika sistem lain menghasilkan perbezaan, simpan output dalam Q, semak versi, pengurusan warna dan CPU sebelum menerima hasil. Jangan ganti model atau render asal.

Untuk menjana semua pandangan, jalankan arahan review.py dengan destinasi baharu dan tinggalkan argumen selepas `100 32`. Untuk membina semula bahan daripada model 003R secara pilihan, jalankan arahan berikut dalam direktori sama. Fail Blender yang disimpan semula mempunyai metadata sendiri dan mungkin mempunyai hash berbeza.

```bash
blender -b --factory-startup --disable-autoexec -t 4 models/MARISA_001_D03R_clean.blend --python-exit-code 1 -P src/D04/shade.py -- "$Q/rebuilt.blend"
```

Henti di D04. Jangan gunakan arahan pemulihan fasa lama untuk menyambung tanpa kelulusan pengasas.

---

# Pemulihan 003R · Semakan neutral

Pada GitHub semak branch phase-004-marisa, commit penerbitan dan SHA-256 daripada laporan pengasas. Gunakan Blender 4.3.2. Pakej mengandungi model asal A02 hingga D03R, model baharu, dokumentasi, sumber dan bukti 003R. Arkib lama, folder ujian sementara, imej rujukan asal dan fail sejarah render sebelum 003R tidak diperlukan. Fail .git hanya ada dalam klon Git. Manifest dalaman merangkumi kandungan ZIP. Manifest akar repo turut merangkumi fail sejarah dan ZIP.

Dalam direktori bersama Marisa_003R.zip dan Marisa_003R.zip.sha256 gunakan folder kosong yang baharu.

```bash
set -eu
sha256sum --check Marisa_003R.zip.sha256
R=$(mktemp -d "$PWD/check-003R.XXXXXXXX")
python3 -m zipfile -e Marisa_003R.zip "$R"
cd "$R/art/marisa"
sha256sum --check --strict SHA256SUMS
Q=$(mktemp -d "$PWD/verify-003R.XXXXXXXX")
D=models/MARISA_001_D03R_clean.blend
blender -b --factory-startup --disable-autoexec -t 4 "$D" --python-exit-code 1 -P src/003R/audit.py -- "$Q/read.json"
cmp review/003R/after.json "$Q/read.json"
blender -b --factory-startup --disable-autoexec -t 4 "$D" --python-exit-code 1 -P src/003R/review.py -- "$Q/images" 100 64 silhouette
python3 tests/compare_003R.py "$Q"
cmp review/003R/contacts.csv "$Q/contacts.csv"
cmp review/003R/boundaries.csv "$Q/boundaries.csv"
```

Buka model secara interaktif dengan `blender --disable-autoexec models/MARISA_001_D03R_clean.blend`. Periksa topi, mata, kolar dan tali pinggang. Kekalkan Mask pada badan apabila pakaian dipaparkan. Hentikan jika mana-mana hash atau perbandingan gagal. Semak binaan Blender jika kiraan BVH berbeza. Gunakan fail asal dalam ZIP sebagai rujukan bait. Bukti R04 di luar ZIP.

## Ulang binaan hanya jika diperlukan

Dari art/marisa selepas menetapkan Q di atas, gunakan laluan output yang belum wujud. Binaan semula boleh berbeza hash kerana metadata. Jangan timpa model sedia ada.

```bash
blender -b --factory-startup --disable-autoexec -t 4 models/MARISA_001_D03R.blend --python-exit-code 1 -P src/003R/hair_hat.py -- "$Q/R01.blend"
blender -b --factory-startup --disable-autoexec -t 4 "$Q/R01.blend" --python-exit-code 1 -P src/003R/costume.py -- "$Q/R02.blend"
blender -b --factory-startup --disable-autoexec -t 4 "$Q/R02.blend" --python-exit-code 1 -P src/003R/finish.py -- "$Q/R03.blend"
blender -b --factory-startup --disable-autoexec -t 4 "$Q/R03.blend" --python-exit-code 1 -P src/003R/review.py -- "$Q/renders" 100 64
```

Ujian imej luaran memerlukan NumPy, SciPy dan Pillow. Tiada pemasangan diperlukan untuk membuka model. Skrip audit menggunakan Python dan NumPy dalam Blender. Jangan teruskan ke D04.

---

# Pemulihan 002C · CFinal

Gunakan ZIP serta fail .sha256 daripada sumber dipercayai dan direktori kosong. Jika menggunakan GitHub, sahkan cabang phase-004-marisa, git rev-parse HEAD dan git ls-remote origin refs/heads/phase-004-marisa dengan SHA pengasas. Jika cabang telah bergerak, ekstrak commit tepat melalui git archive ke direktori kosong. Jangan tukar cabang atau timpa aset.

Dari direktori yang mengandungi arkib dan tandatangan SHA-256, jalankan

```bash
set -euo pipefail
sha256sum -c Marisa_002_CFinal.zip.sha256
python3 -m zipfile -t Marisa_002_CFinal.zip
D=$(mktemp -d "$PWD/restore.XXXXXXXX")
python3 -m zipfile -e Marisa_002_CFinal.zip "$D"
cd "$D/art/marisa"
```

Dalam salinan art/marisa yang dipulihkan daripada Git atau ZIP, semak versi Blender 4.3.2 dan pakej CHECKPOINT.md. Baca mandat dan sahkan keputusan dalam proses berasingan.

```bash
set -euo pipefail
sha256sum --check --strict SHA256SUMS
cat AGENTS.md CHECKPOINT.md CURRENT_TASK_STATUS.md NEXT_TASK.md
cat PROGRESS.md DECISION_LOG.md documentation/KNOWN_ISSUES.md
mkdir -p experiments/002/work
Q=$(mktemp -d "$PWD/experiments/002/work/test.XXXXXXXX")
C=models/MARISA_001_blockout_v002C.blend
blender -b --factory-startup --disable-autoexec -t 4 "$C" --python-exit-code 1 -P tests/inspect_002C.py -- "$Q/geometry.json"
cmp review/002C/geometry.json "$Q/geometry.json"
blender -b --factory-startup --disable-autoexec -t 4 --python-exit-code 1 -P tests/compare_002C.py -- "$Q/comparison.json"
cmp review/002C/comparison.json "$Q/comparison.json"
python3 tests/review_002C.py > "$Q/render_checks.txt"
cmp review/002C/render_checks.txt "$Q/render_checks.txt"
blender -b --factory-startup --disable-autoexec -t 4 "$C" --python-exit-code 1 -P src/002C/render.py -- "$Q/preview" silhouette
```

Untuk menjana semua paparan dalam salinan ujian gunakan direktori baharu dan gugurkan argumen silhouette. Skrip render memeriksa hash binari asal. Skrip src/002C/refine.py membaca 002B dan memerlukan nama destinasi .blend yang belum digunakan. Jangan bina semula untuk menyambung kerja biasa. Simpan log jika ada perbezaan. Model asal, geometri dan penanda boleh dibuka tanpa imej rujukan. Gunakan R01 dan R02 daripada lampiran pengasas untuk semakan artistik. Tunggu mandat selepas 002C.

---

# Pulih BFinal · Fasa 002B · MARISA_001

BFinal ialah kod arkib checkpoint 002B. Semua bahagian terdahulu di bawah hanya untuk sejarah. Bekerja dalam direktori kosong di bawah art/marisa/experiments/002/work atau lokasi pemulihan bersih tanpa menimpa mana-mana fail. Dapatkan kedua-dua fail ZIP dan .sha256 daripada pemilik. Jalankan dari direktori yang mengandungi kedua-duanya.

```bash
set -euo pipefail
sha256sum --check Marisa_002_BFinal.zip.sha256
python3 -m zipfile -t Marisa_002_BFinal.zip
D=$(mktemp -d "$PWD/pulih.XXXXXXXX")
python3 -m zipfile -e Marisa_002_BFinal.zip "$D"
cd "$D/art/marisa"
sha256sum --check --strict SHA256SUMS
cat CHECKPOINT.md CURRENT_TASK_STATUS.md NEXT_TASK.md
cat AGENTS.md PROGRESS.md DECISION_LOG.md documentation/KNOWN_ISSUES.md
```

Pilihan GitHub untuk direktori kerja baharu jika tiada ZIP. Pastikan hash penuh checkpoint sepadan dengan laporan pengasas. Jika hujung cabang bergerak, gunakan commit tepat melalui git archive tanpa menukar cawangan kerja. Jalankan dari checkout yang disahkan.

```bash
set -euo pipefail
test "$(git branch --show-current)" = phase-004-marisa
git rev-parse HEAD
git ls-remote origin refs/heads/{main,phase-003-hana,phase-004-marisa}
git merge-base --is-ancestor 829dd9fc983b84815396868b7a2ae71bd5433016 HEAD
C=$(git log -1 --format=%H --fixed-strings --grep='Marisa 002B BFinal')
test -n "$C"
echo "$C"
# Bandingkan C dengan SHA penuh dalam laporan penerbitan sebelum ekstrak.
D=$(mktemp -d)
git archive "$C" art/marisa | tar -x -C "$D"
cd "$D/art/marisa"
sha256sum -c --strict SHA256SUMS
```

Semak Blender 4.3.2, Python dan versi di CHECKPOINT. Dari salinan art/marisa yang telah disahkan, buka semula serta uji. Tiada rangkaian, tekstur luar atau fail rujukan diperlukan untuk membuka model.

```bash
set -euo pipefail
mkdir -p experiments/002/work
Q=$(mktemp -d "$PWD/experiments/002/work/verify.XXXXXXXX")
B=models/MARISA_001_blockout_v002B.blend
blender -b --factory-startup --disable-autoexec -t 4 "$B" --python-exit-code 1 -P tests/inspect_002B.py -- "$Q/geometry.json"
cmp review/002B/geometry.json "$Q/geometry.json"
blender -b --factory-startup --disable-autoexec -t 4 "$B" --python-exit-code 1 -P tests/sections_002B.py -- "$Q/sections.json"
cmp review/002B/sections.json "$Q/sections.json"
python3 tests/review_002B.py > "$Q/checks.txt"
cmp review/002B/render_checks.txt "$Q/checks.txt"
blender -b --factory-startup --disable-autoexec -t 4 "$B" --python-exit-code 1 -P src/002B/render.py -- "$Q/renders" silhouette
```

Untuk menjana semula semua paparan, gunakan direktori output kosong baharu dan gugurkan argumen silhouette. Skrip render disematkan kepada SHA model. Bina semula geometri hanya untuk diagnosis dalam salinan ujian melalui blender -b --factory-startup --disable-autoexec -t 4 --python-exit-code 1 -P src/002B/refine.py -- "$Q/calon.blend" dengan nama fail baharu. Binaan semula boleh berbeza bait kerana metadata. Kekalkan binari asal sebagai rujukan sah. Jangan abaikan kegagalan perbandingan. Simpan log dan hentikan perubahan sehingga punca difahami. Rujuk lampiran perbualan asal bagi R01 dan R02 untuk penilaian seni. Henti pada keputusan pengasas.

---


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
