# E08 · Had ujian

[Baca isu E08](documentation/KNOWN_ISSUES_E08.md). Nilai imbangan sementara, animasi digunakan semula, kesan terunjur serta batas peranti dan audio dinyatakan untuk semakan.

---

# E07 · Had prototaip

[Senarai lengkap](documentation/KNOWN_ISSUES_E07.md). Pencahayaan prosedur Godot menghampiri Blender. Kaki boleh menggelincir secara mendatar dan butiran wajah memerlukan kamera dekat. Prestasi peranti mudah alih belum diukur.

---

# E06 · Had ujian
Lihat [catatan E06](documentation/KNOWN_ISSUES_E06.md). Lipatan petak pada lutut ekstrem, genggaman penuh, pertukaran FK dan IK serta sentuhan tapak memerlukan semakan artistik. Tiada clipping kritikal yang dikenal pasti dalam set ujian.

---

# E05 · Had semasa

Lihat [daftar isu](documentation/KNOWN_ISSUES.md). Julat mata terhad, bentuk mulut tertutup secara topologi, gerakan tabard manual, batas bahu ketika lengan rapat dan penilaian 37 keadaan statik. Pergerakan berterusan dan enjin belum diuji.

---

# D04 · Had semasa

Rujuk [daftar isu D04](documentation/KNOWN_ISSUES.md). Sorotan rambut dan emas menunggu penilaian artistik. Topeng koordinat rehat, kestabilan semasa gerakan dan pemindahan shader ke Godot belum diuji. Baki kuota tidak tersedia.

---

# Isu terbuka

- I00 · Tiada bacaan baki kuota. Gunakan checkpoint kecil yang telah dipulihkan. Muat turun arkib untuk simpanan bebas daripada mesin awan.
- I01 · Lima paparan terbenam dalam mesej boleh dibaca, fail binari PNG asal tidak tersedia dalam workspace. Tiada pengesahan profil warna, resolusi asli, hak agihan, metadata atau SHA asal. Label kecil ialah transkripsi awal.
- I02 · CPU Cycles diuji. Tiada pengukuran GPU telefon, rig, eksport watak, render Marisa atau prestasi permainan Marisa. Ujian Fasa 000 pada kubus tidak mengesahkan eksport watak.
- I03 · Fail laporan terdahulu di luar repo. Cubaan awal membaca status Git di /workspace menemui direktori bukan repo. Semakan dibuat semula di /workspace/nexus-saga. Tiada fail aset terjejas.
- I04 · Sisi tanda dan lobus bercanggah dengan label pecahan. Palet kain serta label nisbah memerlukan semakan silang. Titik pipi, topi, bahagian sisi tabard dan emosi tidak seragam.
- I05 · U01–U10 pada spesifikasi induk terbuka. Bentuk pengikat pinggang belum pasti. R01 tidak menjelaskan laluan jahitan pinggul di bawah lidah depan. R02 dan R05 mengenyit pada sisi bertentangan.
- I06 · Bajet peranti, ketinggian dalam meter, bentuk sambungan dalaman dan perincian pemetaan perisian perlu bukti kemudian. Belum ada ukuran atas aset sebenar.
- I07 · Pemeriksaan fon pilihan Lato menemui direktori yang tiada. Tiada pemasangan dibuat. Panduan PDF menggunakan fon DejaVu yang sudah tersedia. Tiada data seni terjejas.

## Fasa 002

Keputusan baharu menggantikan I04–I05 seperti mandat pengasas. U08 ditafsir berasaskan R04 dan belum dikunci dalam model. Imej asal kekal peribadi. Ujian verify_phase001.py hanya untuk ekstraksi arkib C03. Ia sengaja menolak binari baharu. Gunakan pemeriksaan Fasa 002 untuk pakej baharu.

## Iterasi ujian A01

- p1 didapati berlubang pada leher. Dalam medan tersirat, jarak dalaman terpotong hampir sifar. Gunakan jarak bertanda sebenar ke penutup keratan. Ujian pembetulan awal berhenti kerana pencarian teks tidak sepadan, lalu perubahan skrip binaan dibuat semula secara khusus. Tiada induk ditimpa.
- Cache sambungan Blender pada direktori rumah tidak boleh ditulis. XDG_CONFIG_HOME setempat mengelakkan amaran pada proses selepas itu. p2 tidak boleh merender dengan OpenImageDenoise dalam binaan ini. Guna Cycles CPU tanpa denoise dan lebih sampel.
- p3 mempunyai 20 tepi bukan manifold di sekitar jari dan lengan. Pisahkan digit dan selesaikan kes sambungan samar semasa pensampelan. p4 lulus bentuk badan tetapi audit mengesan orientasi telinga terbalik dan segi tiga luas sifar pada kilau kecil. Balik arah muka telinga dan hadkan pensampelan elips. Fail ujian dalam experiments/002/work kekal berasingan. p5 ialah calon yang lulus dan disalin tepat sebagai v001.
- Had blok. Tubuh peragawati legap, tangan dan tapak kaki dipermudah. Kepala, leher dan telinga bertemu sebagai bahagian berasingan. 34 permukaan penanda muka terbuka, bertindih secara sengaja pada jarak kecil untuk menunjuk penempatan. Mata belum mempunyai soket untuk gerakan dan bibir tiada rongga. Pemeriksaan kendiri kulit tertutup tidak menjamin tiada semua sentuhan antara objek. Tiada topologi deformasi, UV akhir atau bajet runtime diuji.

## Pemeriksaan silang A01F

Enam pasangan objek bertemu pada pose neutral. Tiga sambungan isipadu ialah kepala dengan badan dan dengan setiap telinga. Dua pertemuan pada sayap garis mata dengan bulu mata luar, satu lagi pada simpang dua lobus lengkung kanan. Semua disengajakan untuk blok ini. Sentuhan pada tepi ungu dan bayang halus di bawah tanda boleh terbaca pada sudut serong. Garisan muka ialah proksi permukaan, bukan butiran kulit siap. Tiada gerakan diuji.

## 002B

Sila guna [senarai semasa](documentation/KNOWN_ISSUES.md). Pertindihan kepala dan leher A02 telah diselesaikan pada v002B. Telinga dan sambungan lengkung masih disentuhkan dengan sengaja.

## 002C

Baca [had terkini](documentation/KNOWN_ISSUES.md) dan [log calon](review/002C/ITERATIONS.md). Semakan seni pengasas masih diperlukan.

## 003R

Lihat [had semasa](documentation/KNOWN_ISSUES.md) untuk risiko garis bahu, petak pada permukaan melengkung, batas Mask dan kiraan segi tiga model boleh sunting.
