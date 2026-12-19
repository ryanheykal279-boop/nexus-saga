# Main Nexus Saga E13

[Muat turun APK debug ARM64](release/E13/NEXUS-SAGA-E13-arm64-debug.apk) · [SHA-256](release/E13/SHA256SUMS) · [Log ujian data APK](review/E13/packed.log)

E13 ialah permainan solo luar talian. Anda bermain untuk Azure. **Lindungi kristal biru di kiri dan musnahkan kristal merah di kanan.**

## Pasang pada Android

Gunakan telefon Android 7.0 (API 24) atau lebih baharu yang menyokong `arm64-v8a` dan OpenGL ES 3.0. Binaan ujian dalaman ini menggunakan ID pakej `com.neoframestudio.nexussaga`, versi `0.13.0-debug` dan kod `113`.

| Binaan E13 | Nilai |
|---|---|
| Fail | `NEXUS-SAGA-E13-arm64-debug.apk` |
| Saiz | 42 425 348 bait (40.46 MiB) |
| SHA-256 fail | `9d5d8406da2cadb93b4ce6c250ea4fe184bba63492e030fb98c10949c48cdee0` |

1. Muat turun fail `.apk` daripada pautan di atas. Di GitHub, pilih **Download raw file**. Bandingkan SHA-256 fail dengan [nilai yang diterbitkan](release/E13/SHA256SUMS). Hentikan pemasangan jika nilainya berbeza.
2. Buka APK melalui aplikasi Fail. Jika diminta, benarkan pemasangan daripada aplikasi itu sahaja. Matikan semula kebenaran selepas memasang.
3. Buka **Nexus Saga** dalam mod landskap. Ketik untuk melangkau paparan studio dan tajuk. Tunggu sehingga arena dan pratonton hero selesai dimuatkan.

Untuk memasang melalui USB, benarkan penyahpepijatan USB pada telefon ujian dan sahkan komputer anda. Jalankan arahan ini dari direktori utama repositori.

```sh
(cd release/E13 && sha256sum --check SHA256SUMS)
adb devices -l
adb shell getprop ro.product.cpu.abilist
```

Teruskan jika semakan fail memaparkan `OK`, telefon berstatus `device` dan senarai ABI mengandungi `arm64-v8a`.

```sh
adb install -r release/E13/NEXUS-SAGA-E13-arm64-debug.apk
adb shell monkey -p com.neoframestudio.nexussaga -c android.intent.category.LAUNCHER 1
```

Jika Android memaparkan `INSTALL_FAILED_UPDATE_INCOMPATIBLE`, semak sijil APK lama. Gunakan binaan yang ditandatangani dengan kunci sama atau telefon ujian lain. Nyahpasang boleh memadam profil tempatan.

## Cuba kedua-dua hero

1. Di menu utama, ketik **BM** untuk menukar bahasa atau ikon gear untuk melaras grafik dan audio. Buka **Profil** untuk melihat rekod perlawanan pada peranti ini.
2. Tekan **Pilih Hero**, cari Hana atau Marisa dan ketik potretnya. Jika tiada hasil, kosongkan carian dan penapis. Seret pada pratonton untuk memutar hero atau gunakan dua jari untuk zum.
3. Tekan **Sedia** untuk ke lobi. Semak **Kemahiran** atau **Kostum**, kemudian kembali ke lobi dan tekan **Main**.
4. Pilih bidikan **Automatik** atau **Manual**, tekan **Seterusnya** dan semak nama hero. Tekan **Mula perlawanan**. Selepas ketibaan hero, ikut minion ke lorong tengah.
5. Ketik ikon jeda di kanan atas. Buka **Tetapan**, ubah bahasa dan kembali ke skrin jeda. Tekan **Teruskan** untuk menyambung perlawanan. Selepas menang atau kalah, pilih **Main semula**, **Pilih hero** atau **Menu utama**.

| Tindakan | Sentuhan | Desktop |
|---|---|---|
| Bergerak | Seret kayu ria kiri | W A S D |
| Serangan asas | Tahan butang serang | Tahan Space |
| Kunci atau lepaskan sasaran | Ketik musuh atau tanah kosong | Klik kiri |
| Tukar mod bidikan | Ketik AUTO atau MANUAL | T |
| Guna kemahiran | Tahan ikon, seret dan lepas | Halakan kursor sambil menahan Q, E, F atau R, kemudian lepas |
| Batal bidikan | Lepas di luar bulatan merah | Esc semasa membidik |
| Zum arena | Ketik + atau − | Roda tetikus |
| Jeda atau sambung | Ikon jeda atau **Teruskan** | P |
| Tetapan perlawanan | Ikon gear | C |

