# Main Nexus Saga E12

[APK debug ARM64](release/E12/NEXUS-SAGA-E12-arm64-debug.apk) · [SHA-256](release/E12/SHA256SUMS) · [Laporan APK](APK_E12_REPORT.md) · [Galeri permainan](review/E12/README.md)

E12 ialah permainan solo luar talian. Anda bermain untuk Azure di sebelah kiri. **Lindungi kristal biru dan musnahkan kristal merah** di sebelah kanan.

## Pasang pada Android

Gunakan telefon Android 7.0 (API 24) atau lebih baharu yang menyokong `arm64-v8a` dan OpenGL ES 3.0. ID pakej ialah `com.neoframestudio.nexussaga`, dengan versi `0.12.0-debug` dan kod `112`. Binaan debug ini untuk ujian dalaman.

1. Buka pautan APK di atas. Jika menggunakan GitHub, log masuk dengan akaun yang mempunyai akses kepada repositori dan pilih **Download raw file**. Pastikan fail berakhir dengan `.apk`. Semak SHA-256 fail dengan [nilai binaan akhir](release/E12/SHA256SUMS) kerana kedua-dua binaan E12 menggunakan nama fail dan nombor versi yang sama. Hentikan pemasangan jika nilainya berbeza.
2. Buka fail melalui aplikasi Fail. Jika diminta, benarkan pemasangan daripada aplikasi itu sahaja. Matikan semula kebenaran ini selepas memasang.
3. Buka **Nexus Saga** dalam mod landskap. Pada skrin **Pilih Hero**, ketik **BM** untuk menukar bahasa antara Bahasa Melayu, Inggeris dan Jepun. Ketik **Kawalan** untuk bantuan.
4. Pilih Hana atau Marisa, kemudian ketik **Main sebagai**. Tunggu kiraan ketibaan tamat sebelum bergerak atau menyerang.

Untuk memasang melalui USB, aktifkan penyahpepijatan USB pada telefon sendiri dan benarkan komputer itu. Dari direktori utama repositori, semak bahawa `adb devices -l` menyenaraikan telefon dengan status `device` sebelum memasang.

```sh
(cd release/E12 && sha256sum --check SHA256SUMS)
adb devices -l
adb shell getprop ro.product.cpu.abilist
adb install -r release/E12/NEXUS-SAGA-E12-arm64-debug.apk
adb shell monkey -p com.neoframestudio.nexussaga -c android.intent.category.LAUNCHER 1
```

Jika Android menolak kemas kini dengan `INSTALL_FAILED_UPDATE_INCOMPATIBLE`, semak tandatangan binaan lama. Gunakan binaan dengan kunci yang sama atau pasang pada peranti ujian lain. Sandarkan data penting sebelum mempertimbangkan nyahpasang kerana tindakan itu boleh memadam data aplikasi.

## Kawalan

| Tindakan | Sentuhan | Desktop |
|---|---|---|
| Pilih dan mula | Ketik kad dan butang emas | 1 untuk Hana atau 2 untuk Marisa, kemudian Enter |
| Bahasa dan bantuan | Butang bahasa dan Kawalan di menu | L untuk bahasa, H untuk bantuan di menu |
| Bergerak | Seret kayu ria kiri | W A S D |
| Serangan asas | Tahan butang Serang di kanan bawah | Tahan Space |
| Kunci atau lepaskan sasaran | Ketik musuh atau tanah kosong | Klik kiri |
| Tukar mod bidikan | Ketik AUTO atau MANUAL | T |
| Kemahiran | Tahan ikon, seret dan lepas | Seret ikon dengan tetikus atau tahan Q, E, F atau R dan halakan kursor |
| Batal bidikan | Lepas di luar bulatan merah | Esc atau klik kanan |
| Zum | Ketik + atau − | Roda tetikus atau kekunci = dan − |
| Kembali ke pilihan hero | Menu ☰ atau Pilih hero pada keputusan | Tab |
| Main semula | Main semula pada keputusan | G |

Dalam **AUTO**, ketik kemahiran berarah untuk membidik musuh berkunci dalam jangkauan atau musuh sah terdekat. Jika tiada sasaran, seret untuk memilih lokasi. Dalam **MANUAL**, seret dari ikon atau letakkan kursor dalam jangkauan sambil menahan kekunci. Lepas apabila tertera **Lepas untuk guna**. Pembatalan mengekalkan mana dan tidak memulakan masa pemulihan kemahiran.

