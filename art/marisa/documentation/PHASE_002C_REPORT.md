# NEOFRAME STUDIO · MARISA_001 · Fasa 002C

**Lulus teknikal bagi pose neutral. Penerimaan seni menunggu pengasas.** Pemurnian kecil dibuat terus pada salinan 002B. Model boleh disunting. Henti pada 002C.

[Perbandingan 002B dengan 002C](../review/002C/MARISA_002C.pdf) · [Blender v002C](../models/MARISA_001_blockout_v002C.blend) · [Kaedah dan ukuran](FACIAL_ARTISTIC_REFINEMENT_NOTES.md) · [Had](KNOWN_ISSUES.md)

## Hasil

Tatapan lebih santai dengan kelopak atas lebih rendah, garis luar lebih tirus dan mata jauh kurang lebar pada sudut tiga suku. Tinggi bukaan turun 11.5% dan lebar unjuran mata jauh turun 8.0% pada 37° berbanding 002B. Nisbah pupil kekal 1.70. Peralihan hidung dan bayang belakang kepala lebih lembut. Sisi dagu sedikit lebih runcing. Senyuman kecil, lengkung ungu kanan dan wajik magenta kiri dikekalkan tanpa titik lain. Pengasas perlu menilai sama ada sifat nakal Marisa kekal jelas pada ketiga-tiga paparan utama. Hujung celak, hidung dan bawah dagu masih agak bersudut dari dekat.

| Pemeriksaan | Dapatan |
|---|---|
| Blender 4.3.2, proses bersih | Dibuka semula tanpa laluan luaran, pustaka berpaut, rig, animasi atau shape key. |
| Ukuran selepas pengubah | 34 mesh, 128,107 bucu, 254,104 segi tiga. Sebelum pengubah 250,496 segi tiga. Nisbah tubuh 6.50005H. |
| Struktur | Sifar pembetulan mesh, segi tiga berkeluasan sifar, bucu terasing, normal bercanggah atau tepi dalaman tidak manifold. Topologi 34 mesh sepadan dengan 002B. |
| Sambungan | Kepala hingga kaki satu komponen tertutup, Euler 2. Dua telinga dan dua sisipan mata juga tertutup. Baki 29 permukaan grafik mempunyai 2,032 tepi terbuka disengajakan. |
| Ujian BVH | Sifar persilangan kendiri bagi segi tiga tanpa bucu sepunya. Tiga pasangan bersentuhan seperti 002B, iaitu dua telinga pada kepala dan sambungan dua lengkung ungu. Tiada silangan kulit dengan mata. |
| Jarak kelopak | Minimum sampel bucu Return 0.702 mm, Margin 0.893 mm dan Aperture 1.607 mm. Ambang kajian 0.5 mm. Sampel tidak menjamin jarak bagi setiap titik atau pose. |
| Bukti visual | Lapan PNG unik, satu siluet bersambung dan warna pipi pada sisi yang betul di kedua-dua profil. Lima halaman PDF diperiksa. Tiada penilaian automatik keserupaan seni. |

## Paparan Blender

[Depan](../review/002C/face_front.png) · [¾ kanan](../review/002C/face_three_quarter_right.png) · [¾ kiri](../review/002C/face_three_quarter_left.png) · [Profil kiri](../review/002C/face_profile.png) · [Profil kanan](../review/002C/face_profile_right.png) · [Tanah liat](../review/002C/clay.png) · [Siluet](../review/002C/silhouette.png) · [Jaringan](../review/002C/wireframe.png)

Sisi mengikut pemakai. Cycles CPU empat bebenang. Kamera ortografik wajah 0.34 m, 1120 × 1120, maksimum 96 sampel dan jaringan 24. Siluet depan 1.805 m, 864 × 1512, 12 sampel. Lapisan tepi jaringan dan bahan diagnostik hanya dalam proses render. Tiada imej rujukan diterbitkan.

## Bukti dan pemulihan

[Geometri](../review/002C/geometry.json) · [Perbandingan indeks](../review/002C/comparison.json) · [Ujian render](../review/002C/render_checks.txt) · [Percubaan](../review/002C/ITERATIONS.md) · [Saiz dan SHA-256](../review/002C/files.tsv) · [Pemulihan](../RECOVERY_INSTRUCTIONS.md)

Cabang phase-004-marisa, asas abfedd298b8147c418e751c6575d39b7c094179c. A02 dan 002B kekal pada laluan asal. Binari baharu 4,400,878 bait. Tiada perubahan permainan, Hana atau persekitaran. Tiada ujian Godot atau prestasi mudah alih dalam skop wajah ini. Kos tambahan RM0. Tiada Fasa 003.
