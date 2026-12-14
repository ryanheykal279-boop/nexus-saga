# HANA · Sincerity
**NEOFRAME STUDIO · NEXUS SAGA · ALTERRA SAGA · HANA_001**<br>
Fasa 003.2 · 14 Disember 2026 · Menunggu kelulusan visual founder

| Penyamaran mekanik | Pertempuran bertopeng |
|:---:|:---:|
| [![Potret mekanik](mechanic-beauty.png)](mechanic-beauty.png) | [![Potret bertopeng](masked-beauty.png)](masked-beauty.png) |
| [![Seluruh badan mekanik](mechanic-showcase.png)](mechanic-showcase.png) | [![Seluruh badan bertopeng](masked-showcase.png)](masked-showcase.png) |
| [Muat turun mechanic.blend](../../models/refined/mechanic.blend) | [Muat turun masked.blend](../../models/refined/masked.blend) |

**Keputusan founder diperlukan untuk kedua-dua varian.** Semak wajah, sanggul dan drap mekanik, kemudian kedudukan perisai, hud dan visor pertempuran. Rekodkan kelulusan atau bahagian yang perlu diubah mengikut sudut pandangan. Pilihan skin rasmi masih terbuka.

## Galeri Blender

Klik pautan bagi membuka PNG asal. Sisi kiri dan kanan merujuk kepada sisi anatomi Hana. Kamera hadapan menghadap +Y dalam Blender.

| Pandangan | Mekanik | Bertopeng | Saiz piksel |
|---|---|---|---|
| Hadapan | [Mekanik](mechanic-front.png) | [Bertopeng](masked-front.png) | 922 × 1440 |
| Belakang | [Mekanik](mechanic-back.png) | [Bertopeng](masked-back.png) | 922 × 1440 |
| Sisi kiri | [Mekanik](mechanic-left.png) | [Bertopeng](masked-left.png) | 922 × 1440 |
| Sisi kanan | [Mekanik](mechanic-right.png) | [Bertopeng](masked-right.png) | 922 × 1440 |
| Tiga suku | [Mekanik](mechanic-three_quarter.png) | [Bertopeng](masked-three_quarter.png) | 922 × 1440 |
| Potret hadapan | [Mekanik](mechanic-portrait.png) | [Bertopeng](masked-portrait.png) | 1280 × 1280 |
| Wireframe | [Mekanik](mechanic-wireframe.png) | [Bertopeng](masked-wireframe.png) | 1382 × 2160 |
| Pencahayaan showcase | [Mekanik](mechanic-showcase.png) | [Bertopeng](masked-showcase.png) | 1075 × 1680 |
| Potret tiga suku | [Mekanik](mechanic-beauty.png) | [Bertopeng](masked-beauty.png) | 1280 × 1280 |

## Perbandingan A1 dengan Fasa 003.2

| Semakan | Mekanik | Bertopeng |
|---|---|---|
| Siluet dan kostum | [Hadapan](mechanic-compare-front.jpg) | [Hadapan](masked-compare-front.jpg) |
| Wajah, hud dan bahan | [Potret](mechanic-compare-portrait.jpg) | [Potret](masked-compare-portrait.jpg) |
| Geometri dengan bahan dan cahaya seragam | [Bahan neutral](mechanic-compare-clay.jpg) | [Bahan neutral](masked-compare-clay.jpg) |

A1 di kiri dan hasil terkini di kanan. Helaian warna menggunakan [PNG A1 tersimpan](../a1) dan render baharu dengan sudut serta medan kamera ortografik yang setara. Pencahayaan bahan berubah dalam 003.2, termasuk bayang jatuh. Untuk mengasingkan perubahan bentuk, [model lama](control/a1) dan [model refined](control/refined) turut dirender dengan bahan neutral, arah cahaya, kamera, lapan sampel dan resolusi 614 × 960 yang sama. Latar dan tapak showcase hanya wujud semasa render.

### Penilaian visual

