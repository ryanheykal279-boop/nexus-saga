# NEOFRAME STUDIO · Nexus Saga · Marisa v001

**Fasa 002 · Blok awal untuk semakan pengasas**  
Rujukan bentuk R04, hubungan siluet R01 dan identiti wajah R02. Perkara yang terhalang aksesori dalam rujukan memerlukan tafsiran. Bentuk kepala yang terdedah sepenuhnya dan permukaan tubuh neutral ialah keputusan blok ini. Tiada lukisan rujukan dijadikan tekstur.

[Buka Blender](../../models/002/MARISA_001_blockout_v001.blend) · [Helaian semakan](MARISA_002_v001.pdf) · [Mandat dan U08](MANDAT.md) · [Kiraan](geometry.json) · [Keratan dan sentuhan](sections.json)

## Cara menilai

Gunakan kamera Front untuk skala. Right menunjukkan kanan pemakai, Left menunjukkan kiri. ThreeQuarter menunjukkan kanan pada 38° dan Face34 pada 37°. Semua kamera ortografik. Kumpulan 01 badan, 02 kepala dan telinga, 03 mata kanan atau kiri, 04 penanda muka dan 05 kamera serta lampu. Matikan 03 dan 04 untuk melihat permukaan asas. Kepala dan telinga menggunakan pengubah Subdivision Surface satu tahap yang boleh dimatikan. Badan ialah satu mesh kuad dengan ketumpatan lebih tinggi di tangan, untuk penyuntingan arca. Simpan apa-apa perubahan ke versi baharu hanya selepas arahan pengasas.

| Soalan untuk semakan | Bukti |
|---|---|
| Adakah bahu, pinggang, panjang kaki dan saiz kepala seimbang tanpa topi? | [Depan](renders/Front.png), [tiga suku](renders/ThreeQuarter.png), [belakang](renders/Back.png) |
| Adakah kepala duduk dengan baik pada leher apabila dilihat dari kedua-dua belah? | [Kanan](renders/Right.png), [kiri](renders/Left.png), [profil dekat](renders/Profile.png) |
| Adakah bukaan mata, kening, senyum dan dua tanda memberi identiti yang dikehendaki? | [Muka depan](renders/Face.png) dan [tiga suku](renders/Face34.png) |
| Adakah bentuk masih meyakinkan tanpa garisan? | [Tanah liat](renders/Clay.png), [siluet](renders/Silhouette.png), [rangka segi tiga](renders/Wire.png) |

## Ukuran model sebenar

1H kerja = 0.25 m. Model dinilai pada 1.6250001 m dengan tinggi kepala 0.2499933 m, iaitu 6.50017H. Nilai ini ialah skala kerja dan tidak menetapkan tinggi rasmi watak. Ralat pembundaran kecil timbul selepas permukaan dilicinkan. Keratan berikut diukur melalui segi tiga dinilai pada aras Z dari lantai, dalam unit H kerja. Lebar bahu termasuk deltoid. Pinggang dan pinggul mengecualikan lengan. Lutut dan buku lali merangkumi kedua-dua kaki serta ruang antaranya.

| Keratan | Z / H | Lebar / H |
|---|---:|---:|
| Kepala tanpa telinga | 6.035 | 0.79714 |
| Leher | 5.43 | 0.35470 |
| Bahu | 5.08 | 1.57502 |
| Pinggang | 4.18 | 0.81553 |
| Pinggul | 3.42 | 1.24679 |
| Lutut | 1.75 | 0.95478 |
| Buku lali | 0.42 | 0.84970 |

## Bacaan teknikal

| Geometri | Segi tiga dinilai |
|---|---:|
| Isipadu tubuh | 227532 |
| Kepala | 92640 |
| Dua telinga | 4896 |
| Penanda wajah | 13616 |
| **Jumlah selepas pengubah** | **338684** |

Kiraan asas setara segi tiga ialah 265476. Selepas pengubah terdapat 170739 bucu pada 38 objek mesh. Tiada luas sifar, indeks bahan rosak, bucu terasing, tepi dalaman tidak konsisten atau tepi dikongsi lebih dua muka dikesan. Empat isipadu tertutup mempunyai isipadu bertanda positif, Euler 2 dan sifar pasangan segi tiga bersilang tanpa bucu bersama di dalam setiap objek. 2710 tepi sempadan ialah tepi 34 kepingan penanda terbuka. Ujian BVH mengecualikan pasangan dalam objek yang berkongsi bucu. Ia bukan jaminan bebas semua sentuhan atau deformasi.

Sambungan kepala–badan dan kedua-dua telinga bertindih di dalam bentuk. Hujung bulu mata dan penanda lengkung menggunakan cantuman visual. Rujuk KNOWN_ISSUES.md untuk semua enam pasangan. Peralihan normal dan bayang pada tempat bertemu boleh dilihat pada profil. Tiada pautan luar, fail imej, rig, aksi atau pemalam produksi diperlukan untuk membuka model. Ketumpatan ini tidak sesuai dijadikan LOD secara langsung. Tiada LOD dibina.

## Penilaian seni sementara

- Puncak tengkorak, tulang pipi dan dagu dibaca sebagai satu bentuk bulat yang mengecil. Tanpa poni, dahi kelihatan lebih besar berbanding potret R02. Semak dahulu jarak mata ke dagu serta lengkung rahang sebelum mempertimbang perubahan saiz kepala.
- Lengkung ungu kanan dan wajik kiri kekal terpisah daripada kelopak bawah dalam neutral. Kelopak atas, kilau, lengkung pipi dan garis senyum ialah penanda berketebalan visual sahaja. Dalam profil, iris menjadi sempit dan garis luar kelopak boleh kelihatan terangkat. Ini belum membuktikan pergerakan mata, penutupan kelopak atau bentuk ekspresi.
- Bahu dan tangan sengaja sedikit berjauhan dari sisi badan untuk menunjukkan ruang lengan. Hujung jari dan kaki masih bentuk ringkas. Pose simetri untuk pemeriksaan anatomi. Asimetri utama pada wajah ialah tanda pipi, kening dan sudut senyum.
- Hanya tubuh dan wajah dikaji. Penilaian keseluruhan rupa berkostum, rambut, topi, shader dan permainan ditangguhkan.

Sumber imej ialah render terus daripada fail v001 melalui Blender 4.3.2 Cycles CPU. Tiada retouch, kad atau rim magenta. Pencahayaan studio neutral dan warna penanda adalah alat semakan. Model belum menerima kelulusan seni.
