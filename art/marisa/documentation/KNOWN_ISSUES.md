# 002B · Had yang masih terbuka

| ID | Pemerhatian | Syarat sebelum kunci |
|---|---|---|
| B-I01 | Mata terbuka dan hujung celak agak berat. Dari 37° mata jauh kelihatan lebar. | Pengasas nilai sama ada ekspresi nakal R02 terbaca tanpa kesan terlalu terkejut. Bandingkan kiri, kanan dan depan. |
| B-I02 | Di sisi hidung terdapat kesan bersegi kecil. Bayang melintang halus pada belakang tempurung dan dagu agak bulat. | Periksa tanah liat dan profil penuh. Jika pemurnian diluluskan, semak pengagihan bucu di peralihan sebelum menambah kepadatan. |
| B-I03 | Iris, bulu mata dan tanda pipi ialah lapisan tetap. Telinga dan dua lengkung menggunakan sentuhan disengajakan. | Sahkan kedudukan dan ketebalan dalam pose neutral. Belum ada bukti kelipan atau tanda melekat apabila pipi berubah. |
| B-I04 | Bibir bercantum dan dasar soket ada kipas segi tiga. Mulut terbuka dan gerakan mata belum disokong. | Asingkan batas bibir, rancangkan rongga dan uji aliran selepas ada mandat. Jangan kunci indeks shape key dahulu. |
| B-I05 | Badan warisan masih padat. Jaringan kerja jauh melebihi 40–60 ribu segi tiga bagi LOD0 masa depan. | Tiada keputusan prestasi peranti atau keserasian rig. Pengoptimuman belum diluluskan. |
| B-I06 | Dahi, kedalaman kepala dan panjang leher dianggarkan dari seni yang terlindung sebahagiannya. | Terima atau minta perubahan berdasarkan siluet dan profil. R05 hanya petunjuk mutu. Fail asal rujukan kekal di luar pakej. |
| B-I07 | Laporan SHA dan geometri mengesahkan fail dan pose tertentu sahaja. | Semakan visual pengasas tetap diperlukan. Indikator baki kuota tidak tersedia. Arkib mesin perlu disimpan secara bebas jika mahu mengekalkan ZIP tepat. |

[Ujian topologi dan sentuhan](TOPOLOGY_NOTES.md) · [Rekod masalah calon terdahulu](../review/002B/ITERATIONS.md) · [Sejarah A02](../KNOWN_ISSUES.md)

## 002C · Kedudukan semasa

- **B-I01** Tatapan lebih santai dan sapuan luar lebih ringan. Garis atas masih membentuk bahagian tebal pada pertemuan bulu mata. Sahkan sama ada sifat nakal Marisa cukup jelas walaupun kelopak diturunkan.
- **B-I02** Bayang di atas tengkuk lebih sekata dan satah sisi hidung lebih lembut. Hujung hidung serta bawah dagu masih kelihatan sedikit bersudut dalam profil rapat. Kesan pada pencahayaan lain belum diuji.
- **B-I03 hingga B-I07** Had terdahulu kekal bagi lapisan penanda statik, kelipan, bibir tertutup, deformasi dan prestasi. Topologi asal dipelihara. Penerimaan akhir seni, eksport permainan dan kesesuaian rig belum disahkan. Kuota tidak dipaparkan.
- **Kawalan** Gunakan [pengukuran 002C](../review/002C/comparison.json) dan [pasangan render](../review/002C/MARISA_002C.pdf) sebelum memutuskan sama ada suntingan lain diperlukan. Tiada mandat penghasilan seterusnya.

## 003R · Had semasa

- D04 belum diluluskan. Kulit kelabu, bayang rahang, hujung rambut bersudut dan peralihan petak pada pangkal tanduk perlu disemak dalam pencahayaan seterusnya.
- 20 pasangan sambungan perlu semakan ubah bentuk kelak. Sepuluh daripadanya kelihatan pada garis bahu dalam sekurang-kurangnya satu arah. Lihat [sampel](../review/003R/seams.csv).
- Ketebalan trim menggunakan modifier. Menyahaktifkan Mask atau Solidify mengubah keputusan geometri. Audit semasa tidak meliputi kulit tersembunyi, kelonggaran dinamik atau eksport.
- 172,294 segi tiga selepas modifier melebihi bajet mudah alih. Tiada optimasi akhir dilaksanakan.
- Semakan pertama hash keseluruhan Head pad mengesan penambahan 72 muka. Ujian muka asal lulus selepas pengasingan bahagian penutup. Peringatan cache fon semasa membina helaian semakan tempatan tidak menjejaskan PNG Blender.
