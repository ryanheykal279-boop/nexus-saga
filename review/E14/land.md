# E14 · Terrain dan tumbuhan

[Log semakan](land.log) · [Skrip](../../tests/e14/land.gd)

Godot 4.7.2 dalam mod headless menguji kedudukan kamera ortografik pada 1280 × 720 dengan saiz kamera 16. Skrip mengunjurkan kotak sempadan setiap kumpulan ke skrin dan mengira jumlah segi tiga berdasarkan indeks mesh. Jadual menjumlahkan peta, tumbuhan dan tompok bayang yang melepasi semakan itu. Bacaan ini **anggaran geometri**, bukan bacaan draw call GPU, masa bingkai atau FPS telefon.

| Kamera (x,z) | E13 kumpulan / segi tiga | E14 Ultra | E14 High | E14 Low |
|---|---:|---:|---:|---:|
| (0, 0) | 89 / 111,784 | 57 / 67,356 | 54 / 66,460 | 43 / 59,474 |
| (−35, 0) | 70 / 78,973 | 41 / 51,927 | 40 / 51,211 | 35 / 47,656 |
| (−14, 10) | 74 / 102,360 | 49 / 70,074 | 45 / 68,950 | 37 / 63,330 |
| (−22, −24) | 70 / 69,072 | 44 / 49,493 | 43 / 49,049 | 33 / 44,635 |

Kumpulan tanah dan jalan bertambah daripada 11 kepada 15 di tengah peta kerana saiz jubin lebih kecil. Pengurangan utama datang daripada pengelompokan tumbuhan mengikut spesies. Pada Ultra, 78 kumpulan taman turun kepada 42 di lokasi yang sama.

- Segi tiga asal kekal utuh. Penempatan dalam jubin membolehkan enjin mengabaikan kawasan di luar kamera. Semua jubin bagi lapisan yang sama berkongsi bahan.
- Setiap spesies mempunyai MultiMesh dengan kapasiti tetap. Penapisan kamera memasukkan hanya tumbuhan yang diperlukan dalam bahagian aktif penimbal. Lebihan satu meter mengurangkan pengiraan semula ketika kamera bergerak. Kamera perspektif menggunakan penapisan biasa enjin. Kos imbasan semasa peralihan besar serta RAM bagi senarai transformasi perlu disemak pada peranti.
- Tetapan detail mengubah kepadatan rumput, bunga, herba dan debunga secara deterministik. Pokok, dinding, semak penanda laluan dan tanda kem kekal. Tetapan bayang menapis tompok kecil yang dibentuk mengikut tanah ketika arena dimuatkan. Tiada peta bayang masa nyata baharu.
- Tekstur hingar satu saluran yang dikongsi oleh tanah, laluan, sungai dan dedaun menggunakan 128, 192, 288 atau 384 piksel setiap sisi, dengan mipmap. Satu sumber 384 piksel dikekalkan dalam RAM supaya Ultra boleh dipulihkan tanpa kehilangan kualiti. Tetapan ini tidak mengubah tekstur karakter.

Semakan meliputi empat tahap, pemulihan Ultra, pan dan zum, kamera perspektif serta penukaran tetapan bayang, detail dan tekstur secara berasingan. Kamera yang berubah boleh mengekalkan beberapa instans tambahan dalam kawasan penampan. Jalankan dari akar projek dengan `godot --headless --quit-after 200 --script tests/e14/land.gd`. Pastikan log mengandungi `LAND PASS` dan tiada ralat. Untuk perbandingan E13, gunakan skrip yang sama dengan laluan mutlak dan `--path` ke salinan E13 yang telah diimport.
