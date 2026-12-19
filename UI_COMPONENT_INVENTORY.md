# NEXUS SAGA E13 — Inventori komponen UI

**Status** — [Pengimport tempatan](design/E13/import.js) mentakrifkan 31 komponen induk dan 26 gaya untuk halaman `NEXUS SAGA / E13`. Import ke Figma masih tertangguh. Angka dan nama di bawah datang daripada kod. [Pemetaan ke Godot](FIGMA_TO_GODOT_MAPPING.md) merangkumi status akses, aliran skrin, susun atur dan animasi.

## Komponen induk

Ukuran dalam piksel pada kanvas reka bentuk 1280 × 720. Setiap nama selepas garis miring merujuk kepada komponen berasingan. Pengimport belum menggabungkannya sebagai set varian Figma.

| Keluarga dan nama | Bil. | Saiz asal | Penggunaan dalam Godot |
| --- | ---: | --- | --- |
| `Button / Gold, Normal, Active, Ghost, Pressed, Disabled` | 6 | 244 × 64 | [ui.gd](e13/ui.gd) → `btn()`. Emas untuk tindakan utama, aktif untuk pilihan, latar lutsinar untuk tindakan sekunder. `_down` mengecilkan rupa butang semasa ditekan. Butang yang dinyahaktifkan dikecualikan daripada `hits`. |
| `Panel / Glass` | 1 | 536 × 460 | `panel()` melukis poligon lut sinar dengan bucu dipotong. Lebar dan tinggi mengikut kandungan. |
| `Modal / Pause` | 1 | 390 × 460 | [panels.gd](e13/combat/panels.gd) → `paused_panel()` berukuran 536 × 462 dengan lima tindakan. |
| `Progress / Loading` | 1 | 700 × 70 | [intro.gd](e13/intro.gd) → `_loading()`. Contoh 72% diganti dengan kemajuan muatan arena, keadaan sedia dan pilihan cuba lagi. |
| `Brand / Studio mark` | 1 | 700 × 200 | `_studio()` menggunakan teks sementara atau tekstur yang diluluskan. |
| `Stage / Halo, Night` | 2 | 660 × 660, 720 × 405 | [stage.gd](e13/stage.gd) → gelang, pelantar, langit dan latar. Model hero dipaparkan dalam `SubViewport`. |
| `Card / Hana, Marisa` | 2 | 312 × 348 | [heroes.gd](e13/heroes.gd) → `_portrait()`. Bingkai emas dan tanda semak untuk pilihan. Kedua-dua hero tersedia. |
| `HUD / Minimap, Joystick` | 2 | 224 × 152, 212 × 212 | [hud.gd](e13/hud.gd) → peta langsung 224 × 156 dan pusat kayu ria. [HUD E12](e12/hud.gd) melukis kayu ria mengikut arah input. |
| `Skill / Ready, Aiming, Cooldown, Low mana, Disabled, Ultimate` | 6 | 94 × 94 | `skill()` menggabungkan status bidikan, baki masa, kos mana dan sorotan. Logik sasaran menyemak izin bertindak. Gaya `Disabled` berasingan hanya contoh reka bentuk. |
| `Action / mask, tide, crown, cards, mirror, horn, pulse, step, restore` | 9 | 88 × 88 | Ikon SVG dikongsi antara `SIGILS` dalam pelayar hero dan `GLYPHS` dalam HUD. |

## Elemen tambahan dalam permainan

| Kumpulan | Elemen dan keadaan yang perlu disemak |
| --- | --- |
| Navigasi | `head()`, kembali, profil, bahasa, tetapan, ikon, sorotan penuding, garis fokus papan kekunci, tekan dan batal. |
| Hero | Carian `LineEdit`, penapis peranan dan dunia, kosongkan carian, tiada padanan, butang Sedia, putar, zum dan set semula. Profil merangkumi kesukaran, HP, MP, kemahiran dan kostum asal. |
| Perlawanan | Peta tiga lorong, bidikan automatik atau manual, ringkasan hero, butang mula semasa memuatkan, sedia dan gagal. |
| HUD | Potret, bar HP dan MP, jam, menara, kristal, gelombang, relik, amaran HP bawah 25%, penanda sasaran, kira detik muncul semula, zum, bidikan, jeda dan tetapan. |
| Keputusan | Menang atau kalah, statistik kedua-dua pasukan, kematian, ulang perlawanan, pilih hero atau kembali ke menu utama. |
| Profil dan tetapan | Rekod tempatan, pilihan hero, baris bahasa, had FPS, MSAA, gerakan, aras bunyi, senyap, uji bunyi dan amaran gagal menyimpan. |

## Token reka bentuk

