# NEXUS SAGA · Hana · 003.4
**NEOFRAME STUDIO · HANA_001 · Sincerity · ALTERRA SAGA**

Dua master Blender tersedia untuk semakan founder. **Kelulusan visual masih terbuka.** Lihat [lima sudut neutral](review/05-rotation.jpg) untuk menilai siluet tanpa kesan pentas. Untuk memeriksa potongan baju dan bentuk perisai, bandingkan [tiga fasa](review/04-figure.jpg) dan [pembetulan bahu](review/10-shoulder.jpg).

[![Hana dalam dua kostum, render Blender Cycles](review/01-hero.jpg)](review/01-hero.jpg)

| Master | Fail Blender | PNG potret | PNG pentas | Audit |
|---|---|---|---|---|
| Mekanik | [4,260,722 bait](mechanic_0034.blend) | [Neutral](renders/mechanic-portrait.png) · [Sudut rendah](renders/mechanic-hero.png) | [Seluruh badan](renders/mechanic-stage.png) | [JSON D](mechanic_0034.json) |
| Harimau Malaya | [2,150,453 bait](masked_0034.blend) | [Neutral](renders/masked-portrait.png) · [Sudut rendah](renders/masked-hero.png) | [Seluruh badan](renders/masked-stage.png) | [JSON E](masked_0034.json) |

## Helaian keputusan

| Helaian | Perkara yang boleh diperiksa |
|---|---|
| [01 · Potret](review/01-hero.jpg) · [02 · Pentas](review/02-stage.jpg) | Cahaya tepi, keterbacaan muka, visor dan pemisahan warna kostum. Kamera dipilih mengikut sisi kerongsang atau perisai. |
| [03 · Wajah](review/03-portraits.jpg) · [04 · Seluruh badan](review/04-figure.jpg) | Dari kiri ke kanan, refined 003.2, 003.3 B, 003.3 C dan 003.4. |
| [05 · Lima sudut](review/05-rotation.jpg) · [06 · Profil, sanggul dan hud](review/06-detail.jpg) | Pandangan kiri dan kanan ditentukan dari sisi Hana. Lampu hadapan kekal semasa badan dilihat dari belakang. Lajur akhir 06 menggunakan lampu belakang. |
| [07 · Tiga arah lampu](review/07-light.jpg) · [08 · Belakang dan wireframe](review/08-surface.jpg) | Bayang pipi dan kilau gangsa semasa azimut berubah. Cahaya belakang tambahan memperlihatkan struktur jubah. Wireframe menggunakan segi tiga sebenar selepas pengubah, tanpa selubung dakwat. |
| [09 · Ekspresi](review/09-controls.jpg) | Panel akhir sengaja menunjukkan kegagalan di luar had. |
| [10 · Bahu](review/10-shoulder.jpg) | Kain dan jahitan yang menembusi gangsa sebelum dilaras. Kamera dan arah lampu sama. |

## Penilaian artistik

Perbandingan dengan ilustrasi berdasarkan [rujukan yang kelihatan dalam perbualan](references/README.md). Tiada fail lampiran asal dalam ruang kerja untuk dijajarkan, diukur semula atau diberikan SHA-256. Helaian di atas mengandungi render Blender sahaja. Perbandingan dengan ilustrasi adalah kualitatif.

