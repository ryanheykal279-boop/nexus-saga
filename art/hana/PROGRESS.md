# NEXUS SAGA · Hana · 003.5.1 · Penambahbaikan teknikal 006

[Perlindungan pemuatan V0.2](experiments/0035.1/006/README.md) · [Bukti Godot headless](experiments/0035.1/006/results.txt)

Baseline `0e82cad`, checkpoint awal `d37d4ef`. Mechanic dan Harimau Malaya hanya memasuki scene ujian selepas Low, Medium dan High bagi varian masing-masing tersedia. Ujian kehilangan fail sementara, fallback Low, pemulihan High dan pengasingan parameter material lulus pada Godot 4.7.2. Mesh, tekstur dan shader kekal dikongsi. Prototaip berasingan daripada gameplay.

---

# NEXUS SAGA · Hana · 003.5.1 · Penambahbaikan teknikal 005

[V0.2 dan render](experiments/0035.1/005/README.md) · [Ujian Godot](experiments/0035.1/005/results.txt)

Baseline `50e3b92`, checkpoint awal `3d3142f`. V0.2 mewarisi V0.1, menambah pramuat dan cache bersama, anggaran saiz dari atas dan penangguhan penurunan 120 ms. Empat karakter berkongsi enam pasangan gameplay. Ujian 89° dan 90°, kegagalan pemuatan, pertukaran dan pengasingan Showcase lulus. Tambahan memori statik Godot headless kira-kira 3.10 MiB. Perbezaan jubah Low ke Medium masih ketara. Tiada pengesahan Android atau animasi.

---

# NEXUS SAGA · Hana · 003.5.1 · Penambahbaikan teknikal 004

[NEXUS Automatic LOD Controller V0.1](experiments/0035.1/004/README.md) · [Scene](experiments/0035.1/004/demo.tscn) · [Keputusan](experiments/0035.1/004/results.txt)

Baseline `d84b025`, checkpoint pengawal `de8b94c`. Pilihan automatik Low 003, Medium dan High 003.5 berdasarkan ketinggian terunjur dengan hysteresis. Showcase 002 diasingkan untuk pratonton. Pengawal ekspresi hanya dipanggil pada Showcase dengan shape keys.

Ujian kamera awal menggunakan viewport lalai headless 64 × 64 dan gagal mencapai ambang. Selepas menetapkan viewport ujian 960 × 640, Godot 4.7.2 lulus dengan 17 pertukaran, empat permintaan aset dan satu panggilan ekspresi. Transform dan padanan material disemak pada mesh statik. Belum diuji dengan rig, animasi atau Android. Projek permainan asal kekal berasingan.

---

# NEXUS SAGA · Hana · 003.5.1 · Penambahbaikan teknikal 003

Baseline `ea9e1f160093bbfff1c8f43f609643a26d6c0e50`. Checkpoint geometri `8eb0a67`. [Low Blender](experiments/0035.1/003/mechanic/low.blend) · [Low GLB](experiments/0035.1/003/mechanic_low.glb) · [Audit objek](experiments/0035.1/003/audit.json).

Pada salinan Low 001, 37 bucu dialih sehingga 0.588 mm tanpa menukar indeks muka. Pasangan segi tiga tanpa bucu bersama yang bersilang dalam pulau sama dianggap lipatan tidak disengajakan. Sanggul 4 → 0, rambut depan 7 → 0 dan kedua-dua telinga 2 → 0 setiap satu. Blender 4.3.2 membuka semula fail dan mengesahkan sifar pasangan dalaman serta sifar sentuhan kontur muka. Tiada normal muka terbalik atau segi tiga kecil di bawah ambang audit pada empat mesh. Pertindihan antara pulau rambut berasingan masih ada (1,555 sanggul dan 1,299 rambut depan). Bilangannya kekal. Tiada ujian deformasi.

