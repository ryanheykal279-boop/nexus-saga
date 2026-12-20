# E14 · Pergerakan, bidikan dan kamera

[27 semakan lulus](motion.log) dengan Godot 4.7.2 dalam Cloud. [Skrip ujian](../../tests/e14/motion.gd) memuatkan arena Marisa, menghantar input melalui viewport dan menggerakkan simulasi secara terkawal pada 60 langkah fizik sesaat.

- **Gerakan.** Jejari mati ialah 5 unit pada kayu ria berjejari 64 unit logik. Gerakan perlahan tersedia sebaik sahaja ambang dilepasi. Pecutan ialah 16 unit input sesaat dan nyahpecutan 24. Gerakan penuh mengambil paling lama empat langkah dari rehat dan tiga langkah untuk berhenti. Pembalikan membuang arah lama serta-merta. Ini ialah bilangan langkah simulasi, belum mengukur latensi sentuhan peranti.
- **Sentuhan.** Tiga jari boleh memegang kawalan gerakan, serangan dan bidikan secara berasingan. Logik permainan terus menangguhkan serangan asas semasa membidik. Batal daripada sistem operasi atau Escape tidak memotong gerakan jari lain. Jeda membatalkan semua tangkapan dan mengosongkan momentum. Ujian awal mengesan zum roda tetikus mengubah kelajuan ketika menyeret kayu ria. Pembetulan menggunakan pemetaan jejari hanya apabila koordinat baharu diterima daripada pemilik kayu ria.
- **Sasaran.** Ketikan badan dan bar HP berkongsi jejari 52 unit. Kelebihan 6 unit kepada sasaran sedia ada membantu kekalkan kunci apabila musuh bertindih. Musuh tersembunyi tidak mendapat keutamaan. Bidikan di luar gelang memadam pratonton sebelumnya. Penunjuk impak serangan asas muncul selama 0.16 saat apabila serangan mengenai sasaran.
- **Kamera.** Kamera mengejar lompatan jauh dengan lebih pantas dan mengekalkan bingkai selama 85 ms ketika bidikan dilepas. Mod gerakan dikurangkan menyekat zum automatik, anjakan Horn dan gegaran. Zum manual kekal tersedia.
- **Had.** Ujian ini tidak mengukur FPS, kelewatan sebenar paparan, gangguan aplikasi Android atau ketepatan jari pada tepi skrin. Uji sambil bergerak dan membidik dalam pertarungan sebenar pada telefon, termasuk pembatalan sistem, sambung semula aplikasi dan tekan tiga jari.

## Jalankan semula

Dari akar projek selepas import sumber, gunakan profil sementara.

```sh
p=$(mktemp -d)
HOME="$p" XDG_DATA_HOME="$p/data" godot --headless --fixed-fps 60 --quit-after 5000 --script tests/e14/motion.gd
```

Pastikan log berakhir dengan `E14 motion checks=27 failures=0` dan tiada ralat skrip. Proses yang sampai ke had bingkai tanpa ringkasan dianggap ujian tidak lengkap.
