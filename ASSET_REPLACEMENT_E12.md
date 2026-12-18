# Mengganti aset arena E12

Untuk menukar kristal menara biru sahaja, buka [hana.tscn](e12/hana.tscn) dalam Godot 4.7.2. Pilih nod **Actors** dan tambah satu entri pada **Replacements** di Inspector. Gunakan kunci `tower_0/TeamCrystal` dan seret adegan kristal `.tscn` ke ruang nilai. Simpan dan ulangi pada [marisa.tscn](e12/marisa.tscn) supaya kedua-dua hero melihat perubahan yang sama. Mulakan perlawanan baharu. Padam entri untuk kembali kepada model asal.

Simpan aset baharu di bawah `res://e12/`, berasingan daripada fail hero. Gunakan adegan dengan akar `Node3D` dan letakkan model import sebagai anaknya. Kekalkan skala akar pada 1, paksi +Y ke atas dan +Z ke hadapan. Satu unit mewakili satu meter. Laraskan skala, orientasi dan kedudukan model pada nod anak kerana animasi boleh mengubah transformasi akar.

## Menara dan teras pangkalan

[Kod visual](e12/visuals.gd) memilih model melalui kunci `jenis_pasukan` atau `jenis_pasukan/Bahagian`. Ejaan dan huruf besar mesti sepadan. Pasukan `0` ialah Azure (biru), `1` Crimson (merah) dan `2` raksasa liar (ungu). Semua menara sepasukan berkongsi tetapan yang sama.

| Bahagian | Contoh kunci | Titik rujukan dan fungsi |
|---|---|---|
| Tapak | `tower_0/BaseMesh` | Pusat tapak di paras tanah. Jejari perlanggaran menara ialah 1 m dan teras 1.68 m. |
| Hiasan | `base_1/Decor` | Sirip menara atau tiang di sekeliling teras. Gunakan pusat tapak sebagai asal. |
| Kristal | `base_0/TeamCrystal` | Pusat kristal. Permainan meletakkannya pada Y 3.35 m untuk menara dan 2.79 m untuk teras, kemudian memutar dan mengapungkannya. |
| Pemancar | `tower_1/Emitter` | Gelang berputar di pusat kristal. Laraskan muncung tembakan secara berasingan pada `ProjectileOrigin`. |
| Retakan | `tower_1/Fractures` | Bina dari paras tanah mengelilingi kristal pada tinggi asalnya. Retakan muncul apabila HP di bawah 55% dan memanjang pada 26% atau kurang. |

[Tetapan bahagian](e12/actors/actor.gd) menambah anjakan asal kepada kedudukan akar. Untuk mengalih penanda sahaja, gunakan adegan dengan akar `Marker3D`.

| Penanda | Contoh kunci | Nilai asal relatif kepada tanah |
|---|---|---|
| Bar nyawa | `tower_0/HPAnchor` | Menara 5.47 m, teras 5.16 m. Untuk menaikkan bar menara kepada 5.72 m, tetapkan Y akar kepada 0.25 m. |
| Asal peluru | `tower_1/ProjectileOrigin` | Pusat kristal bagi struktur. Pancaran menara bermula di sini. |
| Serpihan | `tower_0/DestructionVFX` | Struktur 1.92 m, unit bergerak 0.73 m. Digunakan apabila unit dikeluarkan. [Letupan akhir teras](e12/cinema/stage.gd) berpusat secara berasingan pada kedudukan pangkalan. |

## Minion dan raksasa

| Kunci adegan penuh | Bahagian yang boleh diganti berasingan | Tinggi bar HP |
|---|---|---|
| `melee_0`, `melee_1` | `Body`, `Weapon`, `Boot-1`, `Boot1` | 1.96 m |
| `ranged_0`, `ranged_1` | `Body`, `Weapon`, `Boot-1`, `Boot1` | 1.97 m |
| `siege_0`, `siege_1` | `Body`, `Weapon` | 1.92 m |
| `wisp_2` | `Body` | 2.07 m |
| `elite_2` | `Body` | 2.32 m |
| `guardian_2` | `Body`, `Weapon` | 4.15 m |

Contohnya, gunakan `ranged_1/Weapon` untuk mengganti tongkat merah. Padankan `ranged_1/ProjectileOrigin` dengan hujungnya. Titik asal peluru pemanah ialah `(0.305, 1.441, 0.396)` dan meriam ialah `(0, 1.083, 0.731)`. Rujuk `TOOLS` dalam [actor.gd](e12/actors/actor.gd) untuk pangsi senjata.

Untuk menggunakan model berangka dengan animasi sendiri, masukkan satu kunci penuh seperti `guardian_2` atau `base_1`. Adegan penuh mengatasi semua bahagian model. Letakkan `HPAnchor`, `ProjectileOrigin` dan `DestructionVFX` sebagai anak langsung akar, pada koordinat setempat sebenar. Bagi setiap penanda yang tiada, permainan mencari entri berasingan dahulu dan kemudian menggunakan kedudukan lalai.

Skrip pada akar adegan penuh boleh menyediakan fungsi berikut.

- `activate(u, dye)` menetapkan semula animasi dan warna pasukan apabila unit muncul atau digunakan semula.
- `present(u, age, dt)` boleh membaca `u.windup`, `u.strike`, `u.hit`, `u.hp` dan `u.max_hp` untuk animasi serangan dan kerosakan.
- `deactivate()` menghentikan animasi dan kesan setempat sebelum model disimpan untuk kegunaan semula. Elakkan `queue_free()` pada model.
- `collapse(t)` mengawal fasa awal kemusnahan teras. Model disembunyikan pada 0.65 saat.

Baca data `u` tanpa mengubahnya. Pergerakan, AI, sasaran, perlanggaran dan kerosakan kekal di bawah kawalan simulasi. Model gantian mengurus bahan dan kilatan terkena serangan pada meshnya sendiri.

## Bahan dan hiasan persekitaran

**Team Materials** pada nod **Actors** menerima sumber `Material` dengan kunci integer 0, 1 atau 2. Ini turut mempengaruhi peluru dan serpihan yang menggunakan bahan pasukan. Untuk mengekalkan kemasan asal, cipta `ShaderMaterial` dengan [enamel.gdshader](e12/actors/enamel.gdshader), kemudian laraskan `shadow`, `dye` dan `glint`. Pada mesh asal, UV.x positif memilih warna pasukan, UV.y 1 memilih logam dan UV.y 2 memilih cahaya. Untuk adegan import, tetapkan bahan terus pada mesh atau gunakan `dye` dalam `activate` pada mesh yang sesuai.

Hiasan hutan menggunakan [wild.gd](e12/wild.gd) dan `MultiMesh`. Untuk menukar rupa pokok atau batu, gantikan nilai mesh bagi kunci seperti `shapes["tree0"]` atau `shapes["rock0"]` di akhir `species()`. Kekalkan nama, pangsi, skala dan format warna yang dibaca oleh [sway.gdshader](e12/wild/sway.gdshader). Biarkan kedudukan dinding, semak dan kem dalam [field.gd](e12/field.gd) supaya visual sepadan dengan laluan dan kawasan persembunyian.

## Semak hasil

Jalankan [ujian E12](RUN_E12.md#jalankan-sumber-dan-ujian) dan buka kedua-dua hero. Periksa kedua-dua pasukan pada zum dekat dan jauh. Perhatikan bar HP, pancaran menara, arka peluru, retakan, kemusnahan teras dan gelombang kedua. Pastikan raksasa yang muncul semula bermula dengan animasi dan bar HP yang betul.