Godot 4.7.2 OpenGL Compatibility, Mesa llvmpipe Xvfb, 320 × 320 setiap panel. Kamera ortografik dan arah cahaya tetap dalam setiap baris. Lima lajur dari kiri ialah Showcase 003.5 dan 002, kemudian Low 003.5, 002 dan 003. Godot membaca 78,113 segi tiga dan lima kawalan bagi kedua-dua Showcase, 9,714 dan sifar kawalan bagi ketiga-tiga Low.

Bilangan piksel RGB berubah / piksel siluet berubah berdasarkan perbezaan daripada warna latar sudut kiri atas.

| Sudut | Showcase asal → 002 | Low asal → 002 | Low 002 → 003 |
|---|---:|---:|---:|
| [Badan](experiments/0035.1/003/body.png) | 36 / 0 | 0 / 0 | 23 / 0 |
| [Wajah](experiments/0035.1/003/face.png) | 40 / 1 | 0 / 0 | 472 / 0 |
| [Profil](experiments/0035.1/003/ear.png) | 53 / 0 | 0 / 0 | 56 / 2 |
| [Sanggul](experiments/0035.1/003/bun.png) | 24 / 1 | 0 / 0 | 175 / 7 |

Pemeriksaan visual tidak menunjukkan kecacatan baharu yang jelas pada mata, muka, rambut atau pakaian. Low masih mempunyai sanggul bersegi, kurang helaian halus dan lipatan jubah lebih rata daripada Showcase. Garisan halus kelihatan bergerigi pada resolusi ini. Ujian 002 → 003 mengesahkan material, palet dan UV0 sama, UV1 mengikut perubahan unjuran posisi dan normal unit. Ini semakan statik empat sudut sahaja, tanpa pengesahan Android atau semua keadaan cahaya.

Dalam direktori 003, jalankan `python3 uv.py` untuk data GLB dan `bash review.sh` dengan paparan OpenGL untuk helaian (Godot, NumPy, Pillow). Skrip menggunakan salinan sementara makmal 003.5. Tiada penggantian dalam prototaip asal.

---

# NEXUS SAGA · Hana · 003.5.1 · Penambahbaikan teknikal 002

[Sumber dan GLB baharu](experiments/0035.1/002/) · [Keputusan Godot](experiments/0035.1/002/results.txt) · Checkpoint eksport `ca9b3fe` daripada `95b7229`.

Blender 4.3.2 menggunakan pengeksport 003.5 pada salinan sementara dua fail pembetulan 001 yang disahkan SHA-256. Showcase kekal 78,113 segi tiga dengan lima morph. Low kekal 9,714 segi tiga tanpa morph. Semakan per penjuru segi tiga mengesahkan material, palet terbenam, UV0 dan delta morph sama. UV1 mengikut unjuran posisi, perubahan terhad pada penjuru yang bergerak. Normal sudut daripada mesh dibaca semula dan disemak panjang unit. Peta muka yang dijana sepadan bait demi bait. Tekstur kain, muka dan shader luaran masih diperlukan daripada 0035/mobile.

Dari direktori 002, jalankan `bash test.sh` untuk memuatkan kedua-dua GLB melalui lab.gd dalam projek sementara Godot 4.7.2. Ujian headless mengesahkan pemuatan, atribut dan kawalan, tanpa ujian imej, peranti atau prestasi. Untuk pratonton, gunakan salinan 0035/mobile dengan dua GLB daripada 002/models di dalam models dan expression_controller.gd di akar salinan. Tiada penggantian automatik dalam projek asal.

Panggil `preload("res://expression_controller.gd").apply(actor, {"Focused": 0.6, "Blink": 0.4, "Mouth": 1.0})` pada MeshInstance3D Showcase. Setiap panggilan menggantikan pose, saluran yang tidak diberi kembali sifar. Nilai negatif menjadi sifar. Focused, Determined, Calm dan Blink dinormalkan mengikut nisbah jika jumlah melebihi satu, dengan pembetulan pembundaran float32. Mouth dihadkan secara bebas kepada [0,1]. Nama asing, jenis salah, NaN, infiniti atau mesh tanpa kawalan lengkap mengembalikan false tanpa menulis pose. Had hanya dikuatkuasakan melalui pengawal ini. Enam kes pose, lapan input tidak sah dan penolakan Low lulus.

