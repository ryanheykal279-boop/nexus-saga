# NEXUS SAGA · E14 · Panduan Android

[Muat turun APK ARM64](https://raw.githubusercontent.com/ryanheykal279-boop/nexus-saga/d29b25cb9c58149a16b1ce42b532802a0d163cfb/release/E14/NEXUS-SAGA-E14-arm64-debug.apk) · [Semak SHA-256](release/E14/SHA256SUMS) · [Ujian data permainan](review/E14/android/packed.log)

Gunakan telefon Android 7.0 atau lebih baharu dengan pemproses `arm64-v8a` dan OpenGL ES 3.0. Binaan debug ini untuk ujian dalaman NEOFRAME STUDIO. Permainan solo boleh dimainkan tanpa rangkaian atau pek tambahan.

## Pasang pada telefon

1. Muat turun **NEXUS-SAGA-E14-arm64-debug.apk**. Jika pautan dalam aplikasi disekat, buka di Chrome. Pada halaman fail GitHub, pilih **Download raw file**. Arkib ZIP kod sumber bukan fail pemasangan.
2. Pastikan SHA-256 sepadan dengan [manifes keluaran](release/E14/SHA256SUMS) sebelum memasang. Jika nilainya berbeza, hentikan pemasangan.
3. Buka fail APK daripada folder Muat Turun. Jika diminta, benarkan pemasangan daripada aplikasi itu sahaja. Matikan kebenaran tersebut setelah selesai.
4. Jika E13 masih dipasang, pilih **Kemas kini**. Elakkan nyahpasang atau memadam data aplikasi kerana profil dan tetapan disimpan pada telefon.
5. Buka **Nexus Saga** dalam mod landskap. Semak bahasa, pilihan hero dan rekod setempat E13. Catat keputusan kemas kini dan sebarang mesej ralat.

## Tetapan grafik dan diagnostik

Buka **Tetapan → Grafik** menggunakan ikon gear pada menu atau semasa jeda. Mulakan dengan **Rendah** pada peranti yang belum diuji. Had FPS menetapkan had maksimum enjin. Kadar sebenar bergantung pada peranti dan keadaan permainan.

| Pratetap | Resolusi 3D | Had FPS | MSAA |
|---|---:|---:|---:|
| Rendah | 65% | 30 | Mati |
| Sederhana | 80% | 60 | Mati |
| Tinggi | 100% | 60 | 2× |
| Ultra | 100% | 60 | 4× |

- **Resolusi 3D** melaraskan beban paparan dunia. Teks dan butang kekal pada resolusi UI. Bayang, tekstur medan, perincian medan, kesan visual, had bingkai dan MSAA boleh dilaraskan berasingan. Sokongan MSAA bergantung pada pemacu.
- Untuk melihat bacaan, pilih **Diagnostik → Hidup**. Tutup tetapan dan kembali ke permainan. Pilih **Mati** untuk menyembunyikan panel. Tutup dan buka semula aplikasi untuk menguji pemulihan tetapan.
- Catat FPS semasa, purata FPS, ms setiap bingkai, panggilan lukisan (DC), anggaran segi tiga 3D (△~), memori statik enjin (MEM) dan pratetap. Tanda + menunjukkan ubah suai. MEM tidak merangkumi semua memori proses Android.

## Ujian perlawanan ringkas

1. Ketik **Pilih Hero** dan cuba kedua-dua hero secara bergilir. Gunakan carian, penapis dan pratonton. Ketik **Sedia → Main**, pilih bidikan automatik atau manual dan mulakan perlawanan.
2. Seret kayu ria kiri. Dengan jari kedua, tahan ikon kemahiran dan seret untuk membidik. Lepaskan untuk menggunakan kemahiran atau lepas di luar bulatan pembatalan. Ketik musuh untuk mengunci sasaran dan ketik tanah untuk melepaskannya.
3. Cuba Cermin Marisa ketika minion bertembung di lorong tengah. Perhatikan perubahan bacaan apabila klon muncul, ketika klon pecah dan selepas kesan hilang. Cuba juga perangkap, dinamit dan tanduk. Uji ketiga-tiga kemahiran Hana dalam perlawanan lain.
4. Uji jeda, sambung, pertukaran aplikasi, takuk paparan, papan kekunci maya, audio, kemenangan, kekalahan, ulang main dan kembali ke menu.
5. Untuk membandingkan pratetap, kekalkan model telefon, orientasi, tahap zum, hero dan keadaan arena yang sama. Rekod model, versi Android, suhu, tempoh dan bacaan selepas beberapa minit bermain. Bezakan prestasi berterusan daripada kadar sesaat semasa melahu.

## Pemasangan melalui USB

Benarkan penyahpepijatan USB pada telefon ujian dan sahkan komputer. Dari direktori utama projek, semak fail dan peranti.

```sh
(cd release/E14 && sha256sum --check SHA256SUMS)
adb devices -l
adb shell getprop ro.product.cpu.abilist
```

Jika semakan fail berjaya, satu peranti mempunyai status `device` dan senarai ABI mengandungi `arm64-v8a`, jalankan arahan ini.

```sh
adb install -r release/E14/NEXUS-SAGA-E14-arm64-debug.apk
adb shell monkey -p com.neoframestudio.nexussaga -c android.intent.category.LAUNCHER 1
```

Jika Android memaparkan `INSTALL_FAILED_UPDATE_INCOMPATIBLE`, semak sijil binaan terdahulu. Jangan padam aplikasi lama tanpa menyimpan data yang diperlukan.

## Pembangunan dan semakan eksport

Gunakan Godot 4.7.2 stable pada cabang `phase-014-mobile-performance-foundation`. Buka `project.godot` dan tekan **F5**. Titik mula kekal `res://e13/main.tscn`. Pada desktop, gunakan WASD untuk bergerak, Space untuk menyerang, Q/E/F dan R bagi Marisa untuk membidik, Esc untuk batal, T untuk menukar mod, P untuk jeda dan C untuk tetapan.

Untuk menguji data APK, gunakan Python 3.11+, OpenJDK 21, Godot dan Android SDK Build Tools 36.0.0. Tetapkan `ANDROID_HOME` kepada direktori SDK. Jalankan hanya pada APK yang dipercayai kerana pengesah menjalankan kod permainan dengan Godot desktop.

```sh
python3 -B tools/verify_e14.py release/E14/NEXUS-SAGA-E14-arm64-debug.apk \
  --previous release/E13/NEXUS-SAGA-E13-arm64-debug.apk
```

Pengesah menyemak tandatangan, identiti pakej, ABI, CRC, rujukan sumber, fail asal Hana dan shader. Godot desktop menjalankan aliran 20 skrin daripada data APK dan dua proses berasingan menguji pemulihan tetapan serta laluan luar talian. [ADB](review/E14/android/adb.txt) tidak mengesan telefon atau emulator. Pemasangan, pelancaran, input, audio dan prestasi E14 pada Android fizikal masih belum diuji.

Untuk eksport pembangunan, gunakan templat Android Godot 4.7.2 stable dan Android SDK Platform Tools. Pastikan pemalam `addons/e11_raw` aktif. Gunakan direktori keluaran baharu dan simpan kunci di luar projek.

```sh
godot --headless --editor --import
out=$(mktemp -d)
apk="$out/NEXUS-SAGA-E14-arm64-debug.apk"
bash tools/export-android-debug.sh . Android "$apk" &&
  (cd "$out" && sha256sum --check SHA256SUMS) &&
  python3 -B tools/verify_e14.py "$apk"
```

Sertakan `--previous` untuk memeriksa kesinambungan sijil dengan APK E13 asal. Binaan debug menggunakan kunci berlainan tidak boleh menggantikan pemasangan terdahulu secara terus.
