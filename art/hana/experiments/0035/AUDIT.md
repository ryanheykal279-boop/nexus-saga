# Audit 003.5 · Blender ke Godot

## Kaedah

[Audit A](BASELINE.md) mengesahkan hash dan jumlah kedua-dua master. [lod.py](lod.py) mengendalikan kekangan mengikut koleksi dan komponen. Model baru dibina dalam memori dan disimpan dengan nama berlainan. Paras berbeza menggunakan gabungan berikut.

1. Tukar ketebalan berlapis kepada kepingan dua sisi bagi panel terpilih, buang subdivision tambahan tangan, tukar lengkung kepada mesh beresolusi rendah dan pulihkan bentuk dari data mesh asal. Ini bukan pembuangan menyeluruh semua muka yang terlindung.
2. Ganti selubung dakwat dengan penggelapan berdasarkan sudut normal. Kekalkan geometri rahang dan celah visor. Buang jahitan halus, pinggir dan aksesori mengikut jarak. Percubaan awal pada helaian bebas menghasilkan baji gelap. Showcase dan High menggunakan gelang sampel sepanjang garis pusat helaian asal dengan empat sisi. Medium dan Low menggugurkan helaian bebas.
3. Agih baki segi tiga mengikut berat komponen dan gunakan keruntuhan tepi Blender. Mata dan wajah mendapat keutamaan. Ini pengurangan terpilih, belum retopologi untuk deformasi penuh. [clean.py](clean.py) membuang sisa tepi tanpa muka selepas pengurangan. Eksport GLB dan kedua-dua atlas selepas pembersihan sepadan bait demi bait dengan fail yang diuji di E.
4. [export.py](export.py) menggabungkan geometri pada skala meter. Pisahkan bucu hanya apabila normal, identiti bucu atau pigmen berbeza. Kawalan muka Showcase mekanik menggunakan delta kedudukan glTF. Atlas dan shader diterangkan dalam [makmal](mobile/README.md).

## Kos model

| Varian dan tahap | Mesh Blender | Lengkung | Bahan Blender | Bucu Blender | Bucu GLB | Persilangan dalaman |
|---|---:|---:|---:|---:|---:|---:|
| Mekanik V1.0 | 182 + 24 selubung | 92 | 73 | 121068* | — | 0 |
| Showcase | 236 | 0 | 70 | 50545 | 63996 | 133 |
| High | 148 | 0 | 55 | 20619 | 26360 | 29 |
| Medium | 91 | 0 | 51 | 12473 | 15321 | 19 |
| Low | 69 | 0 | 45 | 6493 | 7386 | 15 |
| Harimau V1.0 | 163 + 6 selubung | 109 | 55 | 78179* | — | 0 |
| Showcase | 234 | 0 | 54 | 42852 | 62943 | 45 |
| High | 139 | 0 | 44 | 19627 | 29168 | 2 |
| Medium | 70 | 0 | 37 | 11136 | 15406 | 5 |
| Low | 53 | 0 | 32 | 5751 | 7716 | 0 |

\* Bucu master selepas penilaian lengkung tanpa selubung. Bahan termasuk dakwat. Lengkung yang ditukar meningkatkan kiraan mesh Blender Showcase berbanding mesh asal sahaja. Versi Cycles menyimpan bahan dan peta asal untuk perbandingan. Hanya eksport GLB menyatukannya menjadi satu permukaan. [Butiran eksport](glb.json). Tujuh peta mekanik dan satu peta bertopeng dalam Blender digantikan untuk prototaip dengan dua atlas kecil bersama dan satu palet di dalam setiap GLB. Atlas muka juga dimuatkan semasa ujian bertopeng. Tiada penanda aras kos bahan sebelum penggabungan.

## Geometri dan ekspresi

[quality.json](quality.json) menyimpan keputusan BVH. Persilangan dalaman ialah pasangan segi tiga dalam pulau yang sama tanpa bucu bersama. Pengurangan menimbulkan persilangan pada komponen seperti rambut, jahitan, tepi jubah dan tali but. Mekanik Low turut mempunyai empat sentuhan antara kontur neutral dan permukaan muka. Semua tahap bertopeng tiada persilangan lengan dengan perisai dalam ujian pasangan nama Sleeve dan Pauldron. Semua LOD mempunyai sifar tepi dawai, bucu terasing, tepi lebih dua muka dan segi tiga di bawah 10⁻⁸ cm². Permukaan terbuka dan sentuhan antara lapisan kekal. Tiada jaminan bebas clipping semasa pergerakan.

- [Showcase mekanik](mechanic/controls.json) mengekalkan koordinat Basis serta Focused, Determined, Calm, Blink dan Mouth dengan hash yang sama. Semua 51 keadaan tunggal termasuk neutral lulus. Kesemua 62 pasangan sah lulus atas geometri baharu. Godot mengesan lima blend shape. Ujian ekspresi geometri dilakukan di Blender.
- Pemberat setiap kawalan antara 0 dan 1. **Focused + Determined + Calm + Blink ≤ 1**. Mouth bebas. Blender dan prototaip tidak memaksa had jumlah itu. Daripada 18 pasangan melampaui had, 11 masih gagal akibat anjakan kelopak berganda. Contohnya Calm 1 bersama Blink 1. [Penjelasan master](../0034/expressions/README.md). Grid penuh master tidak diulang pada LOD.
- Tiga LOD gameplay mekanik menggunakan kontur neutral statik. Topeng tiada kawalan muka dari awal. Fail ini tidak disediakan sebagai rig animasi.

## Pengukuran

Godot 4.7.2, Linux Xvfb, Mesa 25.0.7 llvmpipe, had CPU 4 dan RAM 32 GiB. Kamera Godot 35° / 48°. Skala diubah supaya kumpulan muat di dalam bingkai. Resolusi tetingkap 960 × 640. Pemacu memberi amaran mod VSync tidak dapat ditukar. Setiap konfigurasi menggunakan 8 bingkai pemanasan kemudian 30 sela masa antara isyarat frame_post_draw. FPS ialah 1000 dibahagi min ms. P95 mengambil sampel ke-29 selepas pengisihan. Ini masa keseluruhan bingkai Cloud dalam satu larian ringkas, bukan masa GPU terasing.

[frames.csv](frames.csv) merekodkan saat akhir setiap konfigurasi untuk draw calls, primitif, objek dan memori. Sepanjang ujian, OS.get_static_memory_usage menunjukkan 34.14–34.24 MiB, kaunter tekstur 6.57–6.58 MiB dan video 22.13–73.40 MiB. Model yang sudah dimuatkan kekal di cache. Nilai ini merangkumi enjin dan buffer renderer, tidak boleh dijumlahkan atau dianggap kos satu hero, RAM Android atau VRAM fizikal. Eksperimen statik menggunakan salinan mesh yang sama bagi setiap kumpulan.

## Jejak checkpoint

| Langkah | Commit |
|---|---|
| Master V1.0 | c7808bafb1a0223fb5b10a281b44dee952a7f390 |
| A | 1c77ee1f3ca5732bcc34ab30a85d06f42d0eb93e |
| B | 6afd826cf5d522dbbb20af9ac766cf0e5b575931 |
| C | 4168422c64985dd8025dc4fdd8c98ad99928f70c |
| D | b8c701dd033ee8baaaa5d02a64f77db45d890031 |
| E | b57bff7e70b6e30c64f3af1acceee37d5091cffd |

F mengandungi audit akhir dan pembetulan tepi tanpa muka pada salinan LOD. Gunakan sejarah Git fail ini untuk SHA F. Tiada pengubahsuaian master, Actions, LFS atau perkhidmatan berbayar.