| Hero | Q | E | F | R |
|---|---|---|---|---|
| Hana | Denyut menyerang kawasan sasaran | Langkah bergerak pantas sehingga halangan | Pulih memulihkan sehingga 310 HP apabila cedera | Tiada |
| Marisa | Perangkap menyebabkan unit dalam kawasan letupan pening selama 1.2 saat. Maksimum dua perangkap, 10 saat setiap satu | Dinamit meletup di titik sasaran walaupun kosong | Cermin meninggalkan bayangan yang mengumpan musuh dan meletup | Tanduk menjatuhkan Fat Clown selepas 0.55 saat dan meninggalkan zon perlahan selama 4 saat |

**Petua perlawanan pertama**

Ikut minion di lorong tengah apabila gelombang pertama keluar selepas 3 saat. Biarkan minion menarik tembakan menara merah. Keluar dari kawasan serangan raksasa sebelum hentaman. Kalahkan Penjaga Relik di utara sungai untuk bonus kerosakan selama 40 saat. Kembali ke kristal biru untuk memulihkan HP dengan lebih cepat.

## Jalankan sumber dan ujian

Gunakan Godot 4.7.2 stable pada cabang `phase-012-premium-moba-visual-upgrade`. Buka `project.godot` dan tekan F5 atau jalankan dari direktori utama.

```sh
godot --headless --editor --import
godot --path .
```

Untuk semakan pantas daripada sumber, jalankan arahan ini dan cari `E12 FINAL SMOKE PASS` tanpa ralat atau amaran Godot.

```sh
godot --headless --fixed-fps 60 --quit-after 600 --script tests/e12/final_smoke.gd
```

Rujuk [laporan E12](PHASE_E12_REPORT.md) untuk keputusan ujian mekanik, adegan, input dan integriti aset. [Panduan pertukaran aset](ASSET_REPLACEMENT_E12.md) menerangkan cara mengganti komponen menara, minion atau raksasa tanpa mengubah AI.

## Semak APK yang dimuat turun

Dari direktori utama projek, gunakan Python 3 dan Godot 4.7.2 stable. [Skrip semakan](tools/verify_e12.py) memeriksa integriti ZIP, pustaka ARM64, fail permainan dan aset kedua-dua hero. Skrip ini mengekstrak data permainan ke arkib sementara dan memuatkannya dengan `--main-pack` dalam Godot desktop. Pilihan `--smoke` menjalankan hanya [ujian ringkas](tests/e12/final_smoke.gd) terhadap data itu.

```sh
(cd release/E12 && sha256sum --check SHA256SUMS)
python3 tools/verify_e12.py --smoke release/E12/NEXUS-SAGA-E12-arm64-debug.apk
```

Lihat [tandatangan dan arkib](release/E12/verification.txt), [manifest Android](review/E12/manifest.txt), [ujian data APK](review/E12/packed.log) dan [status ADB](review/E12/adb.txt). Tiada peranti Android disambungkan atau emulator tersedia semasa semakan ini. Pemasangan, pelancaran, sentuhan sebenar dan prestasi telefon masih perlu [diuji pada peranti](KNOWN_ISSUES_E12.md).

## Eksport binaan debug baharu

Gunakan Linux, Bash, Python 3, OpenJDK 21, Android SDK Platform Tools, Build Tools 36.0.0 dan templat eksport Godot 4.7.2 stable. Tetapkan `ANDROID_HOME` kepada direktori SDK. Aktifkan pemalam `addons/e11_raw` supaya model dan tekstur Hana disertakan dalam bentuk asal. Pilih direktori keluaran baharu dan simpan kunci debug di luar repositori.

```sh
out=$(mktemp -d)
apk="$out/NEXUS-SAGA-E12-arm64-debug.apk"
bash tools/export-android-debug.sh . Android "$apk"
(cd "$out" && sha256sum --check SHA256SUMS)
"$ANDROID_HOME/build-tools/36.0.0/apksigner" verify --verbose "$apk"
"$ANDROID_HOME/build-tools/36.0.0/aapt" dump badging "$apk"
"$ANDROID_HOME/build-tools/36.0.0/aapt" dump xmltree "$apk" AndroidManifest.xml
python3 tools/verify_e12.py --smoke "$apk"
```

Skrip eksport menjalankan ujian wajib Combat dan Arena. Bagi setiap binaan baharu, gunakan nilai SHA-256 yang dijana dalam direktori keluarannya sendiri. Simpan hanya APK, `SHA256SUMS` dan `verification.txt` untuk edaran ujian. Jangan sertakan kunci debug, kelayakan atau fail sampingan `.idsig`.
