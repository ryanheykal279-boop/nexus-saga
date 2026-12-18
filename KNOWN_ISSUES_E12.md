# Batasan E12

**Keutamaan pertama ialah ujian telefon Android ARM64.** [Semakan ADB](review/E12/adb.txt) tidak menemui peranti bersambung. Emulator, imej sistem dan KVM juga tidak tersedia. [Semakan APK](APK_E12_REPORT.md) mengesahkan arkib dan tandatangan. Ujian [sumber](review/E12/final_smoke.log) dan [data APK](review/E12/packed.log) masing-masing lulus 21/21 dalam Godot desktop di Cloud.

## Perkara yang perlu diuji pada telefon

| Ujian | Perkara yang perlu diperhatikan |
|---|---|
| Pasang dan buka APK debug | Semak tandatangan sebelum mengemas kini pemasangan lama. Kunci debug mungkin berbeza. Lindungi data aplikasi sebelum mempertimbangkan nyahpasang. Ikut [panduan pemasangan](RUN_E12.md). |
| Pilih kedua-dua hero dan tukar bahasa | Pastikan tekstur, model, ikon dan aksara Jepun muncul selepas aplikasi dibuka semula. Bahasa bermula dengan BM setiap kali proses baharu dilancarkan. |
| Gunakan dua jari serentak | Gerakkan hero sambil membidik. Cuba batal ke arah tengah skrin, lepaskan satu jari dan tukar aplikasi ketika membidik. Sahkan tiada pergerakan atau serangan tersangkut. |
| Semak tepi skrin dan bunyi | Cuba skrin bertakuk dan navigasi gerak isyarat. Pastikan kawalan tidak terlindung. Dengar kesan kemunculan, serangan, pecahan teras dan kemenangan. Render Cloud menggunakan pemacu audio Dummy. |
| Main beberapa gelombang dan ulang perlawanan | Perhatikan masa muat, penggunaan memori, suhu, kestabilan kadar bingkai dan tindak balas semasa klon, letupan dan tentera memenuhi skrin. Tiada nilai FPS Android diukur. |

## Prestasi dan kebolehbacaan

- Dalam [perbandingan Mirror Feint](MIRROR_FEINT_E12.md) pada 1280 × 720, panggilan lukisan dengan klon turun daripada [985](review/E12/mirror/before/profile.log) kepada [769](review/E12/mirror/after/profile.log). Purata masa bingkai pada Mesa llvmpipe meningkat daripada 336.31 kepada 357.52 ms. Memori video yang dilaporkan meningkat kira-kira 3.92 MiB. Tiada bukti peningkatan FPS pada telefon. [Log asal](review/E12/visual.log) merujuk kepada versi sebelum pengoptimuman.
- Hana menggunakan pemilihan aras perincian (LOD) asal. Pokok sempadan kurang terperinci, tumbuhan dikumpulkan mengikut kawasan dan beberapa kesan serta unit digunakan semula. Model Marisa asal dikekalkan. Kos menampilkan banyak unit dan kesan serentak pada GPU telefon masih perlu diukur.
- Dalam tetingkap desktop [960 × 540](review/E12/ui/small_aim0.png) dan [1600 × 720](review/E12/ui/wide_aim1.png), label “Perlahan” atau “Slow” milik minion boleh kelihatan di kaki Marisa apabila unit berhimpit. Penunjuk seretan E melintasi nama F dalam contoh bahasa Inggeris. Teks masih kelihatan di atas penunjuk, tetapi ibu jari sebenar boleh menutupnya. Bar HP dan nombor kerosakan juga boleh bertindih.
- Dua fon Noto dalam [e12/ui](e12/ui) mengandungi aksara yang digunakan sekarang. Apabila menambah teks Jepun, semak liputan aksara dan kemas kini kedua-dua fon jika perlu. Semakan editorial terjemahan masih diperlukan.

## Permainan solo

- Pemain Azure menentang tentera dan menara Crimson. Tiada rangkaian 5v5 atau AI hero lawan. Minion bergerak mengikut titik laluan dan mengelak unit berhampiran. Kesesakan dalam perlawanan panjang masih boleh berlaku.
- **Teras boleh diserang tanpa memusnahkan menara.** [Simulasi Marisa](review/E12/combat.log) mencapai kemenangan dalam 34.70 saat melalui gerakan dan serangan sah. Tempoh ini menunjukkan laluan pintas yang boleh menjejaskan imbangan. Ujian kekalahan menggunakan kerosakan terkawal pada teras Azure.
- Semak boleh menghalang serangan balas minion selagi hero tidak mendedahkan diri. Menara dan raksasa masih boleh mengesannya. Ujian *True Sight* menggunakan sasaran tersembunyi yang ditetapkan dalam simulasi. Sistem kabus perang seluruh peta belum tersedia.
- Tiga kad Splitting Dynamite berkongsi satu letupan di titik akhir. Kad tidak memeriksa setiap persilangan dengan unit. Klon Mirror Feint kekal di tempat asal untuk mengumpan serangan dan meletup. Klon tidak memburu sasaran sendiri.
- Kerosakan, jangka masa kemahiran, kekuatan gelombang dan tempoh perlawanan masih tertakluk pada ujian imbangan.

## Aset sementara

Hana masih menggunakan model tempur statik dengan gerakan kedudukan dan putaran. Marisa menggunakan klip asal E08. Menara, teras, tentera, raksasa, prop kemahiran dan sebahagian besar persekitaran dibina melalui kod. [Panduan penggantian aset](ASSET_REPLACEMENT_E12.md) menerangkan cara memasukkan model studio.

Slot rakaman suara masih kosong. Kesan bunyi sementara tanpa pertuturan digunakan untuk kemunculan dan kemenangan. Founder perlu membekalkan rakaman yang diluluskan serta model dan animasi akhir yang hendak menggantikan aset prototaip.

[Laporan dan bukti ujian](PHASE_E12_REPORT.md) · [Indeks visual](review/E12/README.md)