---

# NEXUS SAGA · Hana · 003.5.1 · Pembetulan geometri 001

Baseline `0ade9aedaf128a026110f5ab8c72b2c62250ba43`. Salinan Blender 4.3.2 di [0035.1](experiments/0035.1/). Low `92807fc`, Showcase awal `5d52edc`, pembetulan akhir `2060926`.

| Mechanic | Ujian neutral | Asal → akhir | Bucu bergerak | Maksimum (mm) | Segi tiga kekal |
|---|---|---:|---:|---:|---:|
| [Showcase](experiments/0035.1/mechanic/showcase.blend) | BVH dalam pulau sama, tanpa bucu bersama, 30 objek terlibat | 133 → 0 | 400 | 1.165364 | 78,113 |
| [Low](experiments/0035.1/mechanic/low.blend) | Kontur dengan muka | 4 → 0 | 4 | 0.100002 | 9,714 |

[fix.py](experiments/0035.1/fix.py) mengubah kedudukan bucu sahaja. JSON bersebelahan model merekodkan perubahan. Pelarasan susulan mengehadkan gerakan rambut depan kepada satu bucu dan membetulkan lima perubahan normal melebihi 90°. [verify.py](experiments/0035.1/verify.py) membuka semula salinan dan sumber. Indeks segi tiga, nama slot material dan senarai shape key sepadan. Tiada normal berubah melebihi 90° atau segi tiga bawah 10⁻⁸ cm² pada objek dibaiki. Kontur Low bebas sentuhan dengan mesh lain.

Topeng siluet ortografik 512 × 512 daripada segi tiga sebenar menunjukkan perbezaan depan/sisi sebanyak 1/0 piksel bagi Showcase dan 0/0 bagi Low. Ini tidak menguji warna, pencahayaan atau semua sudut. Tiada render penuh. Audit terhad pada sasaran statik. Sentuhan antara lapisan dan 15 pasangan dalaman Low pada rambut serta telinga dalam [audit terdahulu](experiments/0035/AUDIT.md) di luar skop. GLB 003.5 kekal versi lama. Tiada ujian deformasi atau peranti.

---

# NEXUS SAGA · Hana · 003.5-F

**Master V1.0 diluluskan bersyarat. Prototaip mudah alih menunggu semakan founder.**

[Galeri dan lapan pasang fail Blender / GLB](experiments/0035/README.md) · [Audit](experiments/0035/AUDIT.md) · [Ujian Cloud](experiments/0035/frames.csv) · [Manifest](SHA256SUMS)

- Baseline `c7808ba`. A `1c77ee1`, B `6afd826`, C `4168422`, D `b8c701d`, E `b57bff7`. F menambah bukti dan membuang tepi tanpa muka pada LOD. Semua fail 003.4 dikekalkan.
- Mekanik 78,113 / 34,175 / 19,463 / 9,714 segi tiga. Harimau Malaya 76,734 / 34,133 / 19,372 / 9,734. Satu permukaan bagi setiap GLB. Hanya Showcase mekanik mempunyai lima kawalan wajah.
- 35 PNG Cycles, 18 tangkapan Godot, 7 helaian, 24 ukuran. Sepuluh Low pada llvmpipe mencapai 35.3 dan 34.2 FPS. Belum diuji pada Android. Persilangan dalaman, batas campuran ekspresi dan kehilangan butiran perlu dinilai sebelum rigging.
- Makmal berasingan daripada permainan. Tiada rigging, animasi penuh, VFX, integrasi gameplay atau fasa seterusnya.

