# E05 · Ujian deformasi dan sentuhan lapisan

**Keputusan** — 37 keadaan statik lulus audit permukaan yang dipaparkan. Sepuluh daripadanya turut diuji pada badan penuh di bawah pakaian. Semua ujian menggunakan Blender 4.3.2 dan tiada animasi disimpan.

| Pose | Input terpilih | Pemerhatian |
|---|---|---|
| Neutral | Pose rehat D04 | 236 mesh, 172,294 segi tiga dan 518 pasangan objek seperti D04. Tiada clipping kritikal kelihatan. |
| Shoulders, Reverse | Selangka naik 7°, lengan atas 29°, sebelah lagi selangka turun 4° dan lengan mengimbang 7° | Kedua-dua bahu diuji secara bersilang. Jahitan dan puff berubah sentuhan di bawah hiasan bahu. |
| Elbow | Siku kanan 65°, kiri 38° | Tangan kanan bergerak sehingga 389.40 mm pada ujian kedua-dua siku. Hujung lengan kekal pada pergelangan. |
| Wrist | Kanan −22°, kiri +18° | Anjakan maksimum kawasan tangan 49.75 mm. Jari ikut tapak tangan. |
| Knee, KneeLeft | Paha −23°, lutut 54°, tabard depan −18° | Ujian pada kedua-dua sisi. Bucu sekitar lutut berubah sehingga 178.38 mm. Kaki di bawah seluar juga terbukti bergerak. |
| Ankle | Kaki kiri 14°, jari kaki kiri −10°, kanan −12° | Gerak maksimum kaki dalam ujian tanpa topeng 36.25 mm. Hujung kasut dan loceng mengikuti kaki. |
| Head, Torso | Leher 7° dan kepala 16°. Tulang belakang 5° dan dada 5° diuji berasingan | Tanda pipi serta lapisan mata bergerak mengikut tulang. Kedudukan kaki kekal dalam toleransi semasa putaran torso. |
| JawBone, Jaw_Open, Mouth_Open | Putaran dagu 3° berasingan daripada setiap kunci muka | Penurunan dagu dan perubahan bentuk bukaan boleh dilihat. Bahagian dalam mulut menggunakan permukaan asal. |
| Hair, Tabards | Poni −3°, belakang +3°, sisi ±4°, tanduk ±2°, loceng ±11°. Panel depan −9° dan belakang +8° diuji berasingan | Pusat poni berganjak 1.67 mm dan loceng kanan 13.46 mm. Tiada pasangan baharu antara rambut, kulit, topi atau pakaian. |
| Gaze, GazeReverse, BlinkGaze, BlinkGazeReverse | Mata ±0.4° dengan dan tanpa kelipan penuh | Pusat pupil bergerak kira-kira 0.30 mm. Tiada pasangan baharu antara sisipan mata, pantulan, iris dan kelopak. |
| Ekspresi dan gabungan | Semua 15 bentuk relatif, kelipan separuh dan penuh, SmileJaw, Blend, Combined | Periksa [senarai setiap kawalan](FACIAL_SHAPE_KEYS.md) dan [semua nilai input](../review/E05/poses.json). Bentuk neutral kembali apabila semua pelaras disifarkan. |

## Protokol