[tokens.json](design/E13/tokens.json) membekalkan nilai kepada pengimport. Gaya tempatan yang dirancang menggunakan awalan `NEXUS SAGA / E13 /` dengan 16 warna, 7 gaya teks dan 3 kesan. Godot menetapkan nilai dalam skrip secara berasingan.

| Peranan | Token dan nilai sRGB |
| --- | --- |
| Latar | `night #050E20` · `ink #0A1930` · `deep #020817` · `steel #173453` |
| Teks dan sempadan | `ivory #FFF6E4` · `muted #ADC5DC` · `line #42647C` |
| Hero dan pilihan | `cyan #63E7F5` · `azure #164B75` · `pink #ED91E8` · `plum #482855` |
| Tindakan dan hiasan | `gold #F1CA83` · `bronze #C28B45` · `champagne #FFF0BD` |
| Status | `health #54F2BB` · `danger #FF727E` |

- **Tipografi.** Nilai berikut mengikut saiz, tinggi baris dan jarak huruf dalam px. Noto Serif CJK JP Bold digunakan untuk `display 76/104/2`, `title 48/68/1`, `section 32/46/0.5`. Noto Sans CJK JP Bold digunakan untuk `action 20/32/0`, `body 18/30/0`, `caption 15/24/0`, `eyebrow 14/24/2`. Pengimport mencuba keluarga Noto JP, Noto dan akhirnya Inter Bold jika perlu. Semak aksara Jepun selepas penggantian fon.
- **Jarak dan bentuk.** Jarak 4, 8, 12, 16, 24, 32, 48, 64 px. Jejari `track 4`, `control 10`, `panel 16`, `modal 24`, `round 999`. Ketebalan garis `edge 1`, `active 2`, `focus 4`.
- **Bayang dan cahaya.** `floating` menggunakan deep 55%, anjakan Y 8 dan kabur 24 px. `modal` menggunakan deep 80%, Y 16 dan kabur 48 px. `charged` menggunakan cyan 48%, Y 0 dan kabur 20 px.
- **Perbezaan Godot.** Menu menggunakan pemalar [ui.gd](e13/ui.gd) dan saiz teks mengikut ruang. HUD menggabungkan aksen E13 dengan [palet E12](e12/ui/chrome.gd), termasuk `GOLD #FFDF98` dan `WHITE #FFFBEF`. Semak kedua-dua laluan apabila menukar warna.

## Senarai eksport dan penamaan aset

Tiada eksport Figma disahkan. [build.mjs](design/E13/build.mjs) membungkus aset tempatan ke dalam pemalam. Kekalkan nama dan huruf besar kecil pada laluan sedia ada.

| Bahan | Sumber atau destinasi | Tindakan |
| --- | --- | --- |
| Potret | `e13/portraits/hana.png`, `e13/portraits/marisa.png` | PNG RGBA lutsinar 384 × 384. [Skrip potret](tests/e13/portraits.gd) menggunakan model permainan. Kekalkan bingkai dan teks di luar imej. |
| Tindakan Hana | `e12/ui/{tide,pulse,step,restore}.svg` | Guna semula mengikut slot serangan asas, Q, E, F. Kod dalaman ialah A, P, S, H. Hana tiada pasif khas atau slot R. |
| Tindakan Marisa | `e12/ui/{mask,crown,cards,mirror,horn}.svg` | Guna semula mengikut slot serangan asas, Q, E, F, R. Pelayar menerangkan pasif Topeng Dusta pada slot pertama. |
| Latar kota | `e13/stage/skyline.png` | [Skrip Godot](tests/e13/bake_skyline.gd) merender siluet statik 2048 × 1024 dengan alfa pradarab. Pastikan `fix_alpha_border` dimatikan semasa import. Langit, cahaya, bintang bergerak dan model hero kekal dinamik. |
| Arena rujukan | `review/E12/visual/map.png` | Latar contoh pemalam sahaja. Godot melukis peta daripada data medan dan simulasi. |
| Fon | `e13/fonts/Sans.otf`, `Serif.otf`, `OFL.txt` | Simpan lesen bersama fon subset. Selepas menukar teks, semak liputan dengan `python3 tools/e13_fonts.py`. |
| Tanda studio | Cadangan `e13/brand/neoframe_studio.png` | Menunggu sumber rasmi. Gunakan PNG lutsinar dengan nisbah asal. Pemalam boleh membaca satu lapisan dipilih bernama tepat `E13 / Studio Mark` pada lebar 1400 px. |

Untuk aset baharu, gunakan nama fail huruf kecil dengan garis bawah, contohnya `<hero>_<fungsi>_<keadaan>.svg`. Simpan ikon vektor sebagai SVG dan imej beralfa sebagai PNG. Kekalkan teks terjemahan, bar, penunjuk masa, bingkai dan animasi sebagai elemen yang dilukis oleh permainan.