---

# NEXUS SAGA · Hana · 003.4-F

**Menunggu semakan visual founder.** [Laporan akhir dan galeri](experiments/0034/README.md) · [Kedua-dua potret](experiments/0034/review/01-hero.jpg) · [Lima sudut](experiments/0034/review/05-rotation.jpg) · [Manifest](SHA256SUMS)

- Baseline pemulihan `b85915f`. Checkpoint E `cfe663c541ba631624295754e89863865f284fc7` disahkan di GitHub sebelum F. Master mekanik D dan 17 render asal kekal tanpa perubahan.
- Klon baharu GitHub membekalkan kedua-dua master. Blender 4.3.2 membukanya semula dan menghasilkan laporan yang sama bait demi bait. [Pengesahan](experiments/0034/inspection/remote.txt).
- F menambah 37 PNG dan 10 helaian perbandingan. [Audit permukaan](experiments/0034/inspection/README.md) merekodkan 0 daripada 96 pasangan perisai dan lengan bersilang, batas UV kelim serta kolar, dan sentuhan antara lapisan.
- [Audit ekspresi](experiments/0034/expressions/README.md) mengesahkan 62/62 pasangan sah lulus dan 11/18 pasangan melebihi had gagal. Kedua-dua grid sah lulus. Jumlah empat kawalan mata maksimum 1. Mouth bebas antara 0 dan 1.
- Tiada kelulusan artistik akhir, rigging, animasi, LOD, VFX, gameplay, integrasi Godot atau fasa baharu. Rekod terdahulu di bawah dikekalkan mengikut masa.

---

# NEXUS SAGA · Hana · 003.4-E

[Master Harimau Malaya](experiments/0034/masked_0034.blend) · [Audit selepas dibuka semula](experiments/0034/masked_0034.json) · [Semakan bahu](experiments/0034/checks/E/)

Selepas pemulihan `b85915f`, pemeriksaan sinar menunjukkan kain dan jahitan lengan kanan menembusi gangsa. Kedua-duanya kini mengikut susutan yang sama di bawah tiga plat. Pengikat hadapan, kilau logam terputus, kelim hud dan pelapik sarung tangan dikemas kini. Selepas ujian awal mengesan tujuh persilangan pada panel jubah dan lapan di tepi, amplitud lipatan tambahan dikecilkan hanya berhampiran dua koyakan.

Blender 4.3.2 membuka semula master E. Audit mendapati sifar persilangan dalam pulau geometri yang sama pada model dan selubung garisan, serta sifar pasangan sentuhan lengan dengan perisai bahu. Lapisan berasingan masih bertindih. PNG before-turn menggunakan skrip pemulihan 760 px, 4 sampel. Dua PNG masked menggunakan master disimpan 1024 px, 8 sampel. Tiada perubahan kepada master atau 17 PNG A–D. Status di bawah ialah rekod sejarah.

---

# NEXUS SAGA · Hana · Pemulihan Fasa 003.4

**Berhenti untuk semakan founder.** A hingga D tersimpan di `phase-003-hana`. E separuh siap. F belum selesai. Kelulusan visual masih terbuka.

[Direktori 003.4](experiments/0034/) · [17 render](experiments/0034/checks/) · [Model mekanik](experiments/0034/mechanic_0034.blend) · [Audit D](experiments/0034/mechanic_0034.json) · [SHA-256](SHA256SUMS)

| Checkpoint | Commit | Bukti yang tersimpan |
|---|---|---|
| A · Wajah | `9038c98` | Kontur wajah, mata dan leher, 3 PNG |
| B · Rambut | `045cab6` | Sanggul, helaian dan pembetulan bibir Calm, 3 PNG |
| C · Material hibrid | `f2832c1` | SDF, tona, gangsa dan garisan luar, 4 PNG mekanik dan 4 PNG bertopeng |
| D · Mekanik | `d034d06` | Master Blender, audit JSON, 3 PNG seluruh badan |
| E · Harimau Malaya | Pemulihan separa | Kod kerja sahaja. Tiada master atau audit akhir E |
| F · Semakan akhir | Tertangguh | Perbandingan kedua-dua master dan audit akhir masih diperlukan |

