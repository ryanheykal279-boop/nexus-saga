# Migrasi GitHub Fasa 002.1

Repositori ini menggunakan akar checkout sebagai direktori projek Godot dalam workflow Android. Import sumber Fasa 001 dan 002 dengan nama, struktur direktori dan kandungan asal. Sertakan `project.godot`, babak dan sumber Godot, skrip, shader, animasi, model Blender, GLB, tekstur, fail `.uid` dan konfigurasi import sumber yang berkaitan.

## Fail untuk pemindahan

- Senaraikan kandungan sumber asal dan hasilkan manifest SHA-256 sebelum pemindahan. Jika workspace lama tiada akses GitHub, bina ZIP sumber daripada senarai yang telah diperiksa. Uji ZIP, kemudian bandingkan setiap hash selepas pengekstrakan dan selepas checkout daripada GitHub.
- Simpan APK asal, bukti ujian dan manifest SHA-256 masing-masing dalam pakej berasingan. APK debug yang dijana oleh CI ialah hasil binaan baharu.
- Semak fail yang hendak ditambah, termasuk `export_presets.cfg`, fail Gradle dan dokumentasi. Kecualikan nilai token, kata laluan, laluan mesin lama dan bahan penandatanganan. `.gitignore` melindungi nama fail lazim. Semak kandungan sebelum membuat komit.
- Semak saiz fail Blender, GLB dan tekstur sebelum push. GitHub menyekat fail Git biasa yang melebihi 100 MiB. Semak baki kuota sebelum menggunakan Git LFS pada pelan RM0.

## Keserasian Godot

Kenal pasti versi enjin asal daripada dokumentasi dan rekod binaan. Semak juga `config/features` dalam `project.godot` untuk versi ciri projek. Uji import dan jalankan babak utama menggunakan Godot 4.7.2 pada salinan kerja sumber asal. Rekod ralat import, shader, animasi dan skrip, kemudian bandingkan fungsi permainan dengan bukti ujian asal. Kekalkan fail asal untuk perbandingan hash.

## APK debug

Setelah `project.godot` dan `export_presets.cfg` tersedia, buka **Actions → Build Android debug APK → Run workflow**. Masukkan nama preset Android asal. Workflow menggunakan Godot 4.7.2 dan menyediakan Android SDK Platform 35 dan 36 serta Build-Tools 35.0.1 dan 36.0.0. Muat turun APK dan `SHA256SUMS` daripada artifak `nexus-saga-debug` dalam tempoh satu hari. Jalankan secara manual dalam baki minit dan storan GitHub Actions yang termasuk dalam pelan.

Untuk menggunakan SDK dan templat yang dipasang dalam persekitaran Cloud ini, jalankan arahan berikut dari akar repositori. Gantikan `Android` dengan nama preset yang sebenar. Gunakan direktori output baharu bagi setiap binaan.

```bash
export ANDROID_HOME=/workspace/.nexus-android/sdk
export XDG_DATA_HOME=/workspace/.nexus-android/godot-data
bash tools/export-android-debug.sh . Android /workspace/scratch/nexus-debug/nexus-saga-debug.apk
```

Persediaan ini menyasarkan eksport menggunakan templat APK prabina dan kunci debug tempatan yang dijana Godot. Jika preset asal menggunakan Gradle atau pemalam Android, sahkan keperluan JDK, NDK, CMake dan Gradle berdasarkan sumber asal terlebih dahulu.
