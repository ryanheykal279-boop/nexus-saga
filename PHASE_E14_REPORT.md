# NEXUS SAGA · E14 · Technical Foundation

**Semakan founder** · [APK ARM64](https://raw.githubusercontent.com/ryanheykal279-boop/nexus-saga/d29b25cb9c58149a16b1ce42b532802a0d163cfb/release/E14/NEXUS-SAGA-E14-arm64-debug.apk) · [Cara pasang](RUN_E14.md) · [Galeri Godot](review/E14/) · [Audit 13 sistem](NEXUS_SAGA_PRODUCTION_READINESS.md)

E14 mengurangkan bilangan panggilan lukisan bagi kelima-lima keadaan ujian. Masa bingkai berkurang dalam empat keadaan. **Letupan Mirror Feint masih berisiko** kerana masa bingkai meningkat walaupun draw calls turun. Tiada pengukuran GPU telefon.

## Perbandingan E13 → E14 High

[Profil E13](review/E14/baseline/profile.jsonl) dan [profil E14](review/E14/high/profile.jsonl) menggunakan [skrip sama](tests/e14/audit.gd). Godot 4.7.2 Compatibility, OpenGL llvmpipe Cloud, 1280 × 720, resolusi 100%, MSAA 2×. Skrip mengunci posisi hero dan kamera, memanaskan lima bingkai dan merekod 12 bingkai bagi setiap keadaan simulasi tetap. FPS ialah 1000 dibahagi masa purata bingkai dalam ms. Pemacu tidak menyokong pertukaran VSync. Sampel pendek ini terdedah kepada perubahan beban CPU Cloud.

| Keadaan | Draw calls | Primitif termasuk UI | ms/bingkai | FPS Cloud | Memori video MiB |
|---|---:|---:|---:|---:|---:|
| Gelombang minion | 776 → 564 | 275,513 → 256,152 | 964.48 → 557.65 | 1.04 → 1.79 | 68.30 → 71.09 |
| Marisa | 759 → 548 | 253,967 → 241,636 | 1094.62 → 574.48 | 0.91 → 1.74 | 68.55 → 71.34 |
| Marisa + klon | 792 → 581 | 426,549 → 414,218 | 968.09 → 757.23 | 1.03 → 1.32 | 68.55 → 71.34 |
| Klon + letupan | 793 → 582 | 427,341 → 415,010 | 677.24 → 1035.24 | 1.48 → 0.97 | 68.58 → 71.37 |
| Hana | 434 → 411 | 119,842 → 90,147 | 679.95 → 623.34 | 1.47 → 1.60 | 62.79 → 61.93 |

- Letupan menggunakan 211 panggilan kurang (26.6%). Masa meningkat 52.9%. Adegan ini menindihkan letupan pada klon untuk mengukur beban puncak. Kedua-dua versi mengekalkan 134 kuad kesan dan tiga tanda tanah. Klon sendiri menambah 33 panggilan dan 172,582 primitif. Tekstur sewaktu letupan turun dari 31.50 kepada 31.42 MiB, memori statik 58.99 kepada 58.96 MiB, tetapi memori video naik 2.79 MiB. Mesh terbitan menambah sumber ketika model asal juga dimuatkan.
- Eksperimen pengasingan tiga bingkai tanpa HUD semasa klon aktif menjimatkan 440 panggilan pada E14. Tanpa dedaun, 25. HUD dan dedaun kekal dalam permainan. Kos HUD wajar diukur pada telefon.
- Purata 90 langkah simulasi termasuk penyediaan paparan turun dari 3.78 kepada 1.18 ms. Ketika klon aktif, pemasa viewport CPU mencatat 1,334.49 → 853.50 ms dan GPU 1,383.09 → 874.52 ms. llvmpipe melaksanakan kerja grafik pada CPU. Pemasa ini boleh bertindih dan melebihi selang bingkai. Jangan jumlahkan atau gunakan untuk menganggar FPS Android.

## Aset, gerakan dan peranti

**Marisa.** [Aset berasingan](e14/render/marisa_costume.res) menggabungkan 197 bahagian serasi menjadi 14 kumpulan bahan, termasuk 80 bahagian trim emas dan loceng. Permukaan badan 245 → 62, bersama gelang pemilihan 246 → 63. Geometri kekal 99,810 bucu dan 172,294 segi tiga. [Semakan](review/E14/parity/geometry.log) mengekalkan UV, indeks, pemberat, bahan, 119 bentuk wajah, 53 tulang dan tujuh klip. Perbezaan maksimum selepas pembungkusan normal 0.000130 dan tangen 0.000093 dibundarkan ke atas. [Empat pose](review/E14/parity/run.log) diuji pada kamera sepadan. Idle, Walk dan SkillCast1 berbeza maksimum satu aras saluran. Run mempunyai 12 daripada 3,686,400 saluran melebihi tiga aras, maksimum 14. Tiada kecacatan identiti yang jelas pada sampel ini. Laluan asal tersedia jika susun atur tidak sepadan. Klon menggunakan penggabungan E12 sedia ada.

**Medan dan objek.** [Tanah dan tumbuhan](review/E14/land.md) ditapis mengikut kamera. Hana menggunakan LOD permainan sedia ada. [Kumpulan guna semula](review/E14/pool.md) meliputi minion, projektil dan kesan. Model menara, minion dan raksasa sementara kekal. Tiada reka bentuk semula atau suara sintetik.

**Kawalan.** [Ujian gerakan](review/E14/motion.md) meliputi kayu ria analog, tiga sentuhan, pemilikan input, pembatalan, kunci sasaran, impak dan kamera. Marisa menggunakan peralihan Idle, Walk dan Run dengan ambang berbeza untuk naik dan turun kelajuan. Hana masih tiada rig tubuh dalam arena. Empat kemahiran dan pasif Marisa kekal.

## Empat pratetap

[Ujian Carnival](review/E14/presets/run.log) menggunakan masa simulasi 15.7 s dan kamera sama. Ukuran memori ialah bacaan enjin bagi seluruh paparan. Had FPS ialah tetapan enjin. Ujian tangkapan mengawal langkah masa dan tidak mengukur FPS permainan.

| Tahap | Resolusi 3D | Had FPS | MSAA | Atlas medan | Draw calls | Memori tekstur MiB |
|---|---:|---:|---:|---:|---:|---:|
| Low | 65% | 30 | Mati | 128 | 566 | 20.28 |
| Medium | 80% | 60 | Mati | 192 | 570 | 21.84 |
| High | 100% | 60 | 2× | 288 | 574 | 31.46 |
| Ultra | 100% | 60 | 4× | 384 | 578 | 45.61 |

Bayang tanah, tekstur medan, perincian dan ketumpatan kesan boleh diubah secara bebas. UI kekal pada resolusi asal. **Tetapan → Grafik → Diagnostik** memaparkan purata dan FPS semasa, masa bingkai, draw calls, anggaran segi tiga 3D, memori statik enjin dan pratetap. [Ujian paparan GL](review/E14/tests/meter_gl.log) dan [ujian tetapan](review/E14/tests/e14_graphics.log) lulus.

## Bukti regresi dan batasan

- E12 lulus [69 scene](review/E14/tests/e12_verify.log), [108 pertempuran](review/E14/tests/e12_combat.log), [12 penggantian aset](review/E14/tests/e12_replacements.log) dan [21 semakan akhir](review/E14/tests/e12_smoke.log). Salinan ujian terakhir menunjuk terus ke scene pemilihan E12 kerana titik masuk aplikasi kekal E13.
- [205 semakan E13](review/E14/tests/e13_flow.log) meliputi 20 skrin, kedua-dua hero, jeda, kemenangan, kekalahan, ulang main dan navigasi. Empat bentuk paparan menggunakan takuk simulasi.
- E14 lulus 27 semakan input, 33 penggunaan semula, 20 grafik dan ujian medan serta diagnostik. [12 pertukaran scene](review/E14/tests/e14_lifecycle.log) kembali kepada tiga nod, sifar nod yatim dan pertambahan memori statik 11,932 bait dari kitaran pertama ke keempat. Ketahanan sesi panjang belum disahkan.
- [Pek setempat](review/E14/content.md) lulus 38/38, termasuk keserasian versi, SHA-256, kegagalan dan pemulihan luar talian. Lapan ZIP dalam tujuh kategori berjumlah 520,156 bait. Ujian 1,280 MiB hanya menggunakan indeks simulasi.
- [Integriti](review/E14/integrity.txt) meliputi fail asal dan cabang terdahulu. [Pemulihan](review/E14/RECOVERY.md) menjelaskan mengapa log awal separa tidak digunakan untuk angka prestasi.

## Pengedaran Android

APK asal daripada sesi terhenti dipulihkan tanpa eksport semula. [Manifest](review/E14/android/manifest.txt) mengesahkan com.neoframestudio.nexussaga, 0.14.0-debug (114), ARM64 sahaja, API minimum 24. [Pengesahan](release/E14/verification.txt) dan [log data APK](review/E14/android/packed.log) mengesahkan tandatangan v2/v3, sijil sama dengan E13, 443 entri, ujian Combat 46/46 dan Arena 21/21, 205 semakan pada Godot desktop dan simpan/pulih tetapan dalam dua proses. [ADB](review/E14/android/adb.txt) tidak menemui peranti. Pemasangan, naik taraf E13, latensi sentuhan, suhu dan FPS telefon belum diuji.

Fail di commit d29b25c berjaya dimuat turun dari GitHub tanpa sesi log masuk menggunakan curl dengan pengecam Chrome Android. HTTP 200, application/octet-stream, 44,269,556 bait. Perbandingan bait demi bait dan ujian CRC ZIP lulus. [SHA-256](release/E14/SHA256SUMS) ialah `901101edf371f511eeb18a95e05ef917505307817621991a250698e28a9e259c`. Ini mengesahkan pautan dan integriti fail dari Cloud. Ujian Chrome fizikal masih diperlukan.
