# E05 · Ekspresi Marisa

Pilih objek armature **MARISA_001 • E05**. Dalam **Object Properties → Custom Properties**, laras setiap nilai antara 0 dan 1. Tetapkan semua kepada 0 untuk Neutral. Gunakan kamera Face dan F12 untuk menilai bahan. Autoexec boleh kekal dimatikan. Untuk mengubah bentuk asal secara manual, gunakan versi kerja baharu dan periksa Shape Keys pada objek **Marisa • continuous anatomy**. Nilai pada mesh dikawal oleh pemacu daripada armature.

![16 keadaan wajah daripada render Blender](../review/E05/expression_sheet.png)

## Bilangan sebenar

Terdapat 16 bentuk utama pada mesh anatomi, iaitu Neutral sebagai asas dan 15 kunci relatif. Dua objek kening serta 12 jalur mata mempunyai bentuk sokongan sepadan. Jumlah merentasi 15 mesh ialah 86 blok, termasuk 15 asas Neutral dan 71 blok yang dipacu. Pengguna hanya mengendalikan 15 pelaras. Semua pemacu memakai ungkapan ringkas Blender tanpa akses skrip luaran. Tiada Action, bingkai utama atau animasi penuh disimpan.

| Bentuk | Gerakan yang perlu diperhatikan |
|---|---|
| Neutral | Senyuman kecil tidak simetri D04 dan kedua-dua mata terbuka |
| Smile | Lebar dan sudut senyuman meningkat, kening terangkat sedikit |
| Laugh | Senyuman terbuka dengan kedua-dua mata tertutup dalam lengkungan gembira |
| Surprised | Mulut lebih sempit dan terbuka, kening terangkat |
| Curious | Sudut mulut serta kening kiri dan kanan tidak sekata |
| Thinking | Bibir dirapatkan dan satu kening dinaikkan |
| Wink_L, Wink_R | Mata pada sisi Marisa ditutup, senyuman turut berubah |
| Determined | Hujung dalam kening menurun dan senyuman diratakan |
| Annoyed | Kening bersudut dan bukaan pendek dengan kedua-dua sudut menurun |
| Sad | Hujung luar kening serta sudut mulut jatuh |
| Blink_L, Blink_R | Tutup kelopak pada satu sisi tanpa mengubah senyuman |
| Jaw_Open | Bukaan lebar dengan penurunan dagu melalui bentuk muka |
| Mouth_Open | Bukaan mulut lebih kecil dengan dagu hampir neutral |
| Mouth_Frown | Kedua-dua sudut mulut menurun |

## Pembinaan

Gelung bibir D04 daripada Transition hingga Seal digerakkan dengan satu medan mengikut kedudukan X sebenar. Ini mengekalkan ketebalan tepi bibir apabila sisi senyuman naik. Bukaan ialah bentuk bergaya dengan warna bahagian dalam yang diwarisi. Tiada rongga mulut baharu, gigi atau lidah. Tulang Jaw ialah kawalan dagu tambahan. Ia diuji secara berasingan pada 3°. Untuk bukaan biasa gunakan Jaw_Open dahulu.

Gelung Socket, Fold, Ridge, Aperture, Margin dan Return bergerak mengikut lengkung penutup mata. Fornix kekal untuk mengekalkan ruang di sekitar sisipan mata. Garis celak, lipatan dan bulu mata bergerak bersama. Jalur celak menyembunyikan ruang kecil pada garis pertemuan kelopak tanpa memaksa dua permukaan menembusi satu sama lain. Mata menggunakan sisipan melengkung cetek. Putaran mendatar setiap tulang Eye dihadkan kepada ±0.4° dan kedua-dua paksi lain dikunci. Pupil, iris dan pantulan bergerak sebagai satu unit bersama sisipan. Tanda pipi dikekalkan tegar pada Head.

## Gabungan yang diuji

- Smile 1.00 + Jaw_Open 0.65.
- Smile 0.70 + Jaw_Open 0.55 + Blink_R 1.00.
- Wink_L 0.85 + Smile 0.15 bersama pose badan gabungan.
- Kedua-dua mata pada 0.50, kemudian 1.00 dan juga kelipan penuh pada kedua-dua had pandangan.

Sepuluh ekspresi utama berkongsi jumlah maksimum 1. Kelipan menolak sumbangan Laugh dan wink pada sisi sama. Tiga pelaras mulut berkongsi jumlah maksimum 1 dan berkurang ketika Laugh atau Surprised aktif. Semua gabungan rawak tidak diuji. Hadkan semakan kepada pose yang direkodkan sebelum meluaskan julat.

[Fail ujian dengan anjakan setiap bentuk](../review/E05/verify.json) · [Kod bentuk dan pemacu](../src/E05/face.py)
