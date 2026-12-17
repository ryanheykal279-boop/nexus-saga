# E05 · Pengesahan selepas pembungkusan

Penerbitan daripada asas `3017ca1de132b3f3a9c4e67c9de902ccebc380e4` pada phase-004-marisa sahaja. Bukti ini disimpan di luar arkib untuk mengelakkan rujukan hash kepada dirinya sendiri.

| Fail | Bait | SHA-256 |
|---|---:|---|
| [Arkib E05](Marisa_E05.zip) | 39,088,195 | `e10d51b42168a55b699c123e4c6bb60d72774d45beeec93b0e106fc825c23ec1` |
| [Model v001](../models/MARISA_001_E05_rig_v001.blend) | 22,463,245 | `9ee53b27619ac03a64c5b5417952910f459bb6387f771a7d241cedac0af82675` |

- Hash arkib, CRC, pengekstrakan ke direktori kosong, senarai 70 fail dan semua SHA-256 dalaman lulus. Manifest disertakan sebagai fail tambahan. Model D04 dan E05 boleh dibuka dengan Blender 4.3.2 tanpa autoexec.
- Audit geometri neutral dan semakan rig daripada salinan ZIP sepadan bait demi bait dengan laporan asal. 35 tulang, 236 mesh, 28 bahan, 9 kumpulan shader, 15 pelaras relatif, 71 pemacu sah dan sifar kebergantungan luar.
- Dua render ujian dijana semula dalam Cycles CPU empat bebenang. Perbandingan pada semua saluran RGB memberikan sifar piksel berbeza untuk blink_left.png dan knee_test.png. Metadata Blender boleh berbeza. SHA-256 PNG semula masing-masing `e0b78350f21cce89eafd9056e6a978329f83aebc1861d9f549566119d2c18534` dan `1992dbdd95aa4b7fd3f728562400c1e91cb64d0b0621fc1a5180795c191c58ef`. SHA setiap PNG asal dalam [renders.json](../review/E05/renders.json).
- [Panduan pemulihan](../RECOVERY_INSTRUCTIONS.md) menyediakan arahan lengkap. [Batas ujian](../documentation/DEFORMATION_TESTS.md) masih terpakai. Semak SHA penerbitan dengan GitHub sebelum menyambung. Tunggu keputusan pengasas selepas E05.
