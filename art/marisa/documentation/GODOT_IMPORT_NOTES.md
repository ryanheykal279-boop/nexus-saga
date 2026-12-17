# Membuka Marisa E07

## Ujian pantas

1. Gunakan checkout bersih `phase-004-marisa` atau ekstrak ZIP ke folder kosong. Untuk arkib, periksa SHA-256 luaran dahulu. Jalankan `sha256sum --strict -c SHA256SUMS` dari `art/marisa` sebelum import.
2. Dalam Godot 4.7.2, pilih **Import** dan buka [godot/E07/project.godot](../godot/E07/project.godot). Tunggu import GLB selesai. Kamera dan bahan menggunakan GL Compatibility.
3. Tekan **F5** untuk arena ujian. Gunakan [peta kawalan](ANIMATION_MAPPING.md). Tekan **F6** pada [MarisaHero_E07.tscn](../godot/E07/prototype/marisa/MarisaHero_E07.tscn) untuk melihat hero sahaja dengan kamera pratonton.
4. Pada jarak permainan, semak bentuk dua tanduk, latar ungu, petak dan tanda pemilihan. Tekan **R**, kemudian **3** untuk semakan anak mata dan pipi.

## Lokasi

Dalam repositori, `art/.gdignore` menghalang import bahan kerja oleh permainan utama. Projek ujian terasing menggunakan salinan tepat `assets/models/courtyard.glb` dan `assets/shaders/{cel,water}.gdshader` daripada commit E06. Laluan sumber sepadan dengan Nexus Saga. Untuk ujian dalam **salinan sementara** projek utama, salin hanya folder `godot/E07/prototype/marisa` ke `res://prototype/marisa` dan jalankan `MarisaTestArena_E07.tscn` dengan F6. Tiada pertukaran scene permulaan diperlukan. Kaedah ini telah diuji dalam salinan yang menggunakan project.godot, game dan assets asal.

| Komponen | Fungsi |
|---|---|
| `godot/E07/prototype/marisa/MARISA_001_E07_godot_v001.glb` dan `.import` | glTF 2.0 binari bersama skin, bentuk, klip dan bahan PBR asas. Kekalkan fail import |
| `hero.gd` dan `MarisaHero_E07.tscn` | Pergerakan, pilihan animasi, pemetaan bahan, kamera apabila dimainkan sendiri |
| `arena.gd` dan `MarisaTestArena_E07.tscn` | Gelanggang, laut, batas latihan, ukuran aras lantai dan tiga kamera melalui satu Camera3D |
| `hud.gd` dan `selection.gdshader` | Nama, HP statik, kayu bedik, butang, lingkaran dan bayang ringkas |
| `palette.json` dan `marisa.gdshader` | Parameter linear D04 dan pencahayaan bergaya anime |
| `src/E07/export.py` | Eksport sumber secara baca sahaja melalui Blender 4.3.2 |
| `tests/*E07*` | Ujian baca semula, perbandingan animasi, tangkapan dan pembungkusan |
| `review/E07` | Tangkapan sebenar, keputusan dan log eksport |

## Paksi, skala dan warna

Pemetaan Blender (x, y, z) kepada Godot (x, z, −y) meletakkan +Y ke atas dan muka ke +Z tempatan. Pivot berada di bawah tapak. Skala seragam 1.29 meletakkan puncak topi sekitar 2.3 unit, hampir setinggi puncak hero latihan. Empat sinar pendek daripada Foot_L/R dan Toe_L/R memilih sokongan tertinggi di bawah kasut dengan ruang 0.003 unit. Satah pemilihan mempunyai kelegaan berasingan di atas lambang.

Eksport mengekalkan Mask E05, UV, indeks bahan petak, pemberat sehingga enam pengaruh aktif setiap bucu serta normal terpisah. Komponen yang mengikut satu tulang mendapat berat 1.0. Aliran dengan lebih empat pengaruh menggunakan dua set JOINTS dan WEIGHTS. GLB boleh dibuka sendiri dengan warna asas. Gunakan scene hero bersama palet untuk rupa anime. Setiap bahan menyimpan parameter D04 juga di `extras`. UV utama mengekalkan arah kilauan rambut. UV2 menyimpan kedudukan asal untuk warna pipi dan mata.

Warna asas sRGB termasuk ungu #4B2766, aksen #853665, magenta #C13A7A, gading #F5DFC2, emas #D7A45C, rambut #D9C8DF, iris #A764D9, kulit #FFE7D9 dan lengkung pipi #7A3DA6. Semua sumber prosedur. Tiada peta imej yang perlu dimuat turun.

## Ulang uji dari art/marisa

Gunakan direktori hasil baharu. Arahan tangkapan memerlukan paparan grafik. Dua arahan Blender terakhir adalah pilihan untuk mengesahkan GLB dan membina eksport kedua tanpa menyimpan semula fail sumber.

```bash
out=$(mktemp -d)
base="$PWD"
game="$base/godot/E07"
part=prototype/marisa
godot --headless --path "$game" --import
godot --headless --path "$game" --quit-after 5 "res://$part/MarisaHero_E07.tscn"
godot --headless --path "$game" --fixed-fps 60 --script "$base/tests/validate_E07.gd" -- "$out/check.json"
godot --path "$game" --fixed-fps 20 --script "$base/tests/capture_E07.gd" -- "$out"
blender -b --factory-startup --disable-autoexec -t 4 --python-exit-code 1 -P tests/reopen_E07.py -- "$game/$part/MARISA_001_E07_godot_v001.glb"
blender -b --factory-startup --disable-autoexec -t 4 models/MARISA_001_E06_rig_refined_v001.blend --python-exit-code 1 -P src/E07/export.py -- "$out/rebuild.glb"
```

Skrip eksport turut menghasilkan `rebuild.json` untuk perbandingan dengan `palette.json`. Skrip pembungkusan memerlukan Python dan Pillow dalam klon sumber serta menolak nama ZIP sedia ada. Elakkan mengekstrak arkib ke atas mana-mana checkpoint.
