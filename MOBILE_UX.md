# Nexus Saga · Kawalan mudah alih

Buka `project.godot` dengan **Godot 4.7.2 Standard** dan tekan **F5**. Jika menggunakan `NEXUS_SAGA_E10_MOBILE_UX_FIXED.zip`, ekstrak keseluruhan ZIP ke folder kosong dahulu. Tunggu sehingga Godot selesai mengimport aset. Pilih kad **Hana** atau **Marisa** dan tekan **Main**. Musnahkan kristal merah sambil mempertahankan kristal biru.

![Marisa membidik Splitting Dynamite dalam arena latihan](review/MobileUX/aim.png)

## Bermain dengan dua ibu jari

- Seret joystick kiri untuk bergerak. Dengan Marisa, seret pendek untuk berjalan atau lebih jauh untuk berlari.
- Ketik **Serang** untuk satu serangan atau tahan untuk menyerang semula apabila tersedia. Lingkaran di lantai menunjukkan jarak serangan ketika butang ditahan.
- Pilih **1 MOBA**, **2 ¾** atau **3 Dekat** di tengah atas. Kamera tiga suku menyesuaikan bingkai secara mendatar mengikut lawan. Kamera dekat memudahkan semakan watak.
- **Reset** memulakan pusingan baharu. **Hero** kembali ke skrin pilihan. Kedua-duanya menamatkan pusingan semasa.

| Kawalan | Hana | Marisa |
|---|---|---|
| WASD / joystick | Bergerak | Bergerak |
| Space / Serang | Serangan asas | Kad sihir |
| Q | Denyut kawasan | Hidden Trap |
| E | Pecut mengikut arah semasa | Splitting Dynamite |
| F | Pulih | — |
| Shift | — | Mirror Feint |
| R | Main semula selepas keputusan | Horn of Catastrophe |
| 1 / 2 / 3 | Pilih kamera | Pilih kamera |
| G / Tab | Reset / Hero | Reset / Hero |
| T | — | Tambah musuh latihan |
| Esc | Jeda | Batal bidikan dan lepaskan sasaran |

## Menentukan sasaran

**Hana** menggunakan sasaran terdekat dalam jarak serangan asal. Penanda pada kaki musuh menunjukkan pilihan itu. Q, E dan F terus bertindak apabila ditekan.

**Marisa** boleh bergerak sambil membidik. Ketik kemahiran untuk menggunakan sasaran semasa. Ketik badan musuh untuk mengikut pergerakannya atau ketik tanah untuk menyimpan lokasi. **Kunci** memilih musuh kelihatan yang terdekat dalam lapan unit. Ketik musuh yang sama sekali lagi atau tekan **Lepaskan** untuk kembali ke mod automatik. Kunci turut dilepaskan apabila sasaran tewas atau tidak kelihatan. Serangan asas masih mengikut peraturan E09 dan boleh memilih musuh lain dalam jarak jika sasaran asal terlalu jauh.

Untuk bidikan manual, tahan ikon kemahiran dan seret mengikut arah skrin. Kamera berundur sementara untuk menunjukkan sasaran. Lingkaran luar menunjukkan jarak maksimum dan lingkaran berwarna menunjukkan kawasan kesan. Bagi Mirror Feint, anak panah menunjukkan arah pecut dan lingkaran berada di tempat klon ditinggalkan. Lepaskan jari untuk menggunakan kemahiran atau seret ke **Batal** dan lepaskan tanpa menggunakan mana atau memulakan masa tunggu. Selepas itu kamera kembali ke pilihan asal.

## Paparan daripada Godot

| Skrin | Paparan |
|---|---|
| Pilihan hero | [Hana dan Marisa](review/MobileUX/menu.png) |
| Hana | [MOBA](review/MobileUX/hana.png) · [Tiga suku](review/MobileUX/hana_duel.png) |
| Marisa | [MOBA](review/MobileUX/marisa.png) · [Tiga suku](review/MobileUX/camera_2.png) · [Dekat](review/MobileUX/camera_3.png) |
| Kemahiran | [Bidikan](review/MobileUX/aim.png) · [Horn of Catastrophe](review/MobileUX/horn.png) |

## Skop dan pengesahan

Asas kerja ialah E09 `7975707201998b735447cb27e3ae8e5eabeae171`. Semua perubahan ada pada branch `phase-006-mobile-ux`. Grafik kawalan dilukis dalam Godot menggunakan bentuk geometri dan simbol asal projek. Aset, rig, bahan, tekstur, shader, logik pertempuran dan tetapan eksport asal dikekalkan. Hana kekal dengan pose statik E09. Sebelas slot suara Marisa masih kosong.

Pada klon penuh, semakan SHA-256 terhadap E09 meliputi 500 fail Hana, 58 fail dalam `prototype/marisa`, 15 fail dalam `assets` dan 11 fail dalam `roster/hana`. ZIP projek menyertakan aset yang diperlukan semasa bermain. Rekod dan alat bernama E09 merujuk kepada checkpoint lama. Gunakan `tools/verify_mobile_ux.py` untuk versi ini.

Uji dalam salinan bersih sebelum membuka editor. Python 3 dan `godot` versi 4.7.2 perlu tersedia dalam PATH.

```sh
python3 tools/verify_mobile_ux.py
```

Skrip menyemak manifest, mengimport projek tanpa cache, menjalankan ujian pertempuran, arena, E08, E09 dan sentuhan, kemudian membuka semula projek. Untuk menghasilkan lapan paparan baharu selepas import, jalankan dengan paparan grafik aktif.

```sh
mkdir -p ../paparan
godot --fixed-fps 20 --script tests/mobile_ux.gd -- ../paparan
```

Ujian menggunakan peristiwa sentuhan Godot pada komputer. Ruang selamat simulasi ialah 1430 × 730 pada kanvas 1600 × 800 dengan anjakan 83 × 35. Ujian susun atur turut memeriksa 1280 × 720, 1600 × 720 dan 1280 × 960. Nilai `--fixed-fps` menetapkan langkah masa simulasi. Prestasi, keselesaan ibu jari, potongan skrin dan penghantaran sentuhan Android sebenar masih perlu dinilai pada telefon. Tiada APK dalam pakej ini.
