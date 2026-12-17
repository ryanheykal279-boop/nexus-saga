# M05 · Bukti pemulihan D04

Cabang phase-004-marisa, asas `9e93c00756ebb3eed1a771516cfb1c39673eb7fd`. Rekod ini dibuat selepas pembungkusan. Lihat [arahan pemulihan](../RECOVERY_INSTRUCTIONS.md) untuk menjalankan semula ujian.

| Komponen | Bait | SHA-256 |
|---|---:|---|
| [Pakej D04](Marisa_D04.zip) | 23,896,265 | `c8f778f963482ce11d67fde27cdd22b19fc583fbbff9e1372a2708317b5cf8bf` |
| [Model D04](../models/MARISA_001_D04_materials_v001.blend) | 5,358,488 | `2edda2408dc5c082dfbba29d75cd716bd9381ea9b93340d02b9253d534974da3` |

1. Semakan ZIP, CRC dan pengekstrakan ke folder baharu lulus. 56 entri SHA-256 dan manifest dalaman sepadan dengan sumber. Kedua-dua model Blender disertakan.
2. Blender 4.3.2 dengan autoexec dimatikan membuka salinan yang diekstrak. Audit geometri, semakan bahan dan laporan render JSON sepadan bait demi bait. 236 mesh, 172,294 segi tiga, 28 bahan, 9 kumpulan, 13 warna dan sifar sumber luar.
3. Cycles CPU empat bebenang menjana semula tiga imej daripada salinan dalam direktori bersih. Semakan semua saluran RGB memberikan sifar piksel berbeza bagi ketiga-tiganya. SHA fail PNG boleh berbeza kerana metadata Blender seperti masa render. SHA keluaran penerbitan disimpan di [renders.json](../review/D04/renders.json).

| Ujian | SHA-256 fail render semula | Piksel RGB berubah |
|---|---|---:|
| Wajah | `4ed6310f211e13e649b3b2e015cb04e448926f701847fb53ec488468552a3d63` | 0 |
| Siluet | `a2c5543637a671bdb9aeaa36785c334523087436e814a0a33d4b1a126b1166b1` | 0 |
| MOBA | `4a1789916efc0791ba746da960acea76f6f0ebb819016853d3ce9787ffbe8d53` | 0 |

Pemulihan teknikal D04 lulus pada persekitaran ini. Semak SHA commit penerbitan secara bebas di GitHub. Batas pose neutral dan penggunaan di enjin dinyatakan dalam [isu diketahui](../documentation/KNOWN_ISSUES.md). Tunggu pengasas sebelum membuka fasa baharu.