- **Wajah dan rambut.** Iris ambar, kening tirus dan helaian panjang di sebelah kanan Hana kekal jelas. Bayang rambut kini jatuh pada dahi dan pipi. Leher mempunyai peralihan warna di bawah dagu. Sanggul rendah dan lingkaran rambut longgar kelihatan dari sisi. Hujung hidung masih tajam dalam profil. Bayang pipi dan hidung agak tegas pada potret cahaya sisi.
- **Pakaian mekanik.** Lipatan lebih jelas menghala ke kerongsang bersegmen. Lipatan V di belakang dan jahitan but lebih mudah dibaca. Jatuhan panjang kain kelihatan lebih menegak dan sempit daripada beberapa lukisan. Ada ruang kecil di antara kolar tinggi dan jubah pada sudut tiga suku yang perlu dinilai.
- **Pertempuran.** Hud berjahit membingkaikan visor V ambar. Tiga plat gangsa melengkung di bahu kanan kelihatan berasingan. Hujung perisai masih menonjol tinggi dekat kolar. Bahagian belakang kain gelap kurang jelas berbanding bahagian hadapan.
- **Bahan.** Jalur cahaya tersendiri untuk rambut, kulit, kain dan logam menggunakan normal permukaan, sudut pandangan serta oklusi setempat. Untuk pemindahan kemudian, simpan warna bucu `Underjaw`, ambang jalur, arah cahaya dan warna pelepasan visor. Kesetaraan shader dalam Godot belum diuji.
- **Had rujukan.** [Lima helaian founder](../../references.md) dianalisis daripada mesej. Fail tunggal Anchor Reference A tidak ditemui. Kesepadanan tepat dengan gambar itu dan taraf akhir produksi belum disahkan.

## Ekspresi statik

[![Enam keadaan wajah mekanik](expressions.jpg)](expressions.jpg)

[Neutral](expressions/Basis.png) · [Fokus](expressions/Focused.png) · [Tekad](expressions/Determined.png) · [Tenang](expressions/Calm.png) · [Kelip](expressions/Blink.png) · [Bukaan mulut](expressions/Mouth.png)

Mekanik mempunyai Basis dan lima shape keys. Audit meliputi neutral bersama sepuluh nilai dari 0.1 hingga 1.0 bagi setiap key secara berasingan. Kesemua **51 keadaan** lulus semakan koordinat, luas segi tiga dan persilangan kontur. Luas minimum ialah 2.1384 × 10⁻⁷ cm². Ujian pertengahan mengesan persilangan bibir pada Mouth 0.5 dan sambungan bayang mata pada Determined 0.7 sebelum pembetulan. Bentuk mulut tertumpu pada kontur luaran. Calm dan Blink hampir serupa pada saiz kecil. Gabungan serentak beberapa key dan deformasi dengan rangka belum diuji. Varian bertopeng tiada shape keys wajah seperti A1.

## Audit teknikal

| Metrik | Mekanik | Bertopeng |
|---|---:|---:|
| Saiz fail Blender dalam bait | 2,092,163 | 1,272,987 |
| Objek termasuk kamera dan lampu | 258 | 267 |
| Mesh | 164 | 158 |
| Lengkung | 92 | 107 |
| Material digunakan | 63 | 51 |
| Bucu mesh asas | 72,559 | 43,255 |
| Segi tiga mesh asas | 124,264 | 74,660 |
| Bucu selepas modifier dan penukaran lengkung | 99,917 | 74,789 |
| Segi tiga selepas penilaian | 179,224 | 137,344 |
| Segi tiga A1 selepas penilaian | 167,332 | 131,116 |
| Tepi sempadan terbuka | 18,532 | 10,942 |
| Bucu terasing, A1 → kini | 2 → 0 | 2 → 0 |
| Tepi dikongsi lebih dua muka, A1 → kini | 2 → 0 | 2 → 0 |
| Segi tiga di bawah 10⁻⁸ cm², A1 → kini | 198 → 0 | 0 → 0 |
| Pasangan segi tiga bersilang dalam permukaan bersambung, A1 → kini | 397 → 0 | 865 → 0 |
| Pasangan segi tiga bersilang antara bahagian terpisah dalam objek sama | 22,915 | 1,623 |
| Pasangan objek yang bersentuhan | 594 | 602 |
| Pasangan segi tiga bersilang antara objek | 75,670 | 64,297 |

**Tafsiran audit.** [Skrip audit](../../src/audit.py) menggunakan geometri dinilai pada kedudukan rehat. Ujian BVH bagi objek yang sama mengecualikan segi tiga yang berkongsi bucu. Semakan mengasingkan persilangan dalam satu komponen bersambung daripada sentuhan antara komponen. Sifar persilangan dalam komponen bersambung tidak menjamin semua lapisan bebas clipping. Sebahagian permukaan terbuka membentuk kontur mata dan bibir, jalur pantulan rambut, hujung jahitan dan bahagian belakang topeng. Tiada tepi tanpa muka, orientasi tepi dalaman bercanggah, indeks bahan tidak sah atau kebergantungan fail tekstur luaran dikesan.

