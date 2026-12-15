# 003.4-F · Audit permukaan Hana

Blender 4.3.2 membuka master D dan E dalam keadaan neutral. SHA-256 model, statistik topologi dan senarai sentuhan objek sepadan dengan laporan [D](../mechanic_0034.json) dan [E](../masked_0034.json). Skrip mengira semula geometri selepas pengubah Blender dan tessellation lengkung. [Audit mekanik](mechanic_0034.json) dan [audit bertopeng](masked_0034.json) menyenaraikan objek yang memerlukan perhatian.

| Ukuran | Mekanik | Harimau Malaya |
|---|---:|---:|
| Mesh / lengkung tanpa selubung | 182 / 92 | 163 / 109 |
| Bucu tanpa selubung | 121 068 | 78 179 |
| Segi tiga tanpa selubung | 204 276 | 142 574 |
| Selubung dakwat / segi tiga tambahan | 24 / 41 152 | 6 / 12 980 |
| Jumlah segi tiga | 245 428 | 155 554 |
| Bahan digunakan pada permukaan termasuk dakwat | 73 | 55 |
| Imej terbenam bersambung ke bahan | 7 | 1 |
| Lengkung tanpa lapisan UV yang diminta | 26 | 27 |
| Tepi sempadan mesh / lengkung | 30 390 / 1 920 | 10 028 / 2 400 |
| Pasangan segi tiga bertindih antara pulau dalam satu objek, tanpa dakwat | 31 012 | 1 614 |
| Ukuran sama dalam selubung dakwat | 12 033 | 0 |
| Pasangan objek bersentuhan tanpa dakwat | 646 | 646 |
| Pasangan segi tiga bersentuhan antara objek tanpa dakwat | 81 291 | 67 716 |

## Bahan dan UV

Skrip menjejaki sambungan daripada output permukaan Cycles. Setiap imej yang disenaraikan dalam audit D/E digunakan pada sekurang-kurangnya satu bahan permukaan. Saiz, mod Non-Color dan SHA-256 data pek sepadan. Tiada slot bahan tidak sah. Semua mesh mempunyai lapisan UV yang diminta oleh bahan masing-masing.

**Dua batas UV masih wujud.** Sebanyak 26 lengkung mekanik dan 27 lengkung bertopeng berkongsi bahan fabrik dengan mesh, tetapi tidak membawa lapisan `Tailor`. Contohnya jahitan dan kelim. Sapuan atlas pada lengkung ini tidak dapat dipastikan. Selain itu, pada kedua-dua kolar `Stand collar`, 204 daripada 1 616 sudut muka melebihi V=1. Pada `Wrapped throat` bertopeng, bilangannya 132 daripada 1 536. Mod REPEAT boleh mengulang bahagian bawah atlas. Ini ialah amaran pemetaan UV. Ujian ini tidak mengukur kecacatan piksel yang kelihatan. `CowlBias` menggunakan unit grid kain untuk nod prosedur dan dikecualikan daripada semakan julat imej.

## Pertindihan dan garisan

- **Perisai dengan lengan** — Tiada persilangan bagi 96 pasangan objek bernama `Pauldron` dengan `Sleeve` pada model bertopeng. Tiada persilangan dalam pulau permukaan yang sama bagi hud dan selubungnya.
- **Topologi** — Kedua-dua master dan selubung mempunyai sifar bucu terasing, tepi dengan lebih dua muka, tepi dawai, tepi manifold tidak konsisten, segi tiga di bawah 10⁻⁸ cm² dan persilangan dalam pulau yang sama. Ujian terakhir mengecualikan pasangan segi tiga berkongsi bucu. Setiap selubung mempunyai sumber, tiada sempadan terbuka dan tidak membuang bayang.
- **Lapisan berasingan** — Rambut, kontur ekspresi, jahitan dan sapuan pada kain menyumbang banyak sempadan terbuka. Pertindihan antara pulau dan objek masih wujud. Contoh paling ketara mengikut bilangan pasangan segi tiga ialah kulit kepala dengan mahkota rambut (4 476) dan dua lipatan jubah tempur (1 305). Kedua-dua varian mempunyai 646 pasangan objek tetapi senarai objek dan jumlah pasangan segi tiga berbeza. Ujian BVH mengesan sentuhan geometri, termasuk lapisan yang sengaja bertemu. Angka ini tidak membuktikan semua sentuhan selamat ketika berubah bentuk atau kelihatan dalam render.

## Ujian semula

Jalankan dari direktori `experiments/0034`. Hanya laporan JSON di dalam `inspection` ditulis semula.

```bash
for model in mechanic_0034.blend masked_0034.blend; do
    blender -b -t 1 --factory-startup --disable-autoexec "$model" \
      --python-exit-code 1 --python inspection/surfaces.py || exit 1
done
```
