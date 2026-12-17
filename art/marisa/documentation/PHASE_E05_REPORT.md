# MARISA_001 · E05 · Rig humanoid dan ekspresi

**Lulus teknikal bagi keadaan yang diuji.** Model tersimpan pada pose neutral dengan semua pelaras pada sifar. Kelulusan artistik dan keputusan seterusnya kekal pada pengasas.

[Blender v001](../models/MARISA_001_E05_rig_v001.blend) · [Struktur rig](RIG_STRUCTURE.md) · [Pelaras wajah](FACIAL_SHAPE_KEYS.md) · [Ujian deformasi](DEFORMATION_TESTS.md) · [Isu terbuka](KNOWN_ISSUES.md)

![Helaian ekspresi](../review/E05/expression_sheet.png)

## Asas yang dikekalkan

Cabang `phase-004-marisa` pada commit awal `3017ca1de132b3f3a9c4e67c9de902ccebc380e4`. Sebelum kerja, model D04, ZIP D04, 192 entri manifest dan CRC arkib lulus pemeriksaan. Semua keluaran di bawah art/marisa. Kos tambahan RM0. Tiada imej rujukan asal diterbitkan.

| Fail | Bait | SHA-256 |
|---|---:|---|
| MARISA_001_D04_materials_v001.blend | 5,358,488 | `2edda2408dc5c082dfbba29d75cd716bd9381ea9b93340d02b9253d534974da3` |
| MARISA_001_E05_rig_v001.blend | 22,463,245 | `9ee53b27619ac03a64c5b5417952910f459bb6387f771a7d241cedac0af82675` |

Wajah dan senyuman rehat, nisbah 6.5 kepala, tanda pipi, lima lapisan rambut, topi dan kostum D04 dikekalkan. Tanduk dan seluar polos di kanan Marisa, corak dam di kiri. Geometri serta UV asal, urutan poligon, slot bahan, 28 bahan dan 9 kumpulan shader sepadan dengan D04. Semua 236 mesh berada dalam adegan, dengan 88,800 bucu dan 172,294 segi tiga selepas modifier. Model asal A02 hingga D04 kekal berasingan.

## Hasil teknikal

| Ujian | Dapatan |
|---|---|
| Buka semula menggunakan Blender 4.3.2 | Rig boleh dipilih dan masuk Pose Mode. Semua 35 induk atau akar sepadan dengan definisi. Tiada sumber luaran. |
| Ikatan | 203 mesh berpemberat dan 33 objek mengikut tulang secara tegar. Jumlah pemberat lulus bagi setiap bucu yang dipacu modifier. |
| Ekspresi | 16 bentuk utama termasuk Neutral, 15 pelaras, 71 pemacu dan 86 blok pada 15 mesh termasuk semua asas sokongan. |
| Topologi neutral | Sifar geometri tidak sah, bucu terasing, segi tiga sifar luas atau lilitan tidak konsisten. 4,600 tepi sempadan disengajakan diwarisi. |
| Ujian pose | 37 keadaan, sifar pasangan objek baharu dan sifar persilangan kendiri yang dikesan pada permukaan dipaparkan. 10 ujian lanjut pada badan tanpa topeng turut lulus. |
| Mata dan tanda pipi | Kedua-dua kelipan menukar sisi yang betul dalam render. Sampel pada mata bertentangan dan mulut tidak melebihi ambang perubahan 24 nilai saluran. Semakan transformasi mata serta tanda pipi lulus. |
| Pengekalan mandat | Sifar Action. Tiada animasi penuh, gameplay, integrasi Godot, LOD, optimasi akhir atau APK. |

## Galeri Blender

| Neutral | Hadapan | Sisi |
|---|---|---|
| ![Neutral](../review/E05/rig_neutral.png) | ![Rangka](../review/E05/rig_front.png) | ![Profil](../review/E05/rig_side.png) |

| Bahu | Siku | Lutut |
|---|---|---|
| ![Bahu](../review/E05/shoulder_test.png) | ![Siku](../review/E05/elbow_test.png) | ![Lutut](../review/E05/knee_test.png) |

| Rambut dan loceng | Tanah liat | Rangka dawai |
|---|---|---|
| ![Rambut](../review/E05/hair_control_test.png) | ![Clay](../review/E05/clay_deformation.png) | ![Wireframe](../review/E05/wireframe_rig.png) |

Potret berasingan tersedia untuk [Neutral](../review/E05/face_neutral.png), [Smile](../review/E05/smile.png), [Blink_L](../review/E05/blink_left.png), [Blink_R](../review/E05/blink_right.png) dan [Jaw_Open](../review/E05/jaw_open.png). Semua 14 render wajib dan satu helaian tambahan menggunakan Cycles. Paparan tulang dijana dalam adegan semakan sahaja. Lihat [ukuran dan SHA setiap imej](../review/E05/renders.json).

## Pemulihan dan keputusan

Baca [rekod peringkat](../review/E05/STAGES.md) dan [arahan pemulihan](../RECOVERY_INSTRUCTIONS.md). Bukti selepas pembungkusan dan hash ZIP diletakkan bersebelahan arkib dalam recovery di GitHub. Ujian neutral serta pose statik tidak menjamin keseluruhan julat pergerakan. Sebelum E06, nilai keterbacaan ekspresi, had pandangan mata dan kelegaan tabard. Tunggu arahan pengasas.