Sentuhan yang paling banyak melibatkan rambut dengan kulit kepala, sanggul dengan rambut yang disapu ke belakang, lapisan jubah pertempuran dan tali dengan lubang but. Sebahagiannya diperlukan untuk pemasangan. Pengelasan manual semua pasangan dan ujian gerakan belum dibuat. Lipatan berhampiran bahu, pengikat dada dan jahitan perlu diperhatikan ketika ujian deformasi dibenarkan.

**Bukti asal** · [Audit mekanik A1](control/mechanic.json) · [Audit bertopeng A1](control/masked.json)<br>
**Bukti refined** · [Audit mekanik](mechanic.json) · [Audit bertopeng](masked.json) · [Petikan log Blender](render.log) · [SHA-256](../../SHA256SUMS)

### Bajet geometri selepas kelulusan

Kedua-dua master melebihi sasaran awal showcase 100,000 segi tiga. Jubah dan aksesori bahu menyumbang 51,340 segi tiga pada mekanik dan 50,236 pada pertempuran. Rambut mekanik menggunakan 38,208 segi tiga. Tiada pengurangan agresif pada master.

| Sasaran percubaan | Segi tiga | Kaedah dicadangkan |
|---|---:|---|
| Showcase | ≤100,000 | Buat salinan untuk retopologi. Pindahkan jahitan, urat rambut dan butiran kecil kepada tekstur. Pelihara kelopak, profil, jari dan tepi kain. |
| LOD 0 | 15,000–30,000 | Gabungkan permukaan mengikut bahan, bina atlas dan ringkaskan lengkung but serta bahagian terlindung. |
| LOD 1 | 8,000–15,000 | Kumpulkan helaian rambut dan lipatan kecil. Kekalkan garis luar sanggul, perisai dan jubah. |
| LOD 2 | 3,000–8,000 | Kekalkan siluet isometrik, visor, warna bahu dan kerongsang. Semak keterbacaan pada peranti sebenar. |

### Asal fail dan pengesahan

- Cabang `phase-003-hana` mengekalkan [mekanik asal](../../models/mechanic.blend) dan [bertopeng asal](../../models/masked.blend) daripada `9df7991871e268c5a6347a4ac0d58c3e2dc98a1f`. Model refined terkini berada pada `ba922d42feb8f225f65d55a40d09728e0a2dbd79`. Pelarasan terakhir melonggarkan lipatan di ketiak dan kerongsang, menambah ketepatan lengkung kelim serta mengecilkan bahagian dalam gelung sanggul.
- `d28538ec86362618cb37227caad9ef5e30cba4d3` menyimpan 18 render utama, empat kawalan neutral, enam ekspresi statik dan tujuh helaian JPEG. Petikan log menyenaraikan input, output dan masa simpan daripada 13 sesi Blender dengan laluan relatif. Semua 35 fail imej berjaya dinyahkod. Sesi sambungan hanya menyusun helaian daripada PNG yang sudah tersedia.
- Kedua-dua master daripada klon bersih GitHub dibuka dalam Blender 4.3.2 dengan autoexec dimatikan. SHA-256, jenis dan jumlah objek serta senarai shape keys sepadan dengan JSON. Semak salinan dari `art/hana` menggunakan `sha256sum --check SHA256SUMS`. Manifest mengecualikan dirinya sendiri.
- [studio.py](../../src/studio.py) mengasingkan simpanan refined daripada model asal. [presentation.py](../../src/presentation.py) mengurus pencahayaan dan wireframe, manakala [proof.py](../../src/proof.py) menghasilkan kawalan dan ekspresi. [review.sh](../../src/review.sh) menyimpan tetapan untuk menghasilkan semula bukti. Mod `plates` hanya menyusun imej.
- Persekitaran Cloud mempunyai had 4 teras CPU, RAM 32 GiB dan kira-kira 54 GiB ruang kosong semasa semakan. Render Cycles menggunakan CPU. Tiada pembelian, Git LFS, perkhidmatan berbayar atau larian GitHub Actions dimulakan. Baki kredit akaun tidak dapat disahkan kerana akses bil GitHub ditolak dengan HTTP 403.
- Status kekal pada semakan visual. Rigging, animasi, VFX, gameplay, integrasi Godot, pelaksanaan LOD dan ujian prestasi Android belum dimulakan untuk Hana.
