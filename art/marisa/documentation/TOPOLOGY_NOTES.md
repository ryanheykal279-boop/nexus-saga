# 002B · Topologi wajah dan leher

Buka model di Blender 4.3.2. Pilih **Marisa • continuous anatomy** dalam koleksi 01, masuk Edit Mode dan gunakan kumpulan bucu untuk memeriksa gelung. Matikan koleksi 03 dan 04 bagi melihat permukaan sebenar. Kumpulan bucu hanya menyimpan pilihan, tanpa tulang, pemberat rig atau shape key.

## Daripada A02 ke permukaan bersambung

1. Ambil semula muka empat sisi badan A02 di bawah potongan 5.39H. Sempadan mempunyai 94 bucu. Susun mengikut sudut, bulatkan dan sambung ke gelang leher 96 bucu. Dua segi tiga mengimbangi beza bilangan. Sebelas gelang mengawal kerongkong, garis bawah rahang dan tengkuk. Tinggikan gelang secara beransur-ansur ke belakang telinga supaya kepala tidak duduk seperti sfera di atas tiub.
2. Bina 49 aras sebelum puncak. Interpolasi keratan rentas tempurung dan pelipis. Tambah bentuk setempat pada batang dan hujung hidung, tulang pipi serta kening. Peralihan bahagian luar dilicinkan enam pusingan setempat tanpa menambah subdivisi. Laras semula titik bawah dagu untuk mengekalkan ukuran 6.5H. Lihat ujian calon dalam [ITERATIONS](../review/002B/ITERATIONS.md).
3. Tinggalkan tiga bukaan dalam carta muka. Jambatan tiga gelang mengalihkan aliran grid kepada orbit setiap mata dan mulut. Tiada tampalan kepala yang memotong leher. Telinga asal masih berasingan.
4. Setiap sisi Eye.L dan Eye.R mempunyai 58 bucu setiap gelang. Dari luar ke dalam, urutannya Socket, Fold, Ridge, Aperture, Margin, Return, Fornix, Rim, Back, Floor dan Core. Penutupan di belakang menggunakan kipas segi tiga. Dua sisipan putih tertutup mengikut lengkung kelopak, dengan lapisan iris dan pupil berasingan. Ini kajian tatapan pegun. Sisipan tidak berputar seperti bola mata sfera.
5. Mouth.Orbit, Roll, Vermilion, Line dan Seal masing-masing 40 bucu. Lekuk senyuman terbina pada permukaan, dengan slot bahan kedua pada celah tertutup. Dua segi tiga pada sudut dan baris empat sisi menutupnya. Untuk bentuk mulut terbuka kelak, perlukan pemisahan gelung bibir dan rongga dalaman sebelum mengunci indeks bucu.
6. Anatomi utama mengandungi 118,320 muka empat sisi dan 216 segi tiga. Pecahan segi tiga ialah 96 di ubun, 116 di dasar soket, dua di leher dan dua pada penutupan bibir. Tumpuan tepi tinggi di pusat kipas perlu dijauhkan daripada kawasan regangan. Tubuh asas masih padat. Elakkan menjadikan jaringan ini kontrak indeks animasi.

## Bukti pemeriksaan neutral

| Ukuran | Dapatan |
|---|---|
| Anatomi utama | 118,430 bucu, 236,856 segi tiga setara. Satu komponen melalui carian kejiranan dari satu bucu, Euler 2, isipadu bertanda positif dan sifar tepi terbuka. |
| Telinga dan sisipan mata | Empat objek tertutup tambahan. Euler 2 dan isipadu positif setiap satu. |
| Butiran grafik | 29 permukaan terbuka disengajakan, 2,032 tepi sempadan. Meliputi iris, pantulan, pupil, garis kelopak, bulu mata, kening dan tanda. Jangan menutupnya secara pukal. |
| Semakan Blender | Sifar pembetulan mesh pada salinan dinilai, bahan tidak sah, bucu terasing, segi tiga berkeluasan ≤ 1e−15 m², tepi dalaman tidak manifold dan lilitan bercanggah. Semua normal segi tiga penanda menghadap ke arah −Y. |
| Jarak ke sisipan | Minimum sampel bucu Aperture kiri/kanan 1.630/1.630 mm, Margin 0.905/0.906 mm, Return 0.703/0.703 mm. Ambang ujian setempat 0.5 mm pada skala kerja sahaja. |
| Persilangan | BVH semua pasangan objek serta pasangan segi tiga kendiri tanpa bucu dikongsi. Sifar pasangan kendiri sedemikian. Tiga pasangan objek dikecualikan seperti di bawah. |

Telinga kiri dan kanan tertanam pada sisi kepala (266 dan 268 pasangan segi tiga). Dua lengkung tanda kanan bertemu di pinggang simbol (19 pasangan). Ketiga-tiganya disengajakan. Pantau sambungan tanda jika pipi terangkat. Tiada silang antara mata dan kulit atau antara penanda dan kulit dalam ujian ini.

Had kaedah penting. Jarak ialah bucu ke permukaan terdekat, bukan had bawah menyeluruh bagi semua titik. BVH tidak membuktikan ketiadaan permukaan sepusat yang tertanam sepenuhnya, pertindihan sesatah atau masalah antara muka bersebelahan. Ujian neutral belum merangkumi kelipan, perubahan pandangan, putaran leher atau senyuman besar. Sebelum sebarang kerja rig diluluskan, semak aliran pepenjuru dari penjuru bibir, pemampatan bawah mata, kipas dalaman serta lekatan tanda. Jangan tambah rig dalam 002B.

[Bacaan geometri](../review/002B/geometry.json) · [Keratan dan titik kawalan](../review/002B/sections.json) · [Pemeriksa](../tests/inspect_002B.py)