## Pengesahan D

Kesemua 258 entri manifest asal lulus. Kesemua 17 PNG berjaya dinyahkod. Blender 4.3.2 membuka salinan master dari GitHub dan menjalankan `check.sh` di direktori sementara. JSON baharu sama bait demi bait dengan audit tersimpan. Tujuh peta tekstur terbenam. SHA-256 master ialah `153dc7bf6b30fa7361a979f934c8455abe4cbffee0b70218fb2524804f652e4b`.

Ujian ekspresi individu dan 62 gabungan dalam julat lulus. Sebelas daripada 18 gabungan di luar julat gagal apabila jumlah pemberat dua kawalan ekspresi selain Mouth melebihi 1.0. Had ini masih wujud. Audit merekodkan sentuhan antara objek yang memerlukan semakan visual.

## Batas pemulihan E

Ruang kerja baharu bermula pada `work` dan GitHub berakhir pada D. Tiada salinan sementara E ditemui dalam lokasi kerja yang boleh dibaca, stash atau objek Git terbiar. Kod berikut disalin daripada paparan penuh dan arahan terakhir dalam rekod sesi. Tiada hash asal bagi perubahan yang belum di-commit untuk mengesahkan kesamaan bait.

- [tiger.py](experiments/0034/src/tiger.py) memuatkan perisai berjalur, jubah, jalur badan dan sarung tangan.
- [hood_fit.py](experiments/0034/src/hood_fit.py) memuatkan hud, rahang topeng dan visor.
- [build.py](experiments/0034/src/build.py) memanggil kedua-duanya untuk varian bertopeng. [ink.py](experiments/0034/src/ink.py) mengandungi pelarasan garisan pada jahitan tengkuk.

Sintaks skrip dan import modul di Blender lulus. Tiada pembinaan model atau render semula. Gabungan perubahan E belum disahkan. Semak tompok gelap di bahu pada sudut tiga suku dan enam persilangan garisan hud yang dilaporkan sebelum pelarasan.

Tiada `masked_0034.blend` atau JSON E ditemui. Tiada bukti master E pernah disimpan. Empat PNG sementara dalam `/tmp/e34p1/` (body, back, bust, turn), pratonton hud, salinan awal D dan percubaan sementara lain tidak dapat dipulihkan sebagai fail. Empat PNG bertopeng dalam C mendahului E. Tiada tekstur luaran tambahan E ditemui. Fail asal rujukan kekal tertakluk kepada [catatan lampiran](experiments/0034/references/README.md).

Tiada GitHub Actions, Git LFS atau perkhidmatan berbayar digunakan. Tiada perubahan pada main atau model terdahulu. Pembangunan dihentikan di sini.

---

# NEXUS SAGA · Hana · Fasa 003.3

**14 Disember 2026 · Pemulihan selesai · Menunggu semakan artistik founder**

[Laporan, audit dan pautan model](experiments/0033/README.md) · [Perbandingan A/B/C](experiments/0033/review/overview.jpg) · [Manifest](SHA256SUMS)

- Cabang `phase-003-hana` mengekalkan baseline `b1adc9e`. A `c01660a`, B `3e9226a` dan C `0f2f827` mengandungi enam model eksperimen dan 45 PNG termasuk kawalan.
- Pemulihan `e976995` menyimpan enam helaian perbandingan, skrip, log dan tiga arkib draf. Kesemua 13 fail Blender boleh dibuka semula. Lima ilustrasi founder hanya tersedia dalam mesej.
- Fasa 003.2 diterima secara teknikal. Gaya akhir belum dipilih. Tiada eksperimen diulang atau pembangunan lanjut dimulakan.

