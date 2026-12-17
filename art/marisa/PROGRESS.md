# E08 · Kemahiran Marisa

Pasif, Q, E, Shift dan R dalam arena latihan terasing. 40 kes peraturan, 120 kes integrasi, 15 SFX, 11 slot suara kosong dan 17 imej. [Laporan](documentation/PHASE_E08_REPORT.md) · [Bukti pemulihan](recovery/E08_RESTORE.md).

---

# E07 · GLB dan arena latihan

236 mesh, 53 tulang, 28 bahan, 119 sasaran bentuk. 183 sampel animasi disemak terhadap GLB. Ujian lapan arah dan lintasan lambang lulus. [Bukti](review/E07/godot_validation.json) · [Pemulihan](recovery/E07_RESTORE.md).

---

# E06 · Pemurnian rig
35 tulang asal dikekalkan. Empat rantai IK, empat pole dan sepuluh tulang jari ditambah. 40 ujian statik, 183 sampel animasi dan 23 PNG lulus. Lihat [laporan](documentation/PHASE_E06_REPORT.md).

---

# E05 · Rig dan ekspresi Marisa

Asas D04 di GitHub 3017ca1de132b3f3a9c4e67c9de902ccebc380e4 disahkan. 35 tulang, 16 bentuk utama, 15 imej. Semakan pemberat, kelopak, pangkal paha serta 37 pose dan 10 semakan badan tanpa topeng selesai. Lihat [peringkat pemulihan](review/E05/STAGES.md) serta [laporan](documentation/PHASE_E05_REPORT.md). RM0. Menunggu keputusan pengasas.

---

# MARISA_001 · D04 · Bahan dan shader anime

Asas GitHub 9e93c00756ebb3eed1a771516cfb1c39673eb7fd pada phase-004-marisa. M00 mengesahkan model dan arkib 003R. M01 menguji tindak balas warna. M02 memperbaiki pencahayaan belakang dan sorotan berarah. M03 mengesahkan 28 bahan serta 236 mesh. Semakan kamera berasingan mengunci hasil siluet. Lihat [peringkat](review/D04/STAGES.md), [laporan](documentation/PHASE_D04_REPORT.md) dan [pemulihan](RECOVERY_INSTRUCTIONS.md). Kos tambahan RM0. Semakan artistik dan kelulusan pengasas masih diperlukan.

---

# NEXUS SAGA · Marisa, The Trickster Jester

NEOFRAME STUDIO · Track A · Fasa 001 · ID dicadangkan MARISA_001

| Rekod | Hasil | Kedudukan |
|---|---|---|
| C00 | Asal mesin dan fail +77, hash kedua-dua cabang, 499 fail Hana, Blender dan 67 ujian Godot disahkan. | Pemeriksaan awal selesai |
| C01 | Pusingan 1, kelima-lima helaian, palet dan 37 kawasan panel disemak mengikut bidang kuasa. | Perlu padanan silang |
| C02A | Pusingan 2A, peta sisi dan U01–U10, kunci ekspresi, anatomi, rambut, topi dan pembinaan pakaian. | Dokumen seni disimpan, keputusan pengasas terbuka |
| C02B | Pusingan 2B, shader, bajet, kajian Hana, 15 protokol QC serta pelan pembangunan. | Pusingan 3 diperlukan |
| C03 | Pusingan 3, pembetulan, ujian dokumen, panduan PDF, buku HTML, borang keputusan dan pakej pemulihan. | CONDITIONAL PASS · tunggu pengasas, henti sebelum 002 |

## Membaca keluaran

- [Panduan pengasas lapan halaman](review/MARISA_PANDUAN_PENGASAS.pdf) memetakan 37 kawasan kepada lima helaian yang dimiliki pengasas, tanpa memuat semula gambar asal.
- [Buku penuh luar talian](review/MARISA_BUKU_FASA_001.html) mengandungi sepuluh dokumen dan borang maklum balas. [Spesifikasi induk](documentation/MARISA_MASTER_SPEC_V1.0.md) memberi pautan ke semua sumber Markdown.
- [Borang keputusan](review/FOUNDER_DECISIONS.md) membiarkan U01–U10 terbuka. [Semakan akhir](review/SEMAKAN_03.md) mencatat sebab dan batas perubahan.
- [Arahan pemulihan](RECOVERY_INSTRUCTIONS.md) menjelaskan cara menguji salinan. [Status](CURRENT_TASK_STATUS.md) dan [langkah seterusnya](NEXT_TASK.md) menandakan sempadan mandat.

