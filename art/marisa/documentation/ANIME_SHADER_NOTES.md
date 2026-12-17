# D04 · Asas shader anime Marisa

## Menyunting dan melihat hasil

Buka [model D04](../models/MARISA_001_D04_materials_v001.blend) dalam Blender 4.3.2 dan gunakan F12 dengan Cycles. Tekan Numpad 0 untuk melihat kamera. Paparan Solid hanya menunjukkan warna asas. Untuk memeriksa bahan, pilih objek dan slot dalam Shader Editor. Setiap bahan mempunyai satu kumpulan dengan parameter bernama, satu nod Emission pada kekuatan 1 dan keluaran Surface. Tekan Tab pada kumpulan untuk meneliti nod. Simpan eksperimen ke versi baharu. Perubahan dalam definisi kumpulan dikongsi semua penggunanya.

Tiada tekstur luaran, HDRI, tambahan, skrip autorun atau pautan pustaka. Python hanya diperlukan untuk membina semula bahan atau menjalankan ujian. Setiap bahan mematikan pensampelan pancaran dalam Cycles bagi mengelakkan permukaan bercahaya menerangi objek lain. Lihat [palet](MATERIAL_PALETTE.md) dan [kod binaan](../src/D04/shade.py).

## Kawalan bersama

1. **01 Studio vectors**. Laras Combine XYZ berlabel `Key direction • world`. Vektor cahaya menuju sumber, dinormalkan daripada (−0.42, −0.68, 0.71). Medan cahaya mengambil nilai tertinggi antara hasil darab titik normal dengan arah utama dan 0.54 kali hasil darab titik dengan arah belakang (0.35, 0.83, 0.42). Ini mengekalkan perbezaan lipatan di belakang. Normal, arah pandangan dan vektor separuh menentukan kontur, pantulan dan kilau.
2. **02 Three steps**. Dua peralihan smoothstep mengadun Shadow ke Base, kemudian ke Light. Setiap ambang menggunakan julat ± Softness. Pelarasan di bawah boleh dibuat pada nod Three pigments di dalam keluarga bahan. Ton asas disusuli lapisan setempat seperti pantulan atau bayang sentuhan.

| Kumpulan | Ambang rendah | Ambang tinggi | Lebar separuh | Tujuan |
|---|---:|---:|---:|---|
| 03 Porcelain | 0.09 | 0.77 | 0.115 | Peralihan lembut sekitar pipi dan dagu |
| 04 Lavender locks | 0.17 | 0.84 | 0.075 | Bezakan lapisan rambut dalam cahaya sisi |
| 05 Woven matte | 0.096 | 0.691 | 0.065 | Asingkan lipatan tanpa memecahkan pola dam |
| 06 Reflected gold | 0.03 | 0.57 | 0.08 | Hadkan jalur terang pada logam |

## Keputusan bahan

- **Kulit dan senyuman**. Bayang sentuhan berwarna ros menggunakan AO jarak 0.018 unit dan berat 0.44. Topeng koordinat objek menambah merah lembut pada pipi, menandakan satah hidung dan menempatkan kilau kecil pada bibir bawah. Had menegak di bawah rahang mengasingkan kesan tersebut daripada tangan. Pangkal leher dan tepi rahang kekal hangat. Garis senyuman menggunakan slot asal.
- **Rambut**. Lima lapisan geometri kekal. Empat variasi bahan membezakan kecerahan, Gloss dan Occlusion pada 65 objek. U mengelilingi kelompok, V mengikut panjang. Jalur berpusat sekitar V 0.54 dengan anjakan sinus mengikut U, diperhalus oleh dua frekuensi dan digandakan dengan cahaya arah. Rim mutiara dan AO 0.024 unit memisahkan helaian. Laras Gloss dahulu jika sorotan terlalu kuat.
- **Kain dan kasut**. Kain ungu dan gading berkongsi ambang dan normal permukaan. Setiap petak menggunakan indeks bahan asal, jadi arah kamera tidak menetapkan coraknya. Sheen kain utama 0.053, gading 0.025, kulit kasut 0.23 dan tapak 0.034. Kesan sentuhan pada jahitan menggunakan AO 0.047 unit. Jalur magenta, lapik dan aksen ungu mempunyai input tersendiri.
- **Emas**. Pada 80 objek, komponen Z arah pantulan mengawal jalur langit dan lantai tiruan. Horizon 0.48, campuran pantulan 0.73 dan kilau kecil antara nilai 0.984 dengan 0.993 mengasingkan pantulan daripada bayang kemerahan. AO pendek 0.015 unit merendahkan kecerahan lekuk. Belahan loceng mempunyai bahan gelap sendiri.
- **07 Amethyst, 08 Eye whites, 09 Ink detail**. Kecerunan iris ungu gelap di atas dan cerah di bawah, garis jejari serta gelang dalaman mengikut kedudukan mata 002C. Satah putih mata mempunyai bayang di bawah kelopak. Pupil, lipatan kelopak dan garis bawah diberi bahan khusus pada slot sedia ada. Pantulan putih, dua lengkung ungu di kanan yang membentuk satu tanda, serta wajik magenta kiri kekal pada geometri asal. Tiada titik tambahan.

## Had dan pemindahan

D04 menghasilkan rupa studio melalui nod matematik dan keluaran warna terkawal. Menggerakkan lampu biasa dalam Blender tidak mengubah arah utama ini. Pantulan emas tidak memaparkan objek lain. Bayang muka sumbernya topeng lembut dan AO setempat. Medan jarak bertanda wajah dan tindak balas pencahayaan permainan kekal cadangan.

Jika pemindahan diluluskan pada masa hadapan, bawa sRGB input, ambang, nilai linear untuk topeng, UV arah rambut dan indeks bahan dam secara berasingan. Terjemah rumus kepada shader enjin, pastikan normal dan vektor cahaya berada dalam ruang yang sama, kemudian bandingkan potret, emas dan pandangan tinggi pada paparan warna setara. Semak penggantian AO masa render dengan data permukaan jika perlu. Ikat topeng muka kepada koordinat rehat atau UV yang stabil sebelum menguji deformasi. Import GLB sahaja tidak menjamin graf nod Blender dipindahkan. Tiada binaan atau ujian Godot dibuat dalam D04.