---

## Arkib · Hana — Sincerity · Fasa 003.2

**14 Disember 2026 · NEOFRAME STUDIO · HANA_001 · ALTERRA SAGA**

## Founder Approval Checkpoint · Menunggu keputusan visual

**[Galeri, perbandingan A1 dan laporan audit](review/refined/README.md)** · [Ekspresi statik](review/refined/expressions.jpg) · [Manifest SHA-256](SHA256SUMS)

| Varian | Fail Blender boleh disunting | Showcase | Perbandingan potret | Audit |
|---|---|---|---|---|
| Mekanik | [mechanic.blend](models/refined/mechanic.blend) | [Buka](review/refined/mechanic-showcase.png) | [A1 dan 003.2](review/refined/mechanic-compare-portrait.jpg) | [JSON](review/refined/mechanic.json) |
| Bertopeng | [masked.blend](models/refined/masked.blend) | [Buka](review/refined/masked-showcase.png) | [A1 dan 003.2](review/refined/masked-compare-portrait.jpg) | [JSON](review/refined/masked.json) |

- `9df7991` ialah baseline Fasa 003.1. Kedua-dua fail asal dalam `models/` serta semua render A1 kekal sepadan dengan Git. Cabang pembangunan kekal `phase-003-hana`.
- `1e99772` mengasingkan laluan simpan dan memperhalusi bahan. `e5fcf96` menyimpan perubahan wajah, rambut, anggota, pakaian dan hud. `3c6537b` menyimpan master refined pertama serta audit awal.
- `ba922d4` menyimpan pembetulan terakhir pada lipatan, kelim dan sanggul. Tiada bucu terasing, tepi dikongsi lebih dua muka, segi tiga di bawah ambang atau persilangan segi tiga tanpa bucu bersama dalam komponen bersambung dikesan. Audit muka mekanik lulus untuk 51 keadaan berasingan. Kedua-dua fail dibuka semula daripada klon GitHub.
- `d28538e` menyimpan 28 PNG Cycles, tujuh helaian perbandingan dan ekspresi, skrip serta petikan log. Semua PNG sudah tersedia semasa sesi disambung. Tiada pemodelan atau render diulang untuk menutup checkpoint.
- **Had semasa** termasuk sentuhan antara lapisan dan geometri master yang tinggi, dengan 179,224 segi tiga untuk mekanik dan 137,344 untuk bertopeng. Ketepatan wajah dan kostum masih memerlukan pengesahan founder. Tiada kerja selepas semakan visual dimulakan.

## Arkib · Pemulihan Fasa 003

Status pada checkpoint 728a892 ialah semakan visual oleh founder. Sumber pemodelan prosedur dan bukti render ditemui dalam workspace asal. Checkpoint ini mengarkibkan fail sedia ada. Tiada skrip Blender dijalankan semasa pemulihan.

## Fasa 003.1 · Fail Blender boleh disunting

Pada 14 Disember 2026, kedua-dua adegan disimpan daripada sembilan skrip checkpoint `728a892`. Perubahan pada `studio.py` menambah pilihan `--save-only`, penciptaan direktori model dan pembingkaian viewport editor. Lapan modul pembinaan dan material kekal sepadan dengan checkpoint. Binaan menggunakan Blender 4.3.2 dengan `--height 960 --samples 3` seperti A1.

| Metrik | [Mechanic](models/mechanic.blend) | [Masked](models/masked.blend) |
| --- | ---: | ---: |
| Saiz dalam bait | 1,752,484 | 1,043,400 |
| Objek termasuk satu kamera | 245 | 308 |
| Objek mesh | 148 | 138 |
| Objek lengkung | 96 | 169 |
| Bucu mesh asas | 64,115 | 37,920 |
| Segi tiga mesh asas | 110,808 | 67,190 |
| Bucu selepas modifier dan penukaran lengkung | 92,472 | 71,185 |
| Segi tiga selepas modifier dan penukaran lengkung | 167,332 | 131,116 |
| Material digunakan | 61 | 50 |
| Shape keys wajah termasuk Basis | 6 | 0 |
| Tepi sempadan | 15,892 | 10,262 |

