# E08 · Mandat dan sempadan

Pengasas meluluskan latihan kemahiran Marisa, kesan sementara, rangka suara kosong, pemulihan dan penerbitan selepas ujian. Rujukan tunggal MARISA_E08_REFERENCE_PACK.png digunakan secara persendirian. E07 kekal sebagai checkpoint. [Peraturan](documentation/MARISA_SKILL_SYSTEM.md) menyenaraikan andaian angka termasuk E. Tiada sistem global, suara sebenar atau multiplayer.

---

# E07 · Arahan baharu pengasas

Pengasas meluluskan eksport daripada E06, prototaip Godot, ujian serta push bersyarat ke phase-004-marisa. Gunakan projek terasing [godot/E07](godot/E07) kerana art/.gdignore. Kekalkan bahan melalui parameter D04 dan shader Godot. Kunci semua sampel melalui .import. Gunakan arena dan kamera permainan sebagai ukuran. Pengawal memaparkan animasi sahaja. Rekod teknikal di [GODOT_IMPORT_NOTES](documentation/GODOT_IMPORT_NOTES.md).

---

# E06 · Mandat dan kaedah
Pengasas membenarkan pemurnian IK dan jari, pandangan, tujuh klip ujian dan penerbitan pada phase-004-marisa selepas validasi termasuk pemulihan. Had E05 mengenai animasi digantikan hanya bagi klip tersebut. Kadar 20 fps memberi bilangan sela bulat untuk semua tempoh. Kekalkan FK lalai dan semua bentuk asal. Laraskan pemberat dan gerakan tanpa mengubah koordinat asas atau shader. [Rekod calon](review/E06/STAGES.md). E07 dan integrasi permainan belum diluluskan.

---

# E05 · Keputusan

- Mandat pengasas menggantikan hentian D04 untuk rig, shape keys, ujian deformasi dan penerbitan E05 sahaja. Tiada kebenaran E06.
- Gunakan FK dengan dua tulang selangka serta kawalan sekunder manual. Pengikatan kepala dan penukaran ruang sebelum skinning mengekalkan graf shader D04. Mata dibatasi mengikut ujian sentuhan.
- Gunakan pelaras armature dan bentuk relatif berganda pada lapisan mata. Neutral ialah asas. Kekalkan permukaan mulut, wajah, rambut, topi dan pakaian asal.
- Audit tambahan badan di bawah Mask membawa kepada pembetulan pemberat pelvis. Kekalkan semua calon pemulihan lama di snapshots tempatan. Gunakan ZIP akhir untuk pemulihan bersama GitHub.

---

# D04 · Mandat dan keputusan

- Pengasas meluluskan D04 sahaja pada salinan 003R serta penerbitan ke phase-004-marisa. Hentian lama untuk D04 telah diganti oleh mandat ini. E05 kekal tertangguh.
- Gunakan palet sRGB yang dibekalkan pengasas untuk 13 peranan, termasuk dua kegunaan magenta. Gunakan warna sokongan berasingan dan kekalkan indeks poligon, UV dan keseluruhan geometri.
- Gunakan arah studio bersama dan tiga tona dalam Cycles. Elakkan pergantungan pada tekstur luar dan shader khusus enjin. Corak dam terikat pada poligon asal. Pemindahan memerlukan semakan masa depan.
- Hidupkan semula adegan asal bagi setiap pandangan supaya turutan kamera tidak mempengaruhi sempadan piksel. Simpan salinan ujian dan arkib pemulihan akhir secara berasingan.

---

# Log keputusan · Fasa 001

