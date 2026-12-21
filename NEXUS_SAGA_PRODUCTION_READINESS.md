# NEXUS SAGA · Kesediaan produksi pada E14

**Keputusan semakan teknikal — teruskan penilaian dalaman.** Permainan solo sudah boleh dinilai. Bukti prestasi telefon, lawan hero, ekonomi, rangkaian dan hak pengedaran masih belum mencukupi untuk memulakan produksi MOBA dalam talian. Founder mengesahkan pemasangan dan pelancaran **E13** serta menerima arah UI. Bukti itu hanya meliputi E13.

[Laporan E14](PHASE_E14_REPORT.md) menyenaraikan binaan, ukuran dan ujian akhir. Penilaian ini terhad kepada bahan yang boleh diperiksa dalam repositori. Semua angka dalam lajur terakhir ialah **cadangan syarat kemasukan produksi untuk kelulusan founder**. Tiada tuntutan bahawa ambang tersebut telah dicapai.

## Tafsiran status

| Status | Maksud |
|---|---|
| NOT STARTED | Tiada pelaksanaan bagi keupayaan utama dalam skop yang diperiksa. |
| PROTOTYPE | Sebahagian mekanisme boleh dicuba. Masih ada jurang besar sebelum sistem boleh digunakan sepenuhnya. |
| FUNCTIONAL | Aliran utama boleh digunakan dalam skop semasa. Kualiti keluaran atau skala sebenar masih perlu dibuktikan. |
| PRODUCTION READY | Semua syarat yang dipersetujui dipenuhi, termasuk ketahanan, pemulihan dan semakan pemilik. |
| VERIFIED | Kesediaan produksi turut disahkan semula pada binaan dan persekitaran sasaran dengan bukti yang boleh diaudit. |

## Matriks 13 sistem

