# NEXUS SAGA · NeoFrame E13

Kesemua 25 imej datang daripada Godot 4.7.2 dalam Cloud. [Skrip galeri](tests/e13/gallery.gd) menetapkan masa, sudut dan peristiwa perlawanan untuk semakan visual. [Ujian input](tests/e13/flow.gd) menjalankan aliran interaktif secara berasingan. Tiada imej di sini diambil daripada Figma atau telefon.

[![Menu Hana](review/E13/visual/main.png)](review/E13/visual/main.png)

## Skrin dan keadaan

Nombor mengikut senarai founder. [NeoFrame](e13/main.tscn) memuatkan satu halaman pada satu masa. [Hana](e13/hana.tscn) dan [Marisa](e13/marisa.tscn) berkongsi [skrip perlawanan](e13/match.gd). Panel jeda dan keputusan dipaparkan dalam arena.

| # | Pratonton | Laluan atau keadaan | Semakan |
|---|---|---|---|
| 1 | [NEOFRAME STUDIO](review/E13/visual/splash.png) | [splash](e13/intro.gd) | Teks sementara, slot emblem rasmi kosong |
| 2 | [NEXUS SAGA](review/E13/visual/logo.png) | [logo](e13/intro.gd) | Animasi judul dan langit |
| 3 | [Pemuatan](review/E13/visual/loading.png) | [loading](e13/intro.gd) | Hana 3D, cerita, petua dan kemajuan arena |
| 4 | [Menu utama](review/E13/visual/main.png) | [main](e13/menu.gd) | Tukar hero, buka lobi, mod, profil dan tetapan |
| 5 | [Lobi](review/E13/visual/lobby.png) | [lobby](e13/heroes.gd) | Putaran, zum, kamera dan statistik |
| 6 | [Pilih hero](review/E13/visual/select.png) | [select](e13/heroes.gd) | Carian, peranan, dunia dan Sedia |
| 7 | [Butiran hero](review/E13/visual/detail.png) | [detail](e13/heroes.gd) | Gaya pertempuran dan kemahiran |
| 8 | [Kemahiran dan pasif](review/E13/visual/skills.png) | [skills](e13/heroes.gd) | Slot mengikut kit sebenar |
| 9 | [Kostum](review/E13/visual/skins.png) | [skins](e13/heroes.gd) | Pratonton kostum asal |
| 10 | [Mod](review/E13/visual/mode.png) | [mode](e13/menu.gd) | Solo tiga lorong, pilihan bidikan |
| 11 | [Persediaan](review/E13/visual/prep.png) | [prep](e13/menu.gd) | Hero dan status sedia arena |
| 12 | [HUD Marisa](review/E13/visual/hud.png) | [match](e13/hud.gd) | Bidikan Dinamit, kawalan, HP, MP, skor dan peta |
| 13 | [Jeda](review/E13/visual/pause.png) | [pause](e13/combat/panels.gd) | Sambung, tetapan dan navigasi |
| 14 | [Menang](review/E13/visual/victory.png) | [victory](e13/combat/panels.gd) | Keputusan selepas kristal pecah |
| 15 | [Kalah](review/E13/visual/defeat.png) | [defeat](e13/combat/panels.gd) | Ulang, pilih hero atau menu |
| 16 | [Profil](review/E13/visual/profile.png) | [profile](e13/settings.gd) | Perlawanan dan kemenangan setempat |
| 17 | [Tetapan](review/E13/visual/settings.png) | [settings](e13/settings.gd) | Boleh dibuka semasa jeda |
| 18 | [Bahasa](review/E13/visual/language.png) | [language](e13/settings.gd) | Bahasa Melayu, Inggeris dan Jepun |
| 19 | [Grafik](review/E13/visual/graphics.png) | [graphics](e13/settings.gd) | MSAA, had FPS dan gerakan |
| 20 | [Audio](review/E13/visual/audio.png) | [audio](e13/settings.gd) | Volum, senyap dan uji bunyi |

## Pratonton tambahan

| [Menu Marisa](review/E13/visual/marisa_main.png) | [HUD Hana](review/E13/visual/hana_hud.png) |
|---|---|
| ![Marisa](review/E13/visual/marisa_main.png) | ![Hana](review/E13/visual/hana_hud.png) |

- [Telefon kecil 800 × 450](review/E13/visual/small_en.png) dengan lobi bahasa Inggeris.
- [Skrin lebar 1440 × 720](review/E13/visual/wide_en.png) dengan menu bahasa Inggeris.
- [Tablet 1024 × 768](review/E13/visual/tablet_ja.png) dengan pilihan hero bahasa Jepun.

Tiga saiz terakhir menggunakan simulasi ruang selamat. [Log galeri](review/E13/visual.log) menyatakan saiz dan kiraan bagi setiap bingkai. [Pemetaan](FIGMA_TO_GODOT_MAPPING.md) memperincikan perbezaan antara pelaksanaan dan reka bentuk cadangan.
