# NEXUS SAGA · MARISA_001 · E06

**Rig v001 lulus ujian teknikal dalam Blender 4.3.2.** Semak [20 pose](../review/E06/poses_sheet.png), [42 sampel daripada tujuh klip](../review/E06/clip_sheet.png) dan [lapan potret](../review/E06/face_sheet.png). Lihat khususnya bengkok lutut, pangkal lengan dan perbezaan Thinking dengan Determined.

## Identiti dan bahan

| Ukuran | Hasil |
|---|---|
| Cabang | phase-004-marisa |
| Commit E05 | d4c3da64083849353f08311421b4f20b8377e685 |
| SHA-256 Blender E05 | 9ee53b27619ac03a64c5b5417952910f459bb6387f771a7d241cedac0af82675 |
| SHA-256 ZIP E05 | e10d51b42168a55b699c123e4c6bb60d72774d45beeec93b0e106fc825c23ec1 |
| [Blender E06](../models/MARISA_001_E06_rig_refined_v001.blend) | 22,872,282 bait |
| SHA-256 Blender E06 | 5976161bbe1f4cd195404f5096702f18d02e69bd5de08ee87511c6d38d692072 |
| Mesh | 236 objek. Geometri asas 179,734 bucu dan 352,692 segi tiga |
| Paparan selepas modifier | 88,800 bucu dan 172,294 segi tiga |
| Rig | 35 tulang asal dan 18 baharu. Empat rantai IK, empat pole dan sepuluh kawalan jari |
| Muka | 16 keadaan utama, 86 blok bentuk termasuk asas. Semua koordinat bentuk sepadan dengan E05 |
| Bahan | 28 bahan dan 9 kumpulan shader sepadan dengan D04 dan E05 |
| Gerakan | 7 Action ujian, 8.8 saat, 20 fps. Tiada Action aktif semasa dibuka |
| Kebergantungan luar | Tiada |

Perbandingan data meliputi bucu, topologi, UV, indeks bahan, sambungan nod, tetapan dan ramp warna. Ralat kedudukan neutral selepas modifier tidak melebihi 0.000124 mm. Nisbah 6.5 kepala, pupil bujur, lengkung ungu kanan, wajik magenta kiri, lima lapisan rambut, tanduk kanan polos dan kiri berpetak serta seluar dalam susunan yang sama dikekalkan.

## Pengesahan

- [Bukti rig](../review/E06/verify.json) meliputi FK, IK, pengaruh separuh, pole, hierarki, jumlah pemberat, ekspresi dan kitaran. Keempat-empat rantai mencapai sasaran pada pengaruh penuh dengan ralat di bawah 0.01 mm.
- [Geometri neutral](../review/E06/geometry.json) mengekalkan 4,600 tepi terbuka lapisan asal dan 518 pasangan sentuhan. Tiada mesh tidak sah, bucu terpencil, normal bercanggah atau segi tiga luas sifar. Jarak anggaran terdekat antara rambut dan kulit 1.464 mm, rambut dan topi 3.017 mm, pakaian dan kulit terdedah 3.424 mm.
- [Audit](ADVANCED_DEFORMATION_TESTS.md) meliputi 40 keadaan statik dan kesemua 183 bingkai termasuk hujung klip. Tiada pasangan objek bersilang baharu atau persilangan kendiri dikesan. Semakan tambahan badan penuh tanpa Mask meliputi 28 keadaan serta 183 bingkai.
- [Bukti render](../review/E06/renders.json) menyenaraikan saiz dan SHA-256 bagi 20 PNG individu dan tiga lembaran. Fail PNG dihasilkan dalam Cycles CPU daripada model E06. Tiada imej rujukan asal diterbitkan.

## Penggunaan dan pemulihan

Buka [panduan kawalan](RIG_REFINEMENT.md) dan [had yang diketahui](KNOWN_ISSUES_E06.md). Kod binaan dan paparan berada dalam src/E06. Ujian berada dalam tests/*E06.py dan src/003R/audit.py. [Arahan pemulihan](../RECOVERY_INSTRUCTIONS.md) menerangkan pemulihan bebas repositori. SHA ZIP dan bukti pascapembungkusan berada di luar arkib dalam recovery/Marisa_E06.zip.sha256 dan recovery/E06_RESTORE.md. Commit penerbitan boleh disemak dari akar klon dengan `git log -1 --format=%H -- art/marisa/models/MARISA_001_E06_rig_refined_v001.blend`.

Skop tamat pada semakan pengasas. Tiada Godot, gameplay, sistem skill, LOD, APK, Git LFS atau GitHub Actions. Nama SkillCast1 merujuk kepada gerak tubuh ujian sahaja.