| Sistem | Status | Bukti dan jurang E14 | Syarat yang dicadangkan |
|---|---|---|---|
| 1. Asas permainan | FUNCTIONAL | [Simulasi solo](e12/battle.gd) meliputi kelahiran hero, gelombang, objektif, teras, kemenangan dan kekalahan. [Aliran UI](tests/e13/flow.gd) boleh memaksa keputusan untuk menguji navigasi. Itu tidak mengukur keseimbangan satu perlawanan penuh. | Selesaikan 50 perlawanan penuh setiap hero tanpa memaksa kerosakan atau keputusan. Sifar kebuntuan, keputusan berganda dan kegagalan mula semula. |
| 2. Aliran penghasilan watak | FUNCTIONAL | [Hana](HANA_INTEGRITY_REPORT.md) mempunyai GLB dan atlas berbilang LOD. [Marisa](MARISA_INTEGRATION_REPORT.md) mempunyai 53 tulang, 119 sasaran bentuk dan 28 bahan pada sumber. Skrip pemuatan berbeza mengikut hero. | Dua import bersih bagi setiap hero. Sifar aset hilang, 100% semakan ikatan tulang, pemberat, UV, bahan dan sasaran bentuk lulus. Founder menerima perbandingan kamera tetap depan, sisi dan tiga suku setiap LOD. |
| 3. Animasi | PROTOTYPE | [Marisa](prototype/marisa/hero.gd) mempunyai tujuh klip. Beberapa aksi berkongsi klip cast. Model pertempuran Hana tiada rangka atau klip tubuh. Gerakan nod induk terhad kepada keseluruhan model. | Rig Hana diluluskan. Untuk setiap hero, sahkan idle, gerak, serangan, setiap kemahiran, reaksi dan kematian. Pada 30 dan 60 FPS, 100 kitaran pertukaran tanpa pose tersangkut. Peristiwa hentaman dalam satu langkah simulasi daripada masa reka bentuk. |
| 4. Pertempuran dan sasaran | FUNCTIONAL | [Bidikan](e12/targeting.gd) dan [kemahiran](e12/arsenal.gd) menyokong auto, manual, batal, perangkap, dinamit, klon, Horn dan tanda pasif. Input simulasi belum mewakili kependaman jari pada telefon. | Uji 100 gerak isyarat bagi setiap kemahiran pada setiap kelas telefon, termasuk batal, sentuh serentak dan kehilangan sasaran. Sifar cast berganda atau mana digunakan selepas batal. P95 dari sentuhan ke paparan bidikan ≤100 ms. |
| 5. Peta dan persekitaran | PROTOTYPE | [Medan 92 × 62](e12/field.gd) merangkumi tiga lorong, semak, kem dan halangan. [Menara, minion dan raksasa](ASSET_REPLACEMENT_E12.md) masih menggunakan model sementara yang boleh diganti. | Founder menerima semua model medan dan siluet pada empat pratetap. Uji 20 lintasan bagi setiap lorong dan kem dari kedua-dua arah. Sifar unit tersekat, halangan tidak kelihatan atau amaran hilang ketika menukar LOD. |
| 6. UI dan pengalaman pengguna | FUNCTIONAL | [20 skrin](UI_SCREEN_INDEX.md) dengan BM, Inggeris dan Jepun. [Tetapan E14](e13/settings.gd) boleh disimpan setempat. Takuk, papan kekunci dan sasaran sentuhan sebenar masih perlu diperiksa. | Semak 20 skrin × tiga bahasa × empat bentuk paparan. Sifar kawalan penting terpotong. Sekurang-kurangnya 9 daripada 10 pemain baharu memilih hero, bermain dan kembali ke menu tanpa bantuan. |
| 7. Prestasi Android | PROTOTYPE | [Pratetap](e13/prefs.gd), [diagnostik](e14/monitor.gd) dan [profil](tests/e14/audit.gd) tersedia. llvmpipe menggunakan CPU Cloud. Kiraan arahan lukisan tidak menentukan FPS GPU telefon. | Lulus protokol telefon di bawah bagi setiap profil yang ditawarkan. Terbitkan rekod untuk setiap peranti, termasuk kes yang gagal. |
| 8. Lawan AI | PROTOTYPE | [Menara, minion dan neutral](e12/battle.gd) memilih sasaran serta bertindak melalui peraturan. Hanya satu hero pemain diwujudkan. Tiada hero lawan yang boleh berundur, menggunakan kemahiran dan merebut objektif sendiri. | Dalam 100 perlawanan bot setiap sisi, sekurang-kurangnya 95 tamat dalam tempoh reka bentuk. Sifar tindakan menembusi kabus penglihatan atau memintas syarat mana dan cooldown. |
| 9. Ekonomi dan perkembangan perlawanan | NOT STARTED | [Skor](e13/combat/score.gd) mengira menara dan kesihatan teras. Buff sementara dan rekod menang setempat tersedia. Tiada kitaran ganjaran emas, XP, aras atau pembelian item. | Luluskan peraturan ganjaran. Ulang 1,000 urutan bunuh, bantuan, beli dan mati. Sifar baki negatif, ganjaran berganda atau perbezaan baki selepas main semula urutan sama. |
| 10. Seni bina berbilang pemain | NOT STARTED | [Perlawanan](e13/match.gd) menjalankan simulasi setempat. Tiada pelayan berkuasa, penyegerakan sesi atau sambungan semula pemain. | Buktikan satu perlawanan dengan dua pasukan penuh pada saiz yang dipersetujui. Ulang 30 sesi dengan kependaman pergi balik 150 ms dan kehilangan paket 2%. Semua klien menerima keputusan sama, sambung semula ≤10 saat dan sifar arahan tidak sah diterima. |
| 11. Pengedaran kandungan | PROTOTYPE | [Katalog tempatan](e14/content/catalog.gd) memeriksa versi, SHA-256 dan keserasian. [Ujian](review/E14/content.log) menggunakan lapan ZIP sebenar dalam tujuh kategori. 1,280 MiB ialah saiz dalam indeks simulasi sahaja. | Pasang lebih 1 GiB muatan sebenar pada telefon. Uji kegagalan ruang, pek rosak dan gangguan pada 10%, 50% serta 90%. Setiap kali, kekalkan versi sah terakhir dan pastikan kedua-dua hero boleh dimainkan luar talian. |
| 12. Pelesenan aset | PROTOTYPE | Tiga notis fon tersedia. Semakan asal usul fail dan hash belum membuktikan hak pengedaran komersial. Lihat inventori di bawah. | Daftar 100% aset dan kebergantungan dalam binaan. Sifar hak penggunaan atau notis wajib yang belum disahkan. Semak semula dengan pihak yang bertanggungjawab terhadap hak cipta. |
| 13. Ujian dan proses keluaran | FUNCTIONAL | [Eksport debug](tools/export-android-debug.sh), ujian Godot dan semakan pakej tersedia. Semakan arkib dan data pada desktop tidak menguji pemasangan Android, kemas kini atau pemulihan binaan keluaran. | Dua binaan bersih daripada commit sama. Sahkan kandungan, identiti pakej, sijil dan SHA-256 setiap binaan. Uji pasang bersih, naik taraf dengan rekod lama dan pemulihan bagi setiap kelas peranti. Sifar isu kritikal terbuka. |

