# MARISA_001 · D04 · Bahan dan asas shader anime

**Lulus teknikal untuk semakan pengasas dalam pose neutral.** Buka [fail Blender](../models/MARISA_001_D04_materials_v001.blend) dan gunakan F12 dalam Cycles. [Palet](MATERIAL_PALETTE.md) menunjukkan warna asal dan [nota shader](ANIME_SHADER_NOTES.md) menerangkan kawalan yang boleh disunting.

![Wajah, iris, tanda pipi dan cahaya rambut](../review/D04/face_material_closeup.png)

## Asas dan hasil

Cabang `phase-004-marisa` bermula pada `9e93c00756ebb3eed1a771516cfb1c39673eb7fd`. Semakan 164 entri manifest, hash model serta ZIP 003R dan CRC arkib lulus sebelum suntingan. Semak [peringkat kerja](../review/D04/STAGES.md). Semua perubahan repositori berada dalam art/marisa. Model A02, 002B, 002C, D03R, 003R Clean dan arkib lama dikekalkan.

| Fail | Bait | SHA-256 |
|---|---:|---|
| MARISA_001_D03R_clean.blend | 5,288,650 | `8a393322525b01a03def944cf4cf35caa8234aec0f5d16bb1eb8dcb0362980ed` |
| MARISA_001_D04_materials_v001.blend | 5,358,488 | `2edda2408dc5c082dfbba29d75cd716bd9381ea9b93340d02b9253d534974da3` |

D04 menggunakan 28 bahan dan sembilan kumpulan nod. Kulit tiga tona mengekalkan bayang hangat di bawah poni. Empat variasi rambut dengan jalur sorotan berarah meliputi lima lapisan. Kain ungu dan gading menggunakan kawasan warna asal. Kulit kasut lebih berkilau daripada fabrik. Emas pada loceng, bahu dan kemasan berkongsi kawalan pantulan. Garis kelopak, pupil dan pantulan boleh dilaras berasingan. Tiada imej rujukan disertakan.

## Semakan artistik

| Panduan pengasas | Pemerhatian dalam render sebenar |
|---|---|
| R01 · 1000968538.png | [Depan](../review/D04/front_material.png), [sisi kanan](../review/D04/side_material.png) dan [belakang](../review/D04/back_material.png) mengekalkan anatomi 6.5 kepala serta asimetri yang diluluskan. Tanduk dan seluar kanan Marisa polos, sebelah kiri bercorak. |
| R02 · 1000968579.png | [Potret](../review/D04/face_material_closeup.png) menunjukkan pupil bujur menegak, iris ungu dengan dasar cerah, pantulan putih, lengkung kanan dan wajik kiri tanpa titik baharu. Pipi, batang hidung dan dagu menerima bayang lembut. Senyuman kecil kekal. |
| R03 · 1000968580.png | [Rambut](../review/D04/hair_material_closeup.png) menggunakan kamera tiga suku dengan topi disembunyikan untuk render itu sahaja. Arah sorotan memisahkan poni dan helaian sisi. Warna pada puncak rambut menghampiri putih apabila dilihat tanpa topi. |
| R04 · 1000968583.png | [Kostum](../review/D04/costume_material_closeup.png) dan [emas](../review/D04/gold_material_closeup.png) menunjukkan lipatan gading, kemasan emas, petak dam dan celah gelap loceng. Petak masih menyempit mengikut bentuk hujung tanduk asal. |
| R05 · 1000968587.png | [Tiga suku](../review/D04/three_quarter_material.png) dan [MOBA](../review/D04/moba_scale.png) mengekalkan kontras ungu, gading dan tabard magenta. Pada tinggi watak 229 px dalam bingkai 420 × 300, dua tanduk dan pembahagian kaki jelas. Topi melindungi sebahagian wajah dari sudut tinggi. Tanda pipi dan garis mata sukar dibaca pada jarak ini. |

| Bahan | Tanah liat | Siluet |
|---|---|---|
| ![Tiga suku](../review/D04/three_quarter_material.png) | ![Tanah liat](../review/D04/clay_comparison.png) | ![Siluet](../review/D04/silhouette.png) |

![Kamera tinggi pada saiz semakan](../review/D04/moba_scale.png)

## Bukti teknikal

- **Blender 4.3.2** membuka fail dalam proses baharu dengan autoexec dimatikan. 28 bahan mempunyai pengguna pada poligon, slot terisi, keluaran Surface bersambung, tiada pautan nod tidak sah, pustaka atau imej luar. Kesemua 13 peranan warna dipadankan melalui soket sebenar. [Semakan bahan dan cap jari objek](../review/D04/verified.json).
- **Identiti dan geometri**. Cap jari 236 mesh sebelum serta selepas modifier sepadan dengan 003R. Perbandingan meliputi bucu, sisi, turutan gelung, transformasi, kelicinan, UV dan indeks bahan. Kesemua medan [audit geometri](../review/D04/geometry.json) sepadan dengan [003R](../review/003R/after.json) selepas mengecualikan SHA fail. 88,800 bucu dan 172,294 segi tiga dinilai. Sifar muka sifar luas, bucu terasing, lilitan tidak konsisten atau geometri tidak sah. 4,600 tepi sempadan dan 518 pasangan sentuhan asal kekal termasuk 515 pasangan lapisan, dua telinga pada badan dan sambungan lengkung pipi. Tiada persilangan kendiri yang dikesan oleh audit. Enam permukaan checker mempunyai sifar kuad UV terbalik atau runtuh.
- **Render**. Kesemua 11 PNG dapat dibuka. [Resolusi, saiz, SHA-256, sampel warna dan ukuran bingkai](../review/D04/renders.json) diuji secara berasingan. Siluet hadapan 864 × 1440 sepadan dengan 003R pada setiap piksel RGB. Topeng R di bawah 128 merangkumi 375,398 piksel. Bacaan median 7 × 7 pada empat kawasan kulit melebihi 150 setiap saluran. Semakan visual potret tidak menemui bayang hitam pada kulit. Keputusan terhad kepada sudut dan keadaan studio yang diuji.
- **Pemulihan**. Gunakan [arahan pemulihan](../RECOVERY_INSTRUCTIONS.md). Fail `recovery/Marisa_D04.zip.sha256` dan `recovery/D04_RESTORE.md` di cabang penerbitan merekodkan hasil selepas pembungkusan. Manifest dalaman merangkumi kandungan ZIP sendiri. Manifest dalam Git turut meliputi ZIP dan rekod sejarah.

## Pintu kelulusan

Semak [isu terbuka](KNOWN_ISSUES.md) sebelum menerima bahan. Belum ada ujian pergerakan, enjin permainan atau prestasi telefon. Tiada rig, shape key, animasi, LOD atau eksport. E05 menunggu arahan pengasas.
