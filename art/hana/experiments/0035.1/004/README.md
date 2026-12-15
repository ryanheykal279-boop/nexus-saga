# NEXUS Automatic LOD Controller V0.1

Godot 4.7.2, model statik Hana Mechanic. Dari folder ini, jalankan `bash run.sh` untuk ujian headless atau `bash run.sh preview` untuk pratonton interaktif dengan paparan grafik. Pelancar menyalin sumber yang diperlukan ke projek sementara dan membersihkannya selepas tamat. Tiada salinan GLB baharu disimpan dalam Git.

| Kekunci | Fungsi | GLB asal |
|---|---|---|
| A | Automatik setiap bingkai | Low hingga High sahaja |
| ↑ / ↓ | Zum masuk / keluar | Kamera ortografik |
| 1 | Low | 003 |
| 2 | Medium | 003.5 |
| 3 | High | 003.5 |
| S | Pratonton Showcase | 002 |
| B / N | Blink / neutral | Showcase melalui pengawal 002 |

## Penggunaan semula

Gunakan satu objek `lod.gd` untuk satu MeshInstance3D yang dikawal secara eksklusif. Panggil `setup(actor, provider, config)` sekali. Provider menerima nombor Tier dan memulangkan [Mesh, Material] yang sepadan. Gunakan cache bersama seperti lab.gd jika ada beberapa aktor. Setiap pengawal menyimpan rujukan pasangan sehingga dilepaskan. Pemuatan pertama berlaku secara segerak apabila tahap diminta dan boleh menyebabkan jeda. Tiada pemuatan Showcase sewaktu automatik. Hentikan panggilan `automatic(camera)` ketika mod manual atau pratonton seperti dalam demo.gd. Gunakan `apply_pose` untuk ekspresi. Jangan andaikan pose bertahan selepas mesh ditukar.

Saiz ialah jarak piksel antara unjuran tapak dan titik setinggi 1.70 m pada paksi Y tempatan. Ini mengelakkan perubahan saiz rujukan apabila mesh bertukar. Ia mengikut skala dan perspektif, tetapi boleh meremehkan saiz dari sudut hampir tegak di atas kepala. Kamera di belakang aktor yang menghadap jauh daripadanya tidak mencetuskan pertukaran jika salah satu titik berada di belakang satah kamera.

Ambang percubaan dalam lod.cfg menggunakan piksel viewport. Pada pilihan awal atau selepas Showcase, Medium bermula pada 100 dan High pada 220. Naik pada ≥112 dan ≥232, turun pada <88 dan <208. Lompatan terus dibenarkan. Hysteresis tidak menghadkan kadar pertukaran jika saiz berulang kali melintasi keseluruhan jalur. Input tidak sah mengekalkan tahap semasa.

Ujian headless menggunakan viewport logik 960 × 640. Semakan meliputi ambang, turun naik kecil, lompatan, transform, bahan, pengasingan ekspresi, kamera ortografik dan perspektif, input tidak sah dan bilangan permintaan aset. Tiada ujian visual interaktif, animasi skeletal, FPS atau peranti Android.