| ID | Asal dan taraf | Keputusan dan sebab |
|---|---|---|
| F01 | Pengasas | Fasa 000 disemak. Fasa 001 sahaja dibenarkan. Track A, RM0, tanpa penerbitan, tanpa model. |
| F02 | Pengasas | Bidang kuasa 01 tubuh, 02 muka, 03 rambut dan topi, 04 pakaian, 05 mutu persembahan dan sasaran teknikal. |
| T00 | Dilaksanakan | Kerja di luar checkout dan ZIP berperingkat. Cabang phase-004-marisa daripada main hanya cadangan. Tiada salinan rupa atau fail Hana. |
| T01 | Dilaksanakan | Kekalkan konfigurasi terbitan. Versi mesin dan terbitan terkini sama. Rekod versi draf 3 berasaskan versi itu dan mengandungi ujian Blender. Tiada pemasangan atau perubahan tetapan. |
| T02 | Kaedah audit | KW dan KiW sentiasa relatif kepada pemakai. Indeks panel berpandukan paparan. Simpan teks dan koordinat sahaja untuk mengelak pengedaran helaian. |
| T03 | Cadangan | Orientasi pemakai KW untuk lengkung, tanduk dan seluar polos. KiW untuk wajik, tanduk dan seluar petak. Jangan putuskan U01–U02 secara automatik. |
| T04 | Cadangan | U03 memihak R02 untuk muka dan R05 untuk fabrik. U04 menggunakan mercu anatomi terpisah daripada rambut. Tiada angka meter diluluskan. |
| T05 | Ditolak sebagai asas | Cermin UV seluruh watak, penskalaan tubuh dengan angka tanpa unit, warna kod lapisan R03 sebagai pewarna sebenar dan pemakaian label R05 sebagai ukuran rig. |
| T06 | Cadangan | Cel tiga tona, ruang kepala untuk bayang muka dan UV rehat bagi rambut. Uji swatch, cahaya terkawal dan GL Compatibility. |
| T07 | Cadangan | 50k/25k/12k segi tiga sebagai pusat kerja. Showcase ditangguhkan. Sasaran peranti dan FPS belum ditetapkan. |
| T08 | Ditolak | Pemindahan terus shader dengan pemalar kedudukan Hana, pengurangan automatik semua komponen dan menganggap log headless sebagai bukti kualiti visual. |
| T09 | Pusingan 3 | Jangan normalisasi ralat profil dengan jarak pupil. Uji sempadan setiap komponen selain IoU seluruh badan. Kunci kaedah persentil dan pendaftaran sebelum sasaran dibekukan. |
| T10 | Pusingan 3 | Berikan peta lokasi tanpa pengedaran semula rujukan. Hanya dokumentasi dan skrip penerbitan dokumen serta ujian pakej disertakan. |
| T11 | Keputusan kerja | CONDITIONAL PASS untuk semakan seni. Tiada mandat Fasa 002. Tiada pengesahan visual model atau kelulusan pengasas tersirat. |

## Fasa 002

Pengasas membenarkan cabang daripada main dan satu blok awal. Lihat review/002/MANDAT.md bagi U01–U10 yang menggantikan rekod keputusan tertunda. Simpan 9d317fe sebagai salinan C03. Tiada push. A00 mendahului sebarang geometri. Skala kerja 1H = 0.25 unit meter hanyalah tetapan paparan, bukan tinggi rasmi.

A02 — Gunakan peragawati legap dan penanda berasingan untuk menguji identiti sebelum menyelesaikan anatomi wajah. Skala kamera badan 7.22H, potret 1.36H. Semakan QA teknikal memberi bukti ukuran, bukan kelulusan seni. Tiada perubahan reka bentuk selepas render pertama yang dihantar.

## 002B

- Pengasas membenarkan 002B dan push khusus checkpoint pada phase-004-marisa selepas ujian pemulihan. Tiada izin melangkaui 002B. Mandat ini mengatasi catatan A02 yang lebih lama.
- Gunakan R02 dan R01 sahaja untuk membentuk wajah dan nisbah. Keutamaan sisi mengikut pemakai. R05 menunjukkan mutu sasaran. Tiga helaian selain R01 dan R02 tidak digunakan untuk membina geometri.
- Gantikan sambungan bertindih dengan satu permukaan, kekalkan sisipan mata dan tanda berasingan serta bibir tertutup. Sebab, alternatif dan had dinyatakan dalam documentation/TOPOLOGY_NOTES.md dan review/002B/ITERATIONS.md. Tiada kunci rupa akhir.

## 002C

Pengasas membenarkan pemurnian wajah dan push 002C di phase-004-marisa. Kekalkan topologi, kamera, bahan dan penanda pipi 002B. R01 untuk tubuh, R02 untuk wajah, R05 hanya untuk mutu. Pelarasan geometri kelopak mengatasi pemampatan imej atau perubahan kamera. Rujuk review/002C/ITERATIONS.md. Tiada mandat seterusnya.

## 003R · Geometri sahaja

Kelulusan pengasas mengatasi sekatan pembangunan 002C hanya bagi kerja geometri, siluet, semakan dan penerbitan 003R. Asingkan 25 fail terdahulu yang belum diterbitkan. Kekalkan asas 002C dan bahan sementara D03R. Tolak pengisian automatik semua sempadan, lentikan yang menyebabkan lipatan kendiri serta manset yang bertembung setelah diberi ketebalan. Kekalkan gelung pemasangan, catat tujuan setiap sentuhan dan uji secara neutral. D04 belum bermula.