| Rujukan | Unsur yang sepadan | Perbezaan yang masih kelihatan |
|---|---|---|
| Anchor A · 1000950631.png | Jambul menyapu ke kiri imej, iris ambar, sanggul rendah, kerongsang di kiri Hana, poket di kanan, but bertali. | Garis rahang lebih tajam, sanggul lebih padat dari sisi dan helaian belakang lebih teratur. Tepi jubah bahu jatuh lebih mendatar. Pinggang kurang berlekuk. |
| Anchor B · 1000951644.png | Hud menutup wajah, visor V ambar, tiga plat bahu kanan, tiga jalur di rusuk dan jubah sebelah kiri. Lipatan bawah hud menonjol dari sisi. | Puncak hud masih bulat dari hadapan. Tiga hujung plat disatukan dengan pengikat yang lebih lurus, lengkung jalur kurang menyerupai cakar pada ilustrasi. Jubah dari sisi terangkat lebih jauh dari betis. |
| Perincian 03 dan wajah 04 | Logam mempunyai kilau terputus, kulit dan kain dibezakan, topeng bersegi. Kening dan kelopak berubah antara Focused dan Determined. | Calm dan Blink hampir serupa dalam imej kecil. Pandangan profil mendedahkan kontur bibir yang sangat halus. |
| Pratonton 05 · 1000966058.png | Sudut rendah, cahaya tepi hangat dan kilau gangsa lebih jelas pada potret 01. | Helaian rambut dan kepelbagaian lipatan mikro masih kurang daripada ilustrasi. Pantulan perisai lebih lebar. Leher dan kepala kekal dalam pose rehat. Pose dan kecondongan kepala ilustrasi tidak ditiru melalui ubah bentuk kamera. |

Dalam 03 dan 04, B dan C lebih hampir antara satu sama lain berbanding perubahan kepada 003.4. Bayang pipi 003.4 lebih rata dan jalur leher kurang ketara. Tona jubah lebih berlapis dan tangan lebih rapat dengan pinggul. Pada 07, cahaya sisi 72° menghasilkan sempadan bayang yang agak lurus di pipi. Pada 05, cahaya hadapan menyukarkan bacaan jubah belakang. Helaian 08 mengekalkan pemeriksaan tambahan dari arah sebaliknya. Perubahan bahan, bentuk dan pose berlaku bersama. Perbandingan ini tidak mengasingkan sumbangan shader sahaja.

## Hasil teknikal

[Audit permukaan](inspection/README.md) · [Ujian ekspresi dan had](expressions/README.md) · [Bahan](MATERIALS.md) · [Bukti klon E](inspection/remote.txt) · [Manifest Hana](../../SHA256SUMS)

| Ukuran Cycles | Mekanik | Harimau Malaya |
|---|---:|---:|
| Mesh / lengkung tanpa selubung | 182 / 92 | 163 / 109 |
| Bucu tanpa selubung | 121,068 | 78,179 |
| Segi tiga tanpa selubung | 204,276 | 142,574 |
| Tambahan segi tiga garisan | 41,152 | 12,980 |
| Segi tiga keseluruhan | 245,428 | 155,554 |
| Bahan digunakan / peta imej terbenam | 73 / 7 | 55 / 1 |
| Kawalan ekspresi selain Basis | 5 | 0 |

- **Bahu dan hud.** Pemeriksaan sinar sebelum pembetulan mendapati lengan dan jahitan kanannya keluar di antara dua jalur gangsa. Selepas pembetulan, 0 daripada 96 pasangan perisai dan lengan bersilang. Selubung hud tiada persilangan dalam pulau yang sama. Ujian awal pada lipatan tambahan hud menemukan empat persilangan. Selepas lipatan dihadkan pada sisi hadapan, ujian lulus. Tujuh persilangan pada panel jubah dan lapan pada kelim juga hilang selepas pelarasan setempat.
- **Batas geometri.** Tiada bucu terasing, segi tiga di bawah ambang 10⁻⁸ cm² atau persilangan dalam pulau yang sama. Setiap master masih mempunyai 646 pasangan objek bersentuhan. Ada permukaan terbuka dan pertindihan antara lapisan, khususnya rambut dan kain. Kestabilan semasa deformasi badan belum diuji. Kedua-dua master melebihi sasaran eksperimen 100,000 segi tiga.
- **Batas UV.** Sebanyak 26 dan 27 lengkung menggunakan bahan yang meminta UV Tailor tanpa lapisan itu. Hujung atas kolar dan lilitan leher berisiko mengulang atlas. Semua mesh mempunyai UV yang diminta. Semua imej terbenam dapat dibaca dan digunakan.
- **Ekspresi mekanik.** 51 keadaan individu termasuk neutral dan 62 pasangan sah lulus. Daripada 18 pasangan melebihi had, 11 gagal dan 7 lulus. Jumlah Focused, Determined, Calm dan Blink mesti ≤ 1. Mouth bebas dalam julat 0 hingga 1. Semua kawalan bermula pada 0 dan masing-masing terhad kepada 1. Blender tidak mengehadkan jumlah secara automatik. Calm 1 + Blink 1 menghasilkan 197% anjakan penutupan mata.
- **Liputan.** Kesemua 350 campuran sah pada grid 0.25 diuji terus. Grid 0.1 meliputi 11,011 campuran melalui 1,683 penilaian langsung dan pengasingan geometri mata dan bibir yang disahkan. Tiada kegagalan dalam kedua-dua grid. Ini tidak membuktikan setiap nilai berterusan antara sampel. [Keputusan mentah](expressions/results.json) menyimpan juga kes yang gagal.

