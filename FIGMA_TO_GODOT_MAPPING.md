# NEXUS SAGA E13 — Pemetaan Figma ke Godot 4.7.2

**Import Figma masih tertangguh.** Sasaran ialah [NEXUS SAGA — NeoFrame UI System](https://www.figma.com/design/2rMUjBlzoOB57f5r7WCuO0). Pengguna menyatakan fail ini berada dalam pasukan Education. Pelan, kebenaran sunting dan kandungan fail belum dapat disahkan. Penyambung Figma tidak tersedia dan proksi memulangkan HTTP 403 untuk web serta API ketika cubaan akses semula.

Tiada fail Figma baharu dicipta dan tiada perubahan dibuat pada fail asal. ID nod, pautan pratonton, tanda studio rasmi dan padanan visual belum disahkan. Pemetaan ini berdasarkan [pengimport tempatan](design/E13/import.js) dan kod Godot. Permainan boleh berjalan tanpa Figma.

## Skrin dan aliran

Pengimport mentakrifkan 30 bingkai skrin. Sepuluh dikongsi dan sepuluh lagi diulang untuk Hana serta Marisa. Godot menggunakan 16 laluan dalam [shell.gd](e13/shell.gd) dan empat paparan perlawanan. Nama pendek di bawah ialah pengecam kod tempatan.

| Bingkai yang dirancang | Laluan atau keadaan Godot | Pelaksanaan dan tingkah laku |
| --- | --- | --- |
| Splash, Logo, Loading | `splash` → `logo` → `loading` | [intro.gd](e13/intro.gd) memaparkan tanda studio, tajuk permainan dan hero pilihan. Laluan automatik menunggu arena serta model sedia. Kegagalan muatan arena menawarkan cuba lagi atau menu utama. |
| Main Menu | `main` | [menu.gd](e13/menu.gd) → `_main()`. Pilih potret untuk menukar hero. Main membuka lobi. Mod membuka pemilihan bidikan secara terus. |
| Hero Select | `select` | [heroes.gd](e13/heroes.gd) → `_select()`. Carian dan penapis mengemas kini keputusan. Sedia membuka lobi jika hero tersedia. |
| Hero Lobby, Hero Detail | `lobby`, `detail` | `_lobby()`, `_detail()`. Kekalkan hero semasa melihat profil, kemahiran dan kostum. Main di lobi membuka Mod. |
| Skills & Passive, Skin Showcase | `skills`, `skins` | `_skills()`, `_skins()`. Kos, masa pulih dan jarak mengikut [kit sasaran](e12/targeting.gd). Setiap hero mempunyai satu kostum asal. Dunia Marisa belum ditetapkan. |
| Mode Selection, Match Preparation | `mode` → `prep` | `menu.gd` → `_briefing()`. Solo luar talian, bidikan automatik atau manual. Semak hero dan status muatan sebelum memulakan arena. |
| Match HUD | `match` | [match.gd](e13/match.gd) memilih HUD dan kamera E13 untuk [Hana](e13/hana.tscn) atau [Marisa](e13/marisa.tscn). [hud.gd](e13/hud.gd) membaca keadaan simulasi E12. |
| Pause | `get_tree().paused` | [panels.gd](e13/combat/panels.gd) → `paused_panel()`. Teruskan, tetapan, main semula, pilih hero atau menu utama. Menutup tetapan kembali ke jeda. |
| Victory, Defeat | `w.ended`, `w.won` | `result()` menggunakan [skor](e13/combat/score.gd) sebenar. Main semula menetapkan semula perlawanan dengan hero sama. Pilih Hero dan Menu utama membuka `select` dan `main`. |
| Profile, Settings | `profile`, `settings` | [settings.gd](e13/settings.gd) memaparkan rekod peranti dan pilihan hero. Tetapan boleh dibuka ketika perlawanan dijeda. |
| Language, Graphics, Audio | `language`, `graphics`, `audio` | Melayu, Inggeris, Jepun. Had 30 atau 60 FPS, MSAA mati atau 2×, gerakan dikurangkan, aras bunyi, senyap dan uji bunyi. [prefs.gd](e13/prefs.gd) menyimpan pilihan dan rekod ke `user://nexus_e13.json`. Bidikan awal kekal sepanjang sesi sahaja. |

**Pintasan prototaip.** Dalam pengimport, Splash terus ke Loading. Tajuk pada Main Menu membuka Logo. Pada HUD, serangan membuka contoh Victory dan peta mini membuka Defeat. Dalam permainan, kemusnahan kristal menentukan keputusan. Bingkai statik menggunakan potret dan contoh data. Godot mengendalikan model 3D, input, rekod dan statistik langsung.

## Susun atur responsif dan input

- [project.godot](project.godot) membuka [main.tscn](e13/main.tscn) dalam orientasi landskap. Kawalan akar memenuhi skrin dengan asas 1280 × 720, `canvas_items` dan `expand`.
- [safe.gd](e13/safe.gd) menukar kawasan selamat Android kepada empat jarak dalam unit logik mengikut kiri, atas, kanan dan bawah. Platform lain menggunakan sifar kecuali semasa simulasi. `shell.layout()` menolak keempat-empat jarak, meletakkan UI pada penjuru selamat dan menggunakan skala seragam `min(lebar_bersih / 1280, tinggi_bersih / 720)`. Latar memenuhi seluruh skrin.
- Panduan menu dalam pengimport menggunakan margin sisi 42 px, atas 30 px dan sasaran sentuh sekurang-kurangnya 48 × 48 unit reka bentuk. Semak saiz fizikal pada peranti. Lebar panel sisi hero berubah antara 348 dan 398 unit. Pusat pratonton dipindahkan mengikut skala kawasan selamat.
- HUD menggunakan tepi kawasan selamat secara langsung. Peta mini dan HP/MP di kiri atas, kayu ria di kiri bawah, kemahiran di kanan bawah dan alat di kanan atas. Jika lebar bersih di bawah 1216 unit, skor turun 60 unit. Panel jeda dan keputusan berpusat di kawasan selamat.
- [ui.gd](e13/ui.gd) membina semula `hits` ketika melukis. Dalam menu, tekan dan lepas pada sasaran sama untuk memilih. Seretan melebihi 14 unit membatalkan ketikan. Tab memindahkan fokus dan Enter atau Space mengaktifkan pilihan. Seret ruang pratonton untuk memutar dan cubit atau guna roda tetikus untuk zum 0.8× hingga 1.55×.

## Gerakan

| Konteks | Reka bentuk tempatan | Godot |
| --- | --- | --- |
| Tekan | Token 90 ms, `EASE_OUT` | Butang mengecil 2.5 unit di setiap sisi dengan segera. Kawasan input kekal. |
| Tukar halaman | Larut 240 ms, `EASE_OUT` | Halaman biasa bergerak naik 12 unit dalam 200 ms dan menjadi legap dalam 180 ms, serentak dengan lengkung kubik. |
| Pengenalan | Larut 460 ms, `EASE_IN_AND_OUT` | Splash dan Logo masing-masing 1.9 s. Loading cuba beralih pada 2.5 s jika sedia. Ketik untuk melangkau apabila dibenarkan. |
| Kurangkan gerakan | Token 0 ms | Tiada peralihan halaman. Pengenalan statik cuba beralih selepas 0.6 s setiap skrin. [Kamera](e13/combat/camera.gd) mengehadkan zum automatik dan gegaran. Zum manual kekal. |
| Tamat perlawanan | Contoh keputusan statik | Panel muncul selepas urutan kristal 1.85 s. Hiasan masuk selama 0.53 s. Mod gerakan dikurangkan memaparkan keadaan akhir tanpa zarah panel. |

## Pelan integrasi dan semakan

1. **Sediakan import tempatan.** Dari akar projek, jalankan `node design/E13/build.mjs`. Dalam Figma Desktop, import pemalam pembangunan melalui `design/E13/dist/manifest.json`. Buka fail sasaran di atas. Jika diminta, gunakan pautan fail aktif daripada Share → Copy link untuk semakan setempat.
2. **Semak identiti studio.** Jika sumber rasmi tersedia, pilih hanya lapisan `E13 / Studio Mark` sebelum import pertama. Jika tiada, kekalkan teks sementara. Untuk Godot, tetapkan tekstur yang diluluskan pada medan `studio_lockup` nod NeoFrame dalam `e13/main.tscn`. Skrip `shell.gd` menghantar tekstur itu ke skrin pembukaan. `_studio()` mengekalkan nisbah asal dalam ruang 540 × 232.
3. **Sahkan dalam Figma.** Semak Foundations, Components dan 30 bingkai skrin. Selepas import berjaya, salin pautan nod daripada panel pemalam dan jalankan Present dari Splash untuk kedua-dua hero. Pengimport mengesan halaman sedia ada. Jika import terhenti, semak sejarah fail sebelum mencuba semula.
4. **Selaraskan perubahan.** Bandingkan dengan [inventori komponen, token dan eksport](UI_COMPONENT_INVENTORY.md). Pindahkan perubahan yang diluluskan ke skrip lukisan dan aset berkaitan. Teks permainan diurus oleh skrip halaman, [locale.gd](e12/ui/locale.gd) dan [copy.gd](e13/combat/copy.gd). Tiada penyegerakan automatik antara Figma dan Godot.
5. **Semak permainan.** [flow.gd](tests/e13/flow.gd) meliputi navigasi, input dan simulasi kawasan selamat pada 1280 × 720, 1440 × 720, 800 × 450 dan 1024 × 768. Semak juga teks tiga bahasa, takuk skrin, papan kekunci maya dan sentuhan serentak pada peranti fizikal. Ujian setempat pemalam menggunakan API tiruan. Paparan Figma sebenar masih perlu diperiksa.
