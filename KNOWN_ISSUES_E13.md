# NEXUS SAGA · E13 · Batasan dan semakan founder

## Akses reka bentuk

- **Figma belum dikemas kini.** Tiada penyambung Figma atau pilihan untuk menyambung semula dalam sesi ini. Proksi Cloud menyekat kedua-dua domain Figma dengan HTTP 403 sebelum pengesahan akaun. Punca ini tidak memberikan maklumat tentang kelayakan pelan Education. Belum ada halaman, bingkai, ID nod atau tangkapan skrin Figma hasil sesi ini. [Audit](design/E13/AUDIT.md).
- **Emblem studio dan pemuatan.** Tiada SVG studio atau eksport pemuatan rasmi yang boleh dibuka di ruang kerja. Kekalkan teks NEOFRAME STUDIO sehingga aset diluluskan. Tetapkan tekstur lutsinar pada medan `studio_lockup` dalam [main.tscn](e13/main.tscn). Semak komposisi pemuatan terhadap sumber rasmi setelah tersedia.
- [Pemalam setempat](design/E13/README.md) belum dijalankan dalam Figma. Semak pemilikan pasukan Education dan fail aktif sebelum mengimport. Jika ID tidak didedahkan, pemalam bergantung pada nama dokumen serta pautan Share yang ditampal. Ia tidak dapat memeriksa keahlian pasukan sendiri. Font gantian, pautan prototaip dan kebolehbacaan pada canvas memerlukan semakan sebenar.

## Skop prototaip

- Mod ialah latihan solo tiga lorong dengan pilihan bidikan. Tiada pelanggan rangkaian, padanan dalam talian, ekonomi kostum atau akaun awan. Profil dan tetapan disimpan pada peranti. Rekod boleh hilang jika data aplikasi dipadam. Mod ulang perlawanan menggunakan arena E12.
- Hana dan Marisa boleh dipilih. Senarai menggunakan medan kunci untuk sekatan masa depan. Kedua-duanya mempunyai satu kostum sedia ada. Gerakan Hana ialah ayunan halus pada nod induk model bertopeng. Marisa menggunakan animasi Idle asal. Tiada rig atau skin baharu. Tiada pasif atau slot R ditambah kepada Hana. Peranan, tahap kesukaran dan teks latar menu ialah cadangan editorial yang masih boleh disemak founder. Dunia asal Marisa belum dinyatakan.
- Tiada fail suara yang disahkan. Butang suara disembunyikan, slot suara kekal senyap dan kesan bunyi bukan lisan sedia ada digunakan. Tiada suara sintetik.
- Model menara, minion dan raksasa sementara daripada E12 kekal. Perubahan E13 tertumpu pada UI. [Panduan penggantian E12](ASSET_REPLACEMENT_E12.md).
- Dua skrip Marisa berbeza daripada sumber E08 sebelum integrasi. Kedua-duanya sama dengan E09 dan E12 seperti dalam [semakan integriti](review/E13/integrity.txt).

## Prestasi dan ujian peranti

- [Sampel Cloud](review/E13/metrics/cloud.log) mencatat 5.72 hingga 11.42 FPS pada tiga paparan menu. Renderer perisian llvmpipe dan sampel 20 bingkai tidak mewakili GPU telefon. Kos Marisa, terutamanya bersama klon [Mirror Feint](MIRROR_FEINT_E12.md), perlu dipantau pada peranti. Ujian E13 menyemak fungsi klon. Tiada pengukuran baharu kos klon dalam pertempuran panjang.
- Pengoptimuman latar mengurangkan arahan lukisan sambil menggunakan lebih banyak memori tekstur. Pilih Marisa masih mencecah 853 draw call. Uji peranti berspesifikasi rendah dengan MSAA dimatikan dan had 30 FPS, kemudian bandingkan dengan 2× dan 60 FPS pada peranti lebih berkuasa. Had tetapan bukan jaminan kadar bingkai.
- APK debug ARM64 lulus semakan pakej dan data. Tiada telefon atau emulator. Belum disahkan pada Android untuk pemasangan, buka semula, fokus selepas aplikasi dijeda, input serentak, papan kekunci maya, takuk, bar navigasi, audio, jangka hayat bateri atau suhu. [Prosedur pemasangan](RUN_E13.md).
- Ujian ruang selamat menilai kedudukan kawalan pada empat saiz dengan insets simulasi. Pada skrin kecil, nilai keterbacaan teks sekunder, ketepatan sasaran sentuhan dan perubahan ruang apabila papan kekunci muncul. Semak semula BM, Inggeris dan Jepun pada peranti. Subset fon terhad kepada aksara yang tersedia dalam UI dan aksara asas. Jalankan semula alat fon apabila teks baharu diperkenalkan.