## Sumber dan pengulangan

E dibina dari `b85915f732b1cdb8b45496777bb35be631b68493` dengan `src/build.py`, `tiger.py`, `hood_fit.py`, `battle_trim.py` dan pelarasan material pada `bronze.py` serta `npr.py`. `ink.py` menggunakan pembetulan tengkuk daripada pemulihan. Master D dan 17 PNG asal dikekalkan. Untuk pembinaan E gunakan `./run.sh masked --save` hanya dalam salinan kerja tanpa master destinasi. Pembina menolak penulisan ganti.

Klon GitHub berasingan pada `cfe663c541ba631624295754e89863865f284fc7` lulus semakan 266 entri SHA-256. Kedua-dua model dibuka semula dengan Blender 4.3.2, skrip automatik dimatikan. JSON hasil pemeriksaan sepadan bait demi bait. Ulang semakan daripada direktori ini dengan `./verify_remote.sh` pada klon baharu.

- E menyimpan [tiga PNG](checks/E/). F menyimpan [37 PNG](renders/) termasuk empat kawalan seluruh badan daripada master B/C 003.3 dan tujuh ujian ekspresi statik. Sepuluh helaian JPEG menggabungkan imej tanpa retouching. Sumber lama termasuk [D](checks/D/), [kawalan 003.2](../0033/control/), [badan 003.2](../../review/refined/), [B](../0033/B/) dan [C](../0033/C/).
- Potret kawalan menggunakan medan ortografik 44 cm dan 1024 × 1024 px. Badan menggunakan 190 cm. Bukti D hadapan, belakang dan tiga suku digunakan semula pada tinggi 960 px. Badan baharu setinggi 1440 px. Potret pentas setinggi 1600 px, seluruh badan pentas dan wireframe 1800 px. Potret dan badan pentas menggunakan 16 sampel. Imej neutral baharu menggunakan 8 sampel. Pencahayaan pentas disesuaikan mengikut bahan setiap varian. Gunakan 03–05 untuk perbandingan terkawal.
- `./review.sh` dan `./proofs.sh` menggunakan master sedia ada dan melangkau PNG yang sudah wujud. `./plates.sh` memerlukan ImageMagick dan DejaVu. [Skrip studio](src/theatre.py) membina latar, pentas dan cahaya tepi sementara dalam Blender. Tiada perubahan studio disimpan pada master.
- Komputer Cloud mempunyai had 4 CPU, RAM 32 GiB dan sekitar 60 GiB ruang kosong sewaktu mula. Baki penggunaan Codex tidak dipaparkan dan API bil GitHub memulangkan HTTP 403. Tiada Actions, LFS atau perkhidmatan berbayar digunakan. Tiada ujian Godot atau Android dalam semakan ini.

**Menunggu keputusan founder** tentang wajah dan sanggul, bentuk hud dan jalur gangsa, serta kesetiaan jubah kedua-dua varian kepada Anchor A dan B. Tiada pembangunan lanjut dimulakan.
