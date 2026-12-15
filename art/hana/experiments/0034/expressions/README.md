# Hana 003.4-F · Had campuran ekspresi

Master mekanik menggunakan objek `Hana • expression contours`. `Basis` ialah keadaan neutral. Varian bertopeng tidak mempunyai kawalan ekspresi ini. Ujian ini tidak mengubah master, membina rig atau merakam animasi.

## Cara menggunakan kawalan

1. Tetapkan setiap pemberat dalam julat 0 hingga 1 termasuk kedua-dua hujung.
2. Pastikan `Focused + Determined + Calm + Blink ≤ 1`. Baki ialah sumbangan neutral. Contohnya, apabila `Blink = 0.75`, jumlah tiga kawalan lain boleh mencapai 0.25. `Calm` sudah merapatkan mata.
3. `Mouth` bebas dalam julat 0 hingga 1. Perubahan bibir oleh `Calm` dan `Determined` tetap diambil kira pada setiap campuran yang melibatkannya.

Had ini meneruskan syarat audit D dalam [validate.py](../src/validate.py). Blender tidak menguatkuasakan jumlah secara automatik. Jangan anggap tujuh campuran berlebihan yang kebetulan lulus sebagai sokongan untuk pemberat tersebut.

## Sebab 11 ujian gagal

Dalam [features.py](../src/features.py), `Calm` dan `Blink` masing-masing menggerakkan titik mata 98.5% ke arah garis tertutup. Gerakan bulu mata dan lipatan kelopak turut dikira dari Basis. `Focused` dan `Determined` menyempitkan mata dengan faktor 0.20 dan 0.39 yang berubah mengikut kedudukan melintang. Blender menambah anjakan relatif terhadap Basis. Mencampurkan penutupan penuh dengan penyempitan tambahan boleh menolak kontur melepasi kedudukan tertutup. Menggabungkan kedua-dua penutupan penuh menggandakan anjakan titik mata kepada 197%.

| Campuran | Pasangan segi tiga bertindih dalam objek, mengikut turutan |
|---|---|
| Focused 0.5 + Calm 1 atau Blink 1 | 15, 15 |
| Focused 1 + Calm 1 atau Blink 1 | 205, 205 |
| Determined 0.5 + Calm 1 atau Blink 1 | 152, 152 |
| Determined 1 + Calm 1 atau Blink 1 | 470, 470 |
| Calm 0.5 + Blink 1 atau Calm 1 + Blink 0.5 | 384, 384 |
| Calm 1 + Blink 1 | 479 dan 198 pasangan tambahan dengan permukaan muka |

Sebagai contoh, pada Focused 0.5 dan Blink 1, sebelas pasangan muncul antara garis mata dan titik pantulan langit serta empat lagi pada pangkal bulu mata. Pada Determined 1 dan Blink 1, garis mata turut bertembung dengan iris dan pupil.

Keputusan bagi kesemua 80 ujian asal direkodkan semula dalam [results.json](results.json), termasuk pasangan bahan pada titik persilangan. Semua 62 campuran dalam had lulus. Daripada 18 campuran di luar had, 11 gagal dan tujuh lulus. Tiada segi tiga di bawah ambang luas dalam kes gagal tersebut.

## Liputan dan batasan

**Kedua-dua grid lulus tanpa kegagalan dalam had.** Selepas membuang pertindihan sampel antara grid dan ujian asal D, skrip menilai 2,006 keadaan Blender unik, termasuk kes di luar had.

- Grid langkah 0.25 menguji terus kesemua 350 kombinasi sah dalam Blender. Ia termasuk kelima-lima kawalan aktif serentak.
- Grid langkah 0.1 meliputi 11,011 kombinasi sah. Kaedah pemisahan di bawah menguji setiap bentuk geometri unik bagi dua bahagian muka. Daripada 11,011 keadaan itu, 1,683 dinilai terus dan selebihnya diliputi melalui pemisahan geometri. Kedua-dua grid berkongsi beberapa keadaan.
- Setiap ujian langsung menilai geometri daripada Blender, memeriksa koordinat terhingga, luas segi tiga di bawah 10⁻⁸ cm² dan persilangan BVH. Ujian dalaman mengecualikan pasangan berkongsi bucu. Ujian luaran membandingkan kontur dengan mesh dan lengkung lain pada pose rehat kecuali selubung garisan khas render.
- Ini ujian geometri pada grid diskret. Ia tidak menjamin setiap nilai perpuluhan di antara sampel, estetika ekspresi, atau bentuk selepas rigging.

### Mengapa grid kedua boleh dipecah

Skrip memeriksa kawalan relatif, susunan Basis, ketiadaan pengubah bentuk dan pemisahan segi tiga pada satah z = 152 cm dalam ruang objek. Had z dikira daripada minimum dan maksimum Basis serta empat bentuk pertama, ditambah julat anjakan Mouth. Had itu terpakai kerana jumlah empat pemberat pertama tidak melebihi 1. Had tertinggi 869 bucu bawah ialah 150.822 cm. Had terendah 3,526 bucu atas ialah 152.043 cm. Tiada segi tiga boleh merentasi satah ini dalam julat tersebut.

Skrip menyemak setiap bucu untuk memastikan Mouth tidak menggerakkan bahagian atas dan Focused serta Blink tidak menggerakkan bahagian bawah. Oleh itu bentuk atas diuji bagi semua 1,001 gabungan empat kawalan dengan Mouth sifar. Bahagian bawah diuji bagi semua 726 gabungan Determined, Calm dan Mouth dengan Focused serta Blink sifar. Dua set berkongsi 66 keadaan. Jika wakil gagal, skrip memeriksa terus setiap gabungan yang terlibat. Laporan membezakan keadaan Blender yang dinilai secara langsung daripada jumlah liputan grid.

## Ulang audit

Jalankan dari direktori `0034` dengan Blender 4.3.2. Skrip menulis `expressions/results.json` dan mengesahkan SHA-256 master terhadap audit D.

```sh
blender -b -t 1 --factory-startup --disable-autoexec mechanic_0034.blend --python-exit-code 1 --python expressions/grid.py
```
