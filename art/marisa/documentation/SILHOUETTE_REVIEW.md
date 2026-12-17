# 003R · Semakan siluet

Kamera ortografik seluruh badan menggunakan skala 1.96 m dan pusat Z 0.866 m. Sudut kanan dan kiri mengikut sisi anatomi watak. Render Cycles CPU menggunakan maksimum 64 sampel, 12 untuk siluet dan wireframe. Semua fail dibuka semula sebagai PNG. [Saiz dan SHA-256](../review/003R/renders.json).

| Pandangan | Pemerhatian |
|---|---|
| [Hadapan](../review/003R/front.png) | Loceng berada di luar rambut. Jalur dahi, kolar, tali pinggang dan dua hujung kasut terbaca berasingan. |
| [Tiga suku kanan](../review/003R/three_quarter_right.png) | Tanduk polos dan lengkung ungu jelas. Tabard berada di luar panel pinggul. |
| [Tiga suku kiri](../review/003R/three_quarter_left.png) | Wajik dan tanduk berkotak terbaca. Petak dimampatkan pada lengkung tanduk. |
| [Profil kanan](../review/003R/side_right.png) | Loceng bertindih secara visual dengan rambut. Tepi seluar, buku lali dan hujung kasut mempunyai kontur berlainan. |
| [Profil kiri](../review/003R/side_left.png) | Hujung helaian tengkuk masih tajam. Tangan menutup sebahagian panel dari sudut ini. |
| [Belakang](../review/003R/back.png) | Rambut bertingkat, garis tengah belakang bersambung ke hiasan. Tabard belakang berasingan. |
| [Wajah, rambut dan topi](../review/003R/face_hair_hat.png) | Sempadan gelap di pelipis berkurang. Bayang di bawah pinggir topi dan sisi rahang masih kelihatan. Tiada perubahan mata atau senyuman. |
| [Kostum](../review/003R/costume_detail.png) | Kilatan gading di bawah kolar dan di pinggang tidak lagi kelihatan dalam pandangan depan. |
| [Clay](../review/003R/clay.png) | Menilai isi padu tanpa grafik mata atau pipi. Grafik hanya disembunyikan sewaktu render diagnostik. |
| [Siluet](../review/003R/silhouette.png) | Bentuk tanduk dan loceng, manset dan kasut melengkung dapat dikenal pasti tanpa warna. |
| [Wireframe](../review/003R/wireframe.png) | Garisan triangulasi selepas modifier, termasuk kepadatan tinggi di wajah. |

## Kriteria teknikal

Enam unjuran topeng hitam 864 × 1,440 menggunakan geometri dinilai yang sama tanpa pengaruh bahan. Ambang piksel merah di bawah 128 dan sambungan lapan jiran. Syarat semakan ini ialah model tidak terpotong dan tiada komponen terasing melebihi 16 piksel selain komponen utama. Semua arah lulus, margin minimum 69 piksel. Ruang negatif tertutup paling besar pada tiga suku berada di antara kaki dan di antara lengan dengan badan. Tompok yang dibaca berasingan berhampiran tangan dalam warna belakang tidak terasing dalam topeng hitam. Lihat [ukuran topeng](../review/003R/masks.json).

Ujian ini menilai bingkai dan kesinambungan visual. Siluet artistik, rupa rambut di bawah cahaya permainan dan keterbacaan di telefon masih memerlukan semakan pengasas. Tiada ujian animasi atau LOD.
