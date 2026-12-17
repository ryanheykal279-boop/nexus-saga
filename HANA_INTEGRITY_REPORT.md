# Integriti Hana · E09

Sumber GitHub ialah `phase-003-hana` pada `42b11caf10848201e0eaac033b44ad8738e96755`. Branch integrasi bermula terus daripada commit ini.

## Bukti sumber

| Semakan | Hasil |
|---|---|
| Manifes asal dalam art/hana | 499 daripada 499 lulus |
| Semua fail art/hana termasuk manifes | 500 daripada 500 sepadan sebelum dan selepas |
| SHA-256 senarai 500 fail | `c6e58e1fb303c3e772bec9656cefb0eec0c8bcb7253ba5b0f0bc5a4a06dd2db9` |
| Aset permainan, kod game dan ujian asal | 41 daripada 41 sepadan |
| 11 GLB Hana | Tiada skin rangka dan tiada klip animasi |
| 23 fail Blender Hana yang dibuka baca sahaja | Sifar armature dan sifar Action |
| Ujian pertempuran dan arena asal | 46/46 dan 21/21 lulus |

Dalam klon Git penuh, jalankan `sha256sum -c review/E09/HANA_500.sha256` dari akar repositori. [Senarai asal](review/E09/HANA_500.sha256) meliputi semua sejarah aset pada snapshot ini. ZIP permainan membawa fail Hana yang digunakan ketika bermain, termasuk tiga GLB dan kedua-dua atlas. Sejarah Blender, eksperimen dan arkib lama kekal di GitHub.

## Apa yang dimainkan

Scene asal `game/arena/training.tscn` menggunakan `training_spirit.glb` bagi pemain dan penjaga. Fail `art/hana/experiments/0035/mobile/README.md` menerangkan adegan statik yang berasingan. Tiada Hana beranimasi dalam sumber ini. Oleh itu ujian rig dan klip tubuh **Hana sendiri tidak tersedia**. Ujian tiga tulang dan klip Idle, Move, Cast merujuk kepada SpiritRig yang digunakan permainan asal.

E09 memakai GLB asal varian tempur **Harimau Malaya**. Model dijana dalam memori terus melalui GLTFDocument. Kod paparan membaca shader, palet terbenam serta atlas face dan cloth mengikut makmal 003.5. Pengawal LOD dan perlindungan pemuatan 003.5.1-006 disalin tanpa suntingan. Empat skrip sokongan berada di akar kerana laluan mutlak res:// dalam pengawal asal. Data model kekal di art/hana, berasingan daripada Marisa.

Ketika bermain, hanya paparan Spirit pemain disembunyikan. Visual Hana mengikut posisi pemain serta arah putaran Spirit dan diselaraskan dengan lantai melalui sinar. Skala seragam 1.30 pada nod paparan menyamakan ketinggian dalam kamera dengan Marisa. Mesh, tekstur, bahan, pengawal, peraturan pertempuran dan klip sumber tidak disunting. Pergerakan, serangan, denyut, pecut, pemulihan, jeda, tiga jarak kamera dan pemilihan semula diuji.

[Arena](review/E09/hana_arena.png) · [Tiga suku](review/E09/hana_three_quarter.png) · [Dekat](review/E09/hana_close.png)