Hana mempunyai tiga kemahiran aktif (Q, E, F). Marisa mempunyai empat (Q, E, F, R). Cuba **Cermin** Marisa untuk meninggalkan bayangan di tempat asal. Tukar hero dan cuba **Pulih** Hana apabila HP berkurang.

## Jalankan sumber

Gunakan Godot 4.7.2 stable dan buka `project.godot` pada cabang `phase-013-neoframe-ui-system`. Tekan F5 untuk bermula di `res://e13/main.tscn` atau jalankan arahan berikut dari direktori utama repositori.

```sh
godot --headless --editor --import
godot --path .
```

Permainan menyimpan pilihan hero, bahasa, grafik, audio dan rekod perlawanan dalam `user://nexus_e13.json`. Gunakan direktori sementara baharu bagi setiap [ujian aliran](tests/e13/flow.gd) supaya profil ujian berasingan daripada profil pemain.

```sh
profile=$(mktemp -d)
HOME="$profile" XDG_DATA_HOME="$profile/data" godot --headless \
  --fixed-fps 60 --quit-after 5000 --script tests/e13/flow.gd
```

Cari `E13 FLOW PASS` tanpa ralat atau amaran Godot. Ujian merangkumi 20 skrin, empat saiz paparan dengan simulasi kawasan selamat, tetapan, pemilihan hero, pertempuran, jeda, kemenangan dan kekalahan.

## Semak data APK

Gunakan Linux, Python 3, Godot 4.7.2 stable, OpenJDK 21 dan Android SDK Build Tools 36.0.0. Tetapkan `ANDROID_HOME` kepada direktori SDK. Jalankan [skrip semakan](tools/verify_e13.py) hanya pada APK daripada sumber yang dipercayai kerana ia menjalankan kod permainan.

```sh
(cd release/E13 && sha256sum --check SHA256SUMS) &&
  python3 tools/verify_e13.py release/E13/NEXUS-SAGA-E13-arm64-debug.apk
```

Skrip menyemak tandatangan v2 dan v3, ID pakej, versi, ABI, CRC arkib dan pautan sumber termasuk adegan, potret, latar `skyline.png` serta fon. Ia membandingkan bait model dan tekstur asal Hana, lesen fon OFL dan shader dengan sumber projek. Seterusnya, Godot desktop memuatkan data APK melalui `--main-pack` dan menjalankan ujian aliran dengan profil sementara.

Untuk binaan di atas, [semakan eksport](release/E13/verification.txt) merekodkan Combat 46/46, Arena 21/21 dan satu penandatangan yang sah bagi skim v2 dan v3. [Manifest Android](review/E13/manifest.txt) mengesahkan API sasaran 36 dan paparan landskap. [Ujian data APK](review/E13/packed.log) lulus 205/205 semakan merentas 20 skrin tanpa ralat atau amaran Godot.

**Pemasangan dan pelancaran pada Android belum diuji.** [ADB](review/E13/adb.txt) tidak menyenaraikan peranti dan emulator tiada dalam persekitaran ujian. Semak sentuhan serentak, papan kekunci skrin, takuk paparan, bunyi, sambungan semula selepas menukar aplikasi serta prestasi perlawanan panjang pada telefon sebenar.

## Eksport binaan debug baharu

Pasang Android SDK Platform Tools dan templat eksport Android Godot 4.7.2 stable. Pastikan pemalam `addons/e11_raw` aktif untuk menyertakan fail asal Hana. Gunakan direktori keluaran baharu setiap kali.

```sh
out=$(mktemp -d)
apk="$out/NEXUS-SAGA-E13-arm64-debug.apk"
bash tools/export-android-debug.sh . Android "$apk" &&
  (cd "$out" && sha256sum --check SHA256SUMS) &&
  python3 tools/verify_e13.py "$apk"
```

Skrip eksport menjalankan ujian Combat dan Arena sebelum menghasilkan APK. Setiap binaan mempunyai fail `SHA256SUMS` sendiri. Simpan kunci debug dan kelayakan di luar repositori.