Setiap fail dibuka semula dalam proses Blender berasingan dengan autoexec dimatikan. Semua koordinat geometri dan shape keys bernilai terhingga. Tiada objek geometri kosong, indeks material rosak atau pautan perpustakaan luaran. Pada mekanik, `Hana • expression contours` mengandungi Basis, Focused, Determined, Calm, Blink dan Mouth. Hanya satu render hadapan setiap fail dibuka semula untuk perbandingan. Kedua-duanya sepadan dengan A1 pada kesemua 589,440 piksel RGBA setiap imej (614 × 960). Sudut lain dan deformasi belum diuji semula.

**Penemuan audit geometri.** Setiap varian mempunyai dua bucu terasing, satu bagi setiap tangan atau sarung tangan. Pada setiap varian, dua tepi pada `Mantle • torn fall.001` dikongsi lebih daripada dua muka. Mekanik turut mempunyai 198 segi tiga berkeluasan kurang daripada 10⁻⁸ unit Blender persegi pada kontur ekspresi. Tepi sempadan termasuk permukaan terbuka dan lengkung yang ditukar kepada mesh. Tiada pembetulan geometri dibuat. Kedua-dua kiraan segi tiga selepas penilaian melebihi sasaran percubaan showcase 100,000.

[Audit mekanik](review/persistence/mechanic.json) dan [audit bertopeng](review/persistence/masked.json) merekodkan hash fail, hash piksel, statistik dan pemerhatian mengikut objek. Semak semua fail dari direktori `art/hana` dengan `sha256sum --check SHA256SUMS`. Status semasa ialah semakan founder.

## Rekod terdahulu · Versi yang dilindungi

- Cabang pembangunan ialah `phase-003-hana`. Sebelum pemulihan, komit terakhir ialah `a2212fb6f66bf006c1d64d788965946e2bdada38`. Komit itu hanya menyimpan `references.md` dan `src/kit.py` untuk Hana.
- `main` dan tag `phase-002.3-stable` menunjuk kepada `92ba39b66e623dba11f2a40e06312b164f4f7694`. Untuk kembali kepada binaan yang diuji, pilih tag tersebut dalam checkout bersih.
- SHA komit checkpoint boleh dilihat dalam sejarah Git fail ini. Manifest [SHA256SUMS](SHA256SUMS) menyenaraikan fail berserta hash relatif kepada `art/hana/`.

## Sumber yang tersedia

| Fail utama | Kandungan yang disimpan |
| --- | --- |
| [references.md](references.md) | Tafsiran lima helaian, mercu tanda dan perbezaan antara pandangan |
| [src/kit.py](src/kit.py) | Bahan Blender, palet, pencahayaan cel, tekstur prosedur dan pembinaan geometri |
| [src/face.py](src/face.py) | Kepala, leher, hidung, telinga, mata, kelopak, kening, bibir dan bentuk ekspresi |
| [src/hair.py](src/hair.py) | Rambut berlapis, sanggul rendah dan helaian lepas |
| [src/hood.py](src/hood.py) | Hud, topeng dan visor |
| [src/torso.py](src/torso.py) | Torso, lapisan tunik, kolar, tali silang, jalur gangsa, tali pinggang dan poket |
| [src/arms.py](src/arms.py) | Lengan, pergelangan, tangan, jari, sarung tangan dan manset |
| [src/lower.py](src/lower.py) | Seluar, lipatan, balutan buku lali dan but bertali |
| [src/mantle.py](src/mantle.py) | Jubah, kerongsang cincin dan perisai bahu |
| [src/studio.py](src/studio.py) | Pemasangan komponen kedua-dua varian, kamera, tetapan Cycles dan pilihan simpan fail Blender |

