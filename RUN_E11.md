# Main Nexus Saga E11

Permainan solo luar talian ini bermula di **Pilih Hero**. Pilih Marisa untuk mencuba empat skill berarah atau Hana untuk bermain dengan tiga skill. Tekan **Main sebagai**. Anda bermain untuk Azure di kiri. Lindungi kristal biru dan musnahkan kristal Crimson di kanan.

## Pasang pada Android

1. Gunakan telefon ARM64 dengan Android 7.0 atau lebih baharu. Log masuk ke GitHub menggunakan akaun yang mempunyai akses kepada repositori peribadi.
2. Buka [APK debug](release/E11/NEXUS-SAGA-E11-arm64-debug.apk) dan pilih **Download raw file**. Pastikan nama fail berakhir dengan `.apk`. Semak [SHA-256](release/E11/SHA256SUMS) jika alat semakan tersedia.
3. Buka fail dalam aplikasi Fail. Jika Android meminta kebenaran memasang daripada sumber ini, berikan untuk aplikasi tersebut sahaja dan tutup semula selepas pemasangan. Buka **Nexus Saga** dalam mod landskap.
4. Jika pemasangan ditolak akibat tandatangan berbeza, semak pemasangan lama dengan ID pakej yang sama. Simpan data penting sebelum mempertimbangkan nyahpasang. Nyahpasang boleh memadam data aplikasi.

Pilihan USB dengan kebenaran penyahpepijatan pada telefon sendiri, dari akar repositori

```sh
(cd release/E11 && sha256sum --check SHA256SUMS)
adb devices -l
adb install -r release/E11/NEXUS-SAGA-E11-arm64-debug.apk
adb shell monkey -p com.neoframestudio.nexussaga -c android.intent.category.LAUNCHER 1
```

Arahan pemasangan dan pelancaran ini belum diuji pada peranti dalam sesi Cloud.

## Kawalan

| Tindakan | Sentuhan | Desktop |
|---|---|---|
| Pilih dan mula | Ketik kad kemudian butang emas | 1 atau 2, kemudian Enter |
| Bergerak | Seret kayu ria kiri | W A S D |
| Serangan asas | Tahan ATK | Tahan Space |
| Kunci sasaran, lepaskan kunci | Ketik musuh, ketik tanah kosong | Klik kiri |
| Tukar cara bidikan | AUTO atau MANUAL | T |
| Guna skill | Tahan ikon, seret, lepaskan | Seret ikon dengan tetikus atau tahan kekunci skill dan halakan kursor |
| Batal | Lepas di luar lingkaran merah | Klik kanan atau Esc |
| Zum | + dan − | Roda tetikus atau = dan − |
| Pilih hero | Menu ☰ atau panel keputusan | Tab |
| Main semula | Panel keputusan | G |

**AUTO** mengutamakan sasaran berkunci dalam jarak, kemudian musuh sah paling dekat. Ketik dan lepas untuk guna sasaran itu. Jika tiada sasaran, seret untuk memilih lokasi. Dalam **MANUAL**, tahan dan seret, atau gunakan kekunci skill dengan kursor di atas tanah dalam jarak. Jejari luar menunjukkan jangkauan, garis putus-putus menunjukkan arah dan berlian emas menunjukkan destinasi. Lepaskan ketika penunjuk sah. Batal tidak menggunakan mana atau memulakan cooldown.

| Hero | Q | E | F | R |
|---|---|---|---|---|
| Marisa | Hidden Trap, maksimum dua perangkap selama 10 s | Splitting Dynamite, letupan di hujung laluan walaupun tanah kosong | Mirror Feint, dash berhenti pada halangan dan meninggalkan gema | Horn of Catastrophe, letupan tertunda dan zon perlahan |
| Hana | Pulse, serangan kawasan | Step, dash | Restore jika HP berkurang | Tiada |

Ikut wave pertama selepas 3 saat. Biarkan minion menarik tembakan tower. Keluar dari bulatan merah sebelum monster menyerang. Penjaga Relik di utara sungai memberi bonus serangan sementara. Kembali ke kristal Azure untuk memulihkan HP dengan lebih cepat.

## Jalankan sumber dan uji

Dari akar branch `phase-011-e11-moba-experience`, gunakan Godot 4.7.2 stable. Import `project.godot` dan tekan F5 atau jalankan

```sh
godot --headless --editor --import
godot --path .
```

Semakan sebelum membina APK

```sh
godot --headless --fixed-fps 60 --quit-after 300 --script tests/e11/verify.gd
godot --headless --fixed-fps 60 --script tests/e11/legacy.gd -- /tmp/roster_e09.json
godot --headless --fixed-fps 60 --script tests/rules_E08.gd -- /tmp/rules_e08.json
godot --headless --fixed-fps 60 --script tests/arena_E08.gd -- /tmp/arena_e08.json
sha256sum --check --quiet review/E09/HANA_500.sha256 review/E09/BASE_41.sha256
```

Pastikan output E11 mengandungi `E11 checks=67 failures=[]` tanpa ralat. Untuk tangkapan ulangan, gunakan sesi grafik desktop dan direktori kosong yang sedia wujud

```sh
mkdir -p /tmp/e11-review
godot --resolution 1280x720 --audio-driver Dummy --fixed-fps 60 --script tests/e11/capture.gd -- /tmp/e11-review
```

## Eksport manual Android

Gunakan Linux, Bash, Python 3, OpenJDK 21, Android SDK Platform Tools dan Build Tools 36.0.0. Tetapkan `ANDROID_HOME` kepada SDK dan pasang templat eksport 4.7.2 stable. Pastikan plugin `addons/e11_raw` diaktifkan. Pilih folder output baharu. Skrip eksport menolak laluan sedia ada.

```sh
out=$(mktemp -d)
apk="$out/NEXUS-SAGA-E11-arm64-debug.apk"
bash tools/export-android-debug.sh . Android "$apk"
python3 tools/verify_e11.py "$apk"
"$ANDROID_HOME/build-tools/36.0.0/aapt" dump badging "$apk"
```

Alat Python membandingkan bait Hana, menyemak arkib dan menjalankan data permainan yang diekstrak menggunakan Godot desktop. Ulangi pemasangan dan ujian sentuhan pada telefon untuk mengesahkan binaan Android. Kunci debug kekal di luar repositori. Hash binaan baharu boleh berubah dengan kunci dan masa eksport.
