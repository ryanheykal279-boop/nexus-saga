# 003R · Perubahan geometri

## Tepi terbuka

Audit BMesh memeriksa bilangan muka setiap tepi dan darjah bucu pada sempadan. Semua bucu sempadan mempunyai dua jiran sempadan. Tiada rantai terputus atau cabang T dikesan pada kedua-dua versi. [Inventori CSV](../review/003R/boundaries.csv) menunjukkan panjang setiap gelung mengikut objek.

| Bahagian | Sebelum | Selepas | Sebab |
|---|---:|---:|---|
| Badan | 256 | 256 | Mask leher dan pergelangan, 124 + 66 + 66 |
| Mata, kening dan garis | 1,780 | 1,780 | Grafik muka terbuka mengikut kontur |
| Tanda pipi | 252 | 252 | Tiga keping boleh sunting |
| Rambut | 96 | 48 | Tutup kutub lapik, simpan keliling bawah |
| Topi | 800 | 144 | Tutup dua kutub, kekalkan dua lingkaran bawah 72 tepi |
| Kostum | 3,336 | 2,120 | Pulangan tepi trim, kekalkan panel, kelim dan bukaan sendi |

Tiga lubang kecil di puncak ditutup dengan 192 segi tiga. Ketebalan Solidify pada jalur dan manset menutup 1,728 tepi tambahan tanpa menyatukan objek berlainan. Penurunan 1,920 ialah perubahan jumlah sempadan. Menganggap kesemuanya kerosakan akan memberi gambaran salah. Isipadu bertanda menguji orientasi keseluruhan objek tertutup. Ujian ini tidak menentukan arah luar mutlak setiap panel terbuka.

## Lapisan rambut dan topi

Licinkan pusat dan lebar keratan sepanjang helaian tanpa meratakan hujung. Pisahkan arah dua tingkat tengkuk, pendekkan hujung poni tengah sedikit dan halakan rambut sisi mengikut lengkung pipi. Percubaan lentikan tinggi menimbulkan lipatan pada tiga helaian halus. Versi terpilih mengurangkan kenaikan hujung dan mengalihkan arah ke depan. Audit kendiri kembali kosong. Lima kumpulan rambut dan suis koleksi topi kekal berasingan.

Jalur melengkung mengikut dahi. Tanduk, penutup, cangkuk dan loceng dialih serentak ke luar serta sedikit ke bawah. Jalur timbul bersambung pada jalur utama. Lampu isian studio diluruskan dan bayang lampu itu dimatikan untuk mengurangkan bayang keras di bawah poni. Lampu utama masih membentuk bayang. Kesan ini bergantung pada pencahayaan Blender. Bahan kekal sementara.

## Lapisan kostum

Kecilkan pangkal ruf dan masukkan ke dalam gelang leher supaya lipatan gading tidak muncul di luar panel. Tiruskan hujung bawah bodis dan kepala panel pinggul di dalam tali pinggang. Panjangkan garis tengah belakang ke hiasan. Selaraskan kedudukan lengan kembung, lengan bawah, manset dan lapik pergelangan. Profil manset pertama yang berlipat apabila diberi ketebalan diganti dengan gelang teratur sebelum disimpan sebagai R02.

Rapatkan tabard mengikut pinggul, kekalkan kepingan depan dan belakang. Asingkan bahagian dalam paha kiri dan kanan, agih ketinggian baris corak seluar, tambah isi pada betis dan kumpulkan kain ke dalam manset buku lali. Naikkan hujung kasut dan loceng bersama. Benamkan pangkal relief emas ke tapak supaya tiga cabang di setiap kasut tidak terapung.

## Persilangan dan jarak

BVH menguji 27,730 pasangan objek berbeza dalam koordinat dunia selepas modifier. Semakan dalam mesh mengabaikan pasangan segi tiga yang berkongsi bucu. Hubungan dua telinga dengan kepala serta dua bahagian lengkung pipi kanan dilapor berasingan. [Daftar pasangan](../review/003R/contacts.csv) menyertakan kiraan pasangan segi tiga sebelum dan selepas. Kelas tujuan ditentukan mengikut fungsi komponen dan pemeriksaan visual. Bilangan persilangan tidak mengukur kedalaman penembusan.

| Kumpulan | Sebelum | Selepas |
|---|---:|---:|
| Rambut | 265 | 258 |
| Topi | 29 | 33 |
| Kostum | 225 | 224 |

Daripada 519 pasangan awal, 489 kekal dan 30 terlerai. Empat daripada 30 berkaitan masalah tembus kolar atau bodis, sembilan lagi melibatkan risiko di pinggang, seluar dan manset. Baki 17 berubah akibat pelarasan bentuk. Ada 26 sentuhan baharu di sambungan jalur, tabard, jahitan dan hiasan. Daripada 515 pasangan akhir, 258 lapisan rambut, 151 cantuman, 86 jahitan dan 20 sambungan diberi perhatian khusus.

[Ujian enam arah](../review/003R/seams.csv) mengesan 1,648 titik sampel pada garis persilangan 20 pasangan. Satu titik diambil bagi setiap pasangan segi tiga dengan mempuratakan titik potongan tepi. Titik dikira terdedah apabila permukaan pertama berada dalam 0.25 mm daripada sampel. Sepuluh pasangan terlindung termasuk kedua-dua pangkal tanduk, sambungan pinggul dan sebahagian jahitan bahu. Sepuluh lagi kelihatan pada cantuman lengan kembung dengan bodis, panel, kerongsang atau jalur emas. Ini garis pertemuan yang dijangka dalam pose neutral. Ujian rig diperlukan kelak.

| Jarak sampel terendah, mm | D03R | 003R |
|---|---:|---:|
| Rambut dengan anatomi termasuk telinga | 3.411 | 1.464 |
| Rambut dengan topi | 3.992 | 3.017 |
| Rambut dengan pakaian | 18.003 | 19.927 |
| Pakaian dengan kulit terdedah | 0.076 | 3.424 |

Nilai diambil daripada semua bucu satu kumpulan ke segi tiga kumpulan lain dan sebaliknya. Minimum sebenar antara dua tepi boleh lebih kecil. Tiada persilangan antara kumpulan ini pada pose neutral. Kulit terlindung di bawah Mask tidak termasuk dalam pengukuran.

## Orientasi petak

Semakan awal keseluruhan hash kubah tidak sepadan kerana 72 muka penutup baharu. Salinan pemulihan disimpan sebelum siasatan. Ujian berasingan pada 1,440 quad asal kubah dan semua muka asal lima komponen bercorak lain mengesahkan bait UV dan pilihan bahan tidak berubah. Tiada quad terbalik atau berluas UV sifar. Corak ditetapkan pada muka mesh. Kanan watak polos, kiri berkotak untuk tanduk dan seluar. Panel pinggul kanan berkotak mengikut R04.

Peratusil ke-95 sisihan daripada sudut tepat antara sisi pertama dan sisi keempat quad selepas ubah bentuk ialah 10.48° untuk kubah, 17.87° tanduk, 17.07° dan 17.16° lengan, 13.06° panel pinggul dan 14.69° seluar. Sisihan pada bahagian melengkung masih wujud, terutama dekat hujung tanduk dan lengan. Nilai ini mengukur serongan setempat, bukan nisbah sisi, regangan dinamik atau sijil ketepatan artistik.