Struktur penuh setempat /workspace/Marisa-001/art/marisa. Sandaran bersebelahan dalam /workspace/Marisa-001/backups. Fail asal rujukan, model, rig, animasi, GLB dan semua imej produksi tidak termasuk. Tiada GitHub push atau perubahan projek. Kos tambahan RM0.

## Fasa 002 · Track A

A00 — Cabang tempatan disemak, arkib C03 dipulihkan. Keputusan dan syarat semasa di review/002/MANDAT.md. Dokumen Fasa 001 ialah rekod sejarah. Tiada geometri setakat A00.

A01 — Model boleh sunting models/002/MARISA_001_blockout_v001.blend disimpan sebelum render penuh. Empat isipadu tertutup dan penanda wajah berasingan. Laporan review/002/geometry.json dijana daripada pembukaan dalam proses kedua. Ralat ujian dan pembetulan di KNOWN_ISSUES.md.

A01F — Empat render kepala Cycles CPU 1120 × 1120 selesai. Ujian tests/review_002.py --heads mengesahkan PNG berbeza dan kedua-dua tanda kelihatan pada sisi depan yang dipersetujui. Laporan sections.json memeriksa ukuran tujuh keratan dan sentuhan silang objek. Model A01 dibuka daripada arkib yang dipulihkan dan laporan geometri sepadan bait demi bait.

A02 — **Henti untuk semakan pengasas.** Bacaan pertama di [panduan blok](review/002/README.md) dan [PDF 4 halaman](review/002/MARISA_002_v001.pdf). Model v001 sama seperti A01. 11 PNG sebenar daripada Blender 4.3.2, profil kiri dan kanan, hadapan, belakang, tiga suku, tiga potret, tanah liat, siluet dan rangka. Pendaftaran rupa depan mengesahkan sisi dan ruang penanda secara kasar sahaja. Status seni masih terbuka. Tiada fail atau sistem luar art/marisa diubah. Tiada push atau Actions. Rekod pemulihan ZIP di snapshots bersebelahan pakej.

## Fasa 002B · BFinal

Pengasas membenarkan pemurnian wajah serta penerbitan khusus 002B di phase-004-marisa. A02, model asal dan helaian persendirian kekal dilindungi. B00 mengesahkan titik mula dan pemulihan, B01 merekod ralat, B02 menyimpan geometri yang lulus dan B02F enam paparan wajah. BFinal melengkapkan 13 render, PDF lima halaman, ujian, sumber, nota dan pemulihan. [Laporan](documentation/PHASE_002B_REPORT.md) · [Rekod semasa](CHECKPOINT.md) · [Had](documentation/KNOWN_ISSUES.md). Henti untuk pengasas. Tiada Fasa 003.

## 002C · CFinal

Pengasas membenarkan satu pusingan kecil dan push 002C sahaja. C00 6c7a601 mengesahkan A02 dan BFinal. C01 c661652 menyimpan model v002C sebelum render. CFinal merangkumi lapan PNG, PDF perbandingan, semakan mesh, sumber, manifest dan pemulihan. [Laporan](documentation/PHASE_002C_REPORT.md) · [Semakan pengasas](review/002C/MARISA_002C.pdf). Henti sehingga pengasas membuat keputusan.

## 003R · Sedia untuk semakan pengasas

Pengasas meluluskan pembersihan geometri dan penerbitan 003R sahaja daripada D03R di GitHub. R01 rambut dan topi, R02 kostum dan R03 siluet serta 11 render telah disimpan. Fail Blender baharu 5,288,650 bait, 236 mesh dan 172,294 segi tiga dinilai. 4,600 tepi sempadan dan 515 pasangan sekeluarga. Lihat [laporan](documentation/PHASE_003R_REPORT.md) dan [sejarah](review/003R/STAGES.md). Jangan bergerak ke D04 tanpa arahan baharu.