## Protokol prestasi telefon yang dicadangkan

1. Tentukan sekurang-kurangnya tiga telefon ARM64 fizikal yang mewakili kelas rendah, pertengahan dan tinggi. Catat model, SoC, GPU, RAM, Android, resolusi, had FPS, AA, suhu mula, SHA-256 APK dan tahap grafik sebenar.
2. Jalankan tiga sesi 20 minit bagi setiap kombinasi yang disokong. Ulang laluan sama termasuk tengah peta, pertembungan minion, gerakan kamera, Mirror Feint sebelum dan semasa letupan, Horn dan kemusnahan teras. Asingkan masa pemuatan.
3. Untuk sasaran 30 FPS, cadangkan P95 masa bingkai ≤33.4 ms. Untuk 60 FPS, cadangkan ≤16.7 ms. Lapor P99, bilangan bingkai melebihi 100 ms serta prestasi lima minit terakhir. Nilai Medium mengikut had yang dipilih dan nyatakan sasaran Ultra sebelum ujian.
4. Ukur memori proses Android selepas pemanasan serta selepas 20 kitaran menu, arena dan mula semula. Cadangkan pertumbuhan memori PSS ≤10% selepas penstabilan, sifar ranap, sifar aplikasi tidak responsif dan sifar penutupan paksa akibat haba. Bandingkan dapatan dengan panel Godot secara berasingan.

## Inventori hak penggunaan

- **Fon.** Semak [notis aset](assets/fonts/OFL.txt), [UI E12](e12/ui/OFL.txt) dan [UI E13](e13/fonts/OFL.txt) untuk subset Noto CJK. Periksa kesepadanan keluarga, versi, pemegang hak dan notis OFL dalam binaan yang diedarkan.
- **Watak dan bunyi.** Jejak pemilik model, ilustrasi rujukan, tekstur, animasi, logo, ikon serta 15 WAV dalam [koleksi Marisa](prototype/marisa/sfx). [Sebelas slot suara](prototype/marisa/voice.json) hanya menyenaraikan teks dan nama fail yang dijangka. Dapatkan hak rakaman sebelum mengaktifkannya.
- **Enjin dan komponen.** Sahkan notis Godot serta kebergantungan pihak ketiga untuk templat Android yang benar-benar digunakan. Pautkan setiap entri daftar kepada sumber, pencipta, bukti kebenaran, skop penggunaan, atribusi dan lokasi dalam binaan. Lesen fon tidak meliputi aset lain.

Founder perlu menetapkan sama ada skop keluaran pertama kekal solo atau merangkumi permainan dalam talian. Jika skopnya solo, rekodkan keputusan menangguhkan ciri dalam talian secara eksplisit. Status sistem yang belum dilaksanakan kekal sehingga bukti baharu diperoleh.

## Hala tuju rasmi founder

| Fasa | Skop diluluskan |
|---|---|
| E14 | Technical Foundation |
| E15 | Premium Anime Map |
| E16 | Advanced Animation and Combat |
| E17 | Intelligent AI Bots |
| E18 | Complete MOBA Match |
| E19 | Multiplayer Foundation |
| E20 | Final Vertical Slice and Production Approval |

Semakan ini berhenti pada E14. Lima sistem FUNCTIONAL, enam PROTOTYPE dan dua NOT STARTED. Tiada sistem bertaraf PRODUCTION READY atau VERIFIED. E15 belum bermula. Official Production P01 hanya boleh bermula selepas E20 melepasi penilaian kesediaan produksi dan founder memberikan kelulusan.
