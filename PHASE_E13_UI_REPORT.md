# NEXUS SAGA · E13 · Sistem UI NeoFrame

**Binaan untuk semakan founder.** [Pasang APK ARM64](RUN_E13.md) · [Lihat 20 skrin](UI_SCREEN_INDEX.md) · [Semak batasan](KNOWN_ISSUES_E13.md)

## Status fail reka bentuk

Sasaran tunggal ialah [NEXUS SAGA — NeoFrame UI System](https://www.figma.com/design/2rMUjBlzoOB57f5r7WCuO0), kunci `2rMUjBlzoOB57f5r7WCuO0`. Nama dan kunci datang daripada founder. Pelan Education dilaporkan aktif oleh founder. Sesi ini tidak mempunyai penyambung Figma atau fungsi untuk memperbaharui sesi. Cubaan akses web dan API menerima HTTP 403 daripada proksi Cloud sebelum pengesahan akaun. Pasukan aktif, hak sunting dan kandungan fail belum dapat disahkan.

**Tiada suntingan canvas.** Tiada fail Figma baharu, halaman, bingkai, nod atau tangkapan Figma dicipta melalui sesi ini. [Audit awal](design/E13/AUDIT.md) merekodkan keadaan sumber. Emblem rasmi dan eksport pemuatan tidak tersedia sebagai fail. Pembukaan Godot menggunakan nama studio sementara. Pemuatan menggunakan komposisi asal Godot dan model sebenar.

[Pemalam pembangunan](release/E13/NEXUS-SAGA-E13-Figma.zip) menyediakan papan asas, komponen dan aliran interaktif untuk dimasukkan ke fail rasmi apabila akses tersedia. Rancangan halaman ialah `NEXUS SAGA / E13`. Lapisan boleh sunting termasuk teks, ikon, gaya dan komponen. Potret serta peta ialah imej sumber. [Simulasi API](review/E13/figma-tool.log) memeriksa 31 komponen, 26 gaya, 30 bingkai skrin termasuk variasi hero, 90 interaksi serta pembatalan dan import berulang. Ia tidak mengesahkan hasil visual atau ID dalam Figma. [Arahan import](design/E13/README.md) menerangkan cara menyalin pautan nod selepas import sebenar.

## Skop Godot 4.7.2

Cabang `phase-013-neoframe-ui-system` bermula dengan E12 `6f866ac0436cc118de12908e6f19d5ab4bdf21ad`. Fail baharu diasingkan dalam `e13/`, `tests/e13/`, `design/E13/`, `review/E13/` dan `release/E13/`. Konfigurasi projek dan pratetap eksport menunjuk ke E13. Untuk perbandingan, buka [pemilihan E12](e12/select.tscn) terus atau gunakan checkpoint E12 dalam direktori kerja berasingan.

- [NeoFrame](e13/main.tscn) menyatukan 16 halaman termasuk pembukaan, logo, pemuatan, menu, lobi, pemilihan, butiran, kemahiran, kostum, mod, persediaan, profil dan tetapan. Empat keadaan perlawanan meliputi HUD, jeda, kemenangan dan kekalahan. [Indeks](UI_SCREEN_INDEX.md) memetakan setiap skrin kepada skrip dan render.
- [Pentas](e13/stage.gd) menggunakan satu kamera dengan satu paparan 3D 544 × 816. Menukar hero membebaskan paparan hero lama. Hana menggunakan model bertopeng dengan gerakan lembut pada nod induk. Marisa menggunakan animasi Idle yang tersedia. Kamera boleh diputar, dizum dan ditetapkan semula. Pencahayaan sekeliling dilukis pada latar bagi memelihara shader asal.
- [Pilihan hero](e13/heroes.gd) menyediakan carian, penapis peranan serta dunia dan semakan kunci sebelum Sedia. Dua hero dibuka. Pilihan mod menggunakan arena solo tiga lorong dengan bidikan manual atau automatik. Persediaan menunggu muatan arena yang sepadan dengan hero.
- [HUD](e13/hud.gd) menggunakan logik E12. Skor mengira menara musuh yang dimusnahkan setiap pasukan. Jam, HP kristal, gelombang, relik, amaran, minimap, potret dan kawalan kemahiran kekal dipaparkan semasa perlawanan. Jeda membekukan simulasi dan boleh membuka tetapan tanpa paparan hero kedua.
- [Pilihan setempat](e13/prefs.gd) menyimpan rekod permainan, hero, BM/EN/日本語, had 30 atau 60 FPS, MSAA, gerakan dan volum. Dua fon subset meliputi 468 titik kod yang diperiksa. [Inventori, token dan eksport](UI_COMPONENT_INVENTORY.md) serta [pemetaan, animasi dan ruang selamat](FIGMA_TO_GODOT_MAPPING.md) merangkumi panduan pelaksanaan.

## Bukti ujian Cloud

| Ujian | Hasil | Had |
|---|---|---|
| [Aliran sumber](review/E13/test-source.log) | 205/205, 20 skrin, kedua-dua hero | Headless. Input dan potongan skrin disimulasikan. |
| [Data daripada APK](review/E13/packed.log) | 205/205, semakan sumber dan rujukan import lulus | Godot desktop dengan data permainan yang diekstrak. |
| [Combat dan Arena](release/E13/verification.txt) | 46/46 dan 21/21 | Dijalankan sebelum eksport. |
| [Regresi E12](review/E13/e12_compat.log) | 21/21 | Salinan sementara ujian asap E12 menggunakan laluan terus ke `e12/select.tscn` kerana skrin permulaan projek berubah. |
| [Galeri](review/E13/visual.log) | 25 PNG Godot, GL Compatibility melalui Xvfb dan Mesa llvmpipe | Adegan dipentaskan. Masa simulasi tetap hanya untuk tangkapan. |
| [Perlindungan](review/E13/integrity.txt) | 500/500 Hana dan 41/41 asas. Fail yang dilindungi sama dengan E12. | Dua perbezaan dengan sumber pra-E09 diterangkan di bawah. |

Ujian interaktif merangkumi kembali ke menu, ulang perlawanan, jeda, bahasa, putaran, cubit untuk zum, sentuhan, input desktop dan semakan kawalan pada 1280 × 720, 1440 × 720, 800 × 450 dan 1024 × 768. Ujian Marisa merangkumi perangkap, dinamit, klon Mirror Feint, Deception Mark dan Horn of Catastrophe dengan Carnival. Hana kekal dengan Strike, Pulse, Step dan Restore. Tiada perubahan pada kit, rig, model, tekstur, bahan, shader atau bahasa VFX.

[Rekod E09](MARISA_INTEGRATION_REPORT.md) menjelaskan mengapa manifes E08 asal memberi 56/58. Skrip `prototype/marisa/effects.gd` dan `hud.gd` sudah berubah semasa integrasi E09. Kedua-duanya sepadan bait demi bait dengan E09 dan E12. [Rujukan GitHub](review/E13/protected-refs.txt) meliputi main, Hana, Marisa, E09 hingga E12.

## Kos pemaparan

[Latar asal](review/E13/metrics/before_main.png) menggunakan arahan lukisan berasingan. [Skrip prarender](tests/e13/bake_skyline.gd) menghasilkan tekstur statik 2048 × 1024 dengan alfa pradarab. Skrip menyimpan bentuk asal untuk suntingan. Pentas menggabungkan tanda senggat, menyembunyikan latar semasa pembukaan dan mengekalkan gerakan awan serta kamera. [Log awal](review/E13/metrics/before.log) dan [log akhir](review/E13/visual.log) menunjukkan kesannya.

| Bingkai 1280 × 720 | Draw call awal | Draw call akhir |
|---|---:|---:|
| Studio | 2,429 | 4 |
| Pemuatan | 2,773 | 367 |
| Menu Hana | 2,856 | 450 |
| Menu Marisa | 3,100 | 694 |
| Pilih Marisa | 3,259 | 853 |

Penurunan itu melibatkan kos memori. Bacaan memori video Godot bagi bingkai menu Hana meningkat daripada 58,647,060 kepada 67,840,780 bait. Semasa bidikan Marisa, HUD dan arena menggunakan 854 draw call pada satu bingkai. HUD Hana mencatatkan 433 pada kedudukan berlainan. Ini bukan perbandingan beban kedua-dua hero pada keadaan yang serupa.

[Pengukuran masa](review/E13/metrics/cloud.log) menggunakan 8 bingkai pemanasan dan 20 bingkai sampel setiap paparan pada 1280 × 720, 3 thread llvmpipe dan had enjin 60 FPS. Skrip [profile.gd](tests/e13/profile.gd) mengukur masa sebenar antara isyarat selepas lukisan tanpa pilihan `--fixed-fps`. Pemacu Xvfb tidak boleh menukar V-Sync.

| Paparan | Purata ms/bingkai | FPS Cloud | Memori statik Godot, bait |
|---|---:|---:|---:|
| Menu Hana | 87.60 | 11.42 | 49,345,378 |
| Menu Marisa | 172.06 | 5.81 | 51,245,670 |
| Pilih Marisa | 174.78 | 5.72 | 53,577,756 |

Sampel singkat ini menggunakan renderer perisian CPU. Sasaran 30/60 FPS Android masih belum disahkan. Untuk mengulang, gunakan profil bersih berasingan dan sesi grafik aktif. Jalankan dari akar projek selepas import.

```sh
p=$(mktemp -d)
HOME="$p" XDG_DATA_HOME="$p/data" godot --resolution 1280x720 --audio-driver Dummy --script tests/e13/profile.gd
p=$(mktemp -d)
HOME="$p" XDG_DATA_HOME="$p/data" godot --resolution 1280x720 --audio-driver Dummy --fixed-fps 10 --script tests/e13/gallery.gd -- "$p/screens"
```

## APK debug

[Fail ARM64](release/E13/NEXUS-SAGA-E13-arm64-debug.apk) berukuran **42,425,348 bait**. [Manifes Android](review/E13/manifest.txt) mengesahkan `com.neoframestudio.nexussaga`, kod 113, versi 0.13.0-debug, API minimum 24 dan sasaran 36. CRC serta tandatangan APK v2 dan v3 lulus. [SHA-256](release/E13/SHA256SUMS) ialah `9d5d8406da2cadb93b4ce6c250ea4fe184bba63492e030fb98c10949c48cdee0`.

[ADB](review/E13/adb.txt) tidak mengesan peranti. Tiada emulator tersedia. Eksport melaporkan sambungan daemon ADB tidak aktif semasa penutupan. Pengesahan fail dan muatan data permainan berjaya. Pemasangan, pelancaran Android, bunyi dan prestasi pada peranti masih perlu diuji. [Panduan ujian](RUN_E13.md) merangkumi pemasangan serta arahan mengulang semakan.

**Checkpoint semakan founder.** Kerja berhenti pada E13. Reka bentuk Figma, prestasi telefon dan kelulusan visual masih terbuka.