Kesemua sembilan skrip utama ada dan lulus semakan sintaks statik. Data badan dan kostum terkandung dalam fungsi pembinaan komponen. Material serta corak permukaan ditakrifkan dalam kod. Ketepatan visual akhir dan kesiapan untuk produksi masih menunggu semakan.

## Render asal yang ditemukan

Kedua-dua log A1 merekodkan lima simpanan PNG setiap satu dan tamat dengan `Blender quit`. Kesemua sepuluh fail itu disalin daripada `/tmp/a1`. Paparan badan bersaiz 614 × 960 piksel dan potret 960 × 960 piksel.

| Varian | Hadapan | Tiga suku | Belakang | Sisi kanan | Potret |
| --- | --- | --- | --- | --- | --- |
| Pertempuran | [Buka](review/a1/masked-front.png) | [Buka](review/a1/masked-three_quarter.png) | [Buka](review/a1/masked-back.png) | [Buka](review/a1/masked-right.png) | [Buka](review/a1/masked-portrait.png) |
| Mekanik | [Buka](review/a1/mechanic-front.png) | [Buka](review/a1/mechanic-three_quarter.png) | [Buka](review/a1/mechanic-back.png) | [Buka](review/a1/mechanic-right.png) | [Buka](review/a1/mechanic-portrait.png) |

- [review/components](review/components) memuatkan 40 imej ujian dan helaian perbandingan termasuk kepala, rambut, lima ekspresi, hud, torso, tangan, pakaian dan but. Sebahagiannya menunjukkan iterasi awal.
- [recovery/scripts](recovery/scripts) mengandungi 16 draf dan skrip ujian terdahulu dalam bentuk asal. Skrip arkib menggunakan laluan sementara atau laluan mutlak. `lower_changes.py` ialah skrip suntingan lama yang menulis semula sumber seluar. Simpan sebagai rekod sahaja.
- [recovery/logs](recovery/logs) mengandungi 13 log asal, termasuk [masked-a1](recovery/logs/masked-a1.log) dan [mechanic-a1](recovery/logs/mechanic-a1.log). Beberapa log mengandungi amaran cache sambungan Blender pada sistem fail baca sahaja.

## Had pemulihan pada 728a892

- Direktori `models/` kosong semasa audit. Tiada `masked.blend`, `mechanic.blend`, fail sandaran Blender atau eksport GLB Hana ditemukan. Arahan A1 terdahulu merender tanpa pilihan `--save` yang diperlukan oleh `studio.py` untuk menyimpan adegan. Adegan 3D tersunting secara langsung belum tersedia sebagai fail binari.
- Tiada fail tekstur imej luaran atau atlas Hana ditemukan. Imej rujukan founder tersedia dalam mesej terdahulu. Catatan analisis disimpan dalam repositori.
- Set A1 belum meliputi sisi kiri badan penuh, wireframe, pandangan rig, kamera arena atau pencahayaan showcase khusus. Tiada keputusan ujian rig, animasi, integrasi Godot atau prestasi Android Hana dalam checkpoint ini.
- Kerja dihentikan untuk semakan founder. Tiada penjanaan semula, pembetulan visual, eksport baharu atau larian GitHub Actions dibuat semasa pemulihan.

## Integriti pada 728a892

Sebanyak 79 fail dari direktori sementara disahkan sepadan bait demi bait dengan salinan dalam repositori. Semua 50 imej berjaya dibaca dan 25 skrip Python berjaya dihuraikan tanpa melaksanakan kod. Cache Python terjana dikecualikan. Manifest meliputi semua fail dalam direktori ini kecuali manifest itu sendiri dan cache. Untuk mengesahkan salinan, jalankan `sha256sum --check SHA256SUMS` dari `art/hana/`.