1. [verify_E05.py](../tests/verify_E05.py) membuka D04 dan E05. Bandingkan bucu asal, indeks, UV, slot, graf bahan, hierarki, pemberat dan semua pemacu. Selepas modifier, anjakan maksimum neutral dalam ruang dunia ialah 0.000241 mm, di bawah toleransi 0.001 mm. Transformasi apungan bone-parenting boleh membawa perbezaan kecil. Ralat maksimum untuk titik mata dan tanda pipi berbanding transformasi tulang ialah 0.000019 mm.
2. [Audit neutral](../review/E05/geometry.json) menilai normal, topologi, orientasi petak dan hubungan permukaan. Anggaran jarak minimum bucu ke permukaan dalam mm ialah rambut–kulit 1.464, rambut–topi 3.017, rambut–kain 19.927, kain–kulit terdedah 3.424. Ini ukuran neutral sahaja.
3. [poses_E05.py](../tests/poses_E05.py) menggunakan BVH segi tiga dalam ruang dunia selepas modifier, semakan segi tiga luas di bawah 1e−15 dan pasangan segi tiga tanpa bucu sepunya bagi persilangan kendiri. Kesemua 37 keadaan mengekalkan jumlah segi tiga, dengan sifar pasangan objek tambahan, sifar persilangan kendiri yang dikesan dan sifar segi tiga sifar luas.
4. [cage_E05.py](../tests/cage_E05.py) mematikan Mask dalam memori proses berasingan. [Keputusan badan penuh](../review/E05/cage.json) merangkumi 118,430 bucu, 10 pose, anjakan kaki dan lutut serta persilangan kendiri di bawah leher. Angka pergerakan sifar bagi lutut dalam audit permukaan terdedah adalah dijangka kerana Mask D04 menyembunyikan badan di situ. Ujian badan penuh tidak menilai sentuhan kulit terlindung dengan setiap lapisan pakaian.
5. [renders_E05.py](../tests/renders_E05.py) mengesahkan PNG, dimensi, margin pandangan penuh dan perubahan setempat pada kedua-dua mata dan mulut berbanding Neutral. Semakan manual meliputi lekuk siku, garis bahu, pinggul, panel, kaki, kelopak dan tanda pipi.

## Sentuhan yang dikekalkan

Sebanyak 515 pasangan lapisan rambut, topi dan kostum datang daripada 003R/D04. Tiga lagi ialah pertemuan telinga kiri dan kanan dengan kepala serta dua bahagian lengkung ungu. Dalam pose ujian antara 514 hingga 518 pasangan bersentuhan. Semua pasangan, jumlah segi tiga bersilang neutral dan perubahan setiap pose boleh disusun semula daripada [D04](../review/D04/geometry.json) dan medan changed_tri_pair_counts, lost dan new dalam [poses.json](../review/E05/poses.json). Perubahan jumlah segi tiga dalam pasangan sedia ada turut merangkumi sentuhan hampir sesatah yang sensitif kepada pembundaran. Tiada ukuran kedalaman penembusan berterusan.

- Shoulders dan Reverse memisahkan dua jalur puff daripada bodis dan satu jahitan bahu daripada puff.
- Head memisahkan satu kemasan bahu daripada panel dada. Combined turut memisahkan satu jahitan dan satu jalur puff.
- Hair melepaskan dua sentuhan hujung rambut pada lapisan mahkota dan dua pada lapisan bawah. Akar masih terikat. Semak semula jika amplitud ditambah.

## Pembetulan dan batas

Binaan percubaan mengesan persilangan lipatan senyum, garis kelopak, pantulan mata, tepi skirt pinggul dan panel depan. Pembetulan merangkumi medan pergerakan bibir yang sama, pembaikan kedalaman celak, paksi mata lebih medial, pemberat panel pinggul sepadan dan sudut tabard berasingan. Ujian tambahan menemukan 50, 42 dan 20 pasangan segi tiga bersilang di bawah seluar pada dua ujian lutut dan pose gabungan. Peralihan bahagian tengah ke pelvis mengurangkan ketiga-tiganya kepada sifar.

Dalam ujian awal, mengapit lengan 4° ke arah badan tanpa menggerakkan selangka menyebabkan sentuhan lengan dan tangan dengan skirt. Sudut itu di luar set pose lulus. Untuk menurunkan bahu, gunakan selangka dan seimbangkan lengan seperti dalam Shoulders. Pergerakan pantas, putaran ekstrem dan semua gabungan tangan dengan panel belum disahkan. Rujuk [isu yang masih terbuka](KNOWN_ISSUES.md).
