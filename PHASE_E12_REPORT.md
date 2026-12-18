# E12 · Naik taraf visual MOBA Nexus Saga

**Prototaip solo sedia untuk semakan founder di Cloud.** Dalam Godot 4.7.2, pemain boleh memilih Hana atau Marisa, bertarung di tiga lorong, memusnahkan teras dan memulakan perlawanan baharu. **Tiada ujian pada telefon Android fizikal.**

[APK debug ARM64](release/E12/NEXUS-SAGA-E12-arm64-debug.apk) · [Cara bermain dan menguji](RUN_E12.md) · [Semakan APK](APK_E12_REPORT.md) · [Galeri](review/E12/README.md) · [Mirror Feint](MIRROR_FEINT_E12.md) · [Batasan](KNOWN_ISSUES_E12.md) · [Sejarah](PROGRESS.md)

| Status | Bukti dan had pengesahan |
|---|---|
| Siap dan disahkan di Cloud | Selepas perubahan klon, 21/21 semakan akhir lulus daripada [sumber](review/E12/final_smoke.log) dan 21/21 menggunakan [data APK](review/E12/packed.log) dalam Godot desktop. [189/189 semakan terdahulu](#ujian-sebelum-pengoptimuman-klon) merujuk kepada versi sebelum perubahan itu. |
| Visual desktop sahaja | [25 tangkapan asal](review/E12/README.md) menunjukkan antara muka, arena, kemahiran dan kemenangan. Untuk klon terkini, bandingkan [sebelum](review/E12/mirror/before/clone.png) dan [selepas](review/E12/mirror/after/clone.png). |
| Belum diuji pada peranti | [ADB tidak menemui telefon](review/E12/adb.txt). Pemasangan, pelancaran, sentuhan sebenar, audio dan prestasi belum disahkan pada Android. |
| Risiko utama | Bilangan panggilan lukisan Mirror Feint turun 21.9%. Masa bingkai dan memori grafik yang dilaporkan meningkat dalam sampel Cloud. Label status boleh bertindih semasa pertempuran. |
| Aset sementara | Gerakan Hana, geometri arena dan kesan bunyi tanpa pertuturan masih digunakan. Founder perlu membekalkan [rakaman suara dan aset studio](#aset-yang-diperlukan-daripada-founder) untuk menggantikannya. |

[![Tiga lorong, sungai dan dua pangkalan](review/E12/visual/map.png)](review/E12/visual/map.png)

## Ciri siap dalam prototaip

| Bahagian | Hasil yang boleh diperiksa |
|---|---|
| Pilih Hero | [Hana dalam BM](review/E12/visual/select.png), [Marisa dalam bahasa Jepun](review/E12/visual/select_ja.png) dan [panduan kawalan dalam bahasa Inggeris](review/E12/visual/controls_en.png). Kad memaparkan model 3D sedia ada. Pilihan bahasa kekal sepanjang sesi. |
| Arena | Kawasan permainan 92 × 62 m dengan tiga lorong berturap, jambatan, sungai cetek beralun, dua pulau, laluan hutan, 20 halangan dan 12 semak. Permukaan yang sama memandu kedudukan unit dan pengiraan titik bidikan. |
| Hutan | Enam kem termasuk Wisp, Elite dan [Penjaga Relik](review/E12/visual/guardian.png). Amaran serangan memberi masa 0.62 saat untuk mengelak. Penjaga memberi bonus kerosakan 35% selama 40 saat. |
| Menara dan minion | [Menara](review/E12/visual/tower.png) mempunyai kristal bergerak, pancaran, retakan dan amaran jarak. Setiap [gelombang](review/E12/visual/wave.png) membawa 24 minion dalam enam formasi. Pendekar, penembak dan unit pengepung mempunyai siluet dan gerakan tersendiri. Serangan pertama menara dan minion mempunyai persediaan 0.18 saat. |
| Kamera dan HUD | Kamera ortografik mengekori hero pada saiz 14–29 dan meluaskan pandangan ketika membidik. Peta mini, HP, mana, masa pulih, amaran, nombor kerosakan dan status sasaran dipaparkan. Seret untuk melihat jarak, arah dan tapak kesan. Warna serta teks membezakan sasaran sah, tersasar, terhalang dan dibatalkan. |
| Kemunculan | [Hana](review/E12/visual/hana_spawn.png) turun bersama cahaya biru. [Marisa](review/E12/visual/marisa_spawn.png) dikelilingi kad dan cahaya ungu keemasan. Hero dilindungi selama 1.6 saat. Animasi diulang apabila hero hidup semula selepas 6 saat. |
| Pengakhiran | [Retakan](review/E12/visual/damage.png) bertambah apabila HP berkurang. Pada 0 HP, simulasi berhenti sekali sahaja. Kamera beralih ke teras, diikuti kilatan dan [42 serpihan](review/E12/visual/shatter.png). [Panel keputusan](review/E12/visual/victory.png) dibuka selepas 1.85 saat dengan pilihan ulang main atau kembali ke menu. |

### Hero dan kemahiran

Hana mengekalkan Denyut, Langkah dan Pulih. Langkah berhenti sebelum halangan, manakala Pulih memerlukan HP di bawah maksimum. Marisa menggunakan statistik asas kemahiran daripada [kit E08](prototype/marisa/kit.gd) bersama peraturan perlawanan E12.

| Marisa | Pelaksanaan dalam perlawanan |
|---|---|
| [Deception Mark](review/E12/visual/marks.png) | Satu topeng menandakan sasaran. Dua topeng memperlahankan unit bergerak sebanyak 15%. Tiga topeng meningkatkan kesan perlahan kepada 30% dan memberi *True Sight* selama 2 saat. Tiga topeng memberi bonus kerosakan 15% selagi tanda aktif. Tempoh tanda diperbaharui kepada 4 saat apabila tanda ditambah. |
| [Q · Hidden Trap](review/E12/visual/trap.png) | Sehingga dua mahkota aktif selama 10 saat setiap satu. Mahkota mengesan unit, termasuk sasaran tersembunyi, lalu meletup sekali. Kesan pada unit bergerak merangkumi pening 1.2 saat, perlahan 40% selama 2 saat dan satu tanda. |
| [E · Splitting Dynamite](review/E12/visual/dynamite.png) | Tiga kad berpisah sepanjang arka dan berkongsi satu [letupan](review/E12/visual/impact.png) pada titik yang dibidik. Tiada helaian rujukan berasingan untuk kemahiran ini dalam lima helaian yang tersedia. Tafsiran visual berpandukan kit dan pelaksanaan terdahulu. |
| [F · Mirror Feint](review/E12/mirror/after/clone.png) | Marisa meluru selama 0.2 saat dan meninggalkan klon dengan 25% HP maksimum. Klon mengumpan musuh dan meletup selepas 4 saat atau apabila dimusnahkan. Letupan memperlahankan musuh dan mengikat unit yang sudah mempunyai sekurang-kurangnya dua tanda selama 0.6 saat. |
| [R · Horn of Catastrophe](review/E12/visual/horn_detail.png) | Dua tulisan HONK mengiringi kemunculan Fat Clown. Hentaman selepas 0.55 saat meliputi jejari 5.5 m, memberi dua tanda dan mengangkat serta memeningkan unit bergerak selama 1.5 saat. [Zon Carnival](review/E12/visual/carnival.png) memperlahankan gerakan sebanyak 40% dan kadar serangan sebanyak 30% selama unit berada dalam zon 4 saat itu. |

## Pengesahan di Cloud sahaja

### Ujian akhir selepas pengoptimuman klon

[Ujian terpilih](tests/e12/final_smoke.gd) merekodkan [21/21 lulus daripada sumber](review/E12/final_smoke.log). Ujian bermula di Pilih Hero, menggunakan sentuhan simulasi untuk menggerakkan Marisa, membatalkan bidikan dan mencetuskan Q, E, F serta R. Ujian juga memeriksa tanda, klon, Fat Clown, zon Carnival, pecahan teras, kemenangan, ulang main dan pemuatan Hana dengan tiga kemahiran asal. Skrip menetapkan sasaran dan memberi kerosakan terus pada teras untuk mencetuskan penamat.

### Mirror Feint sebelum dan selepas

[Kod klon](e12/fx/echo_mesh.gd) menggabungkan permukaan serasi pada salinan Marisa yang lut sinar. Model hero asal kekal dengan 245 permukaan. Klon menggunakan 29 permukaan, rangka animasi sendiri serta bilangan bucu dan indeks yang sama dengan hero. Semakan mengesahkan klon muncul di tempat asal dengan 300 HP dan meletup apabila dimusnahkan.

| Sampel Godot 1280 × 720 | [Sebelum](review/E12/mirror/before/profile.log) | [Selepas](review/E12/mirror/after/profile.log) |
|---|---:|---:|
| Panggilan lukisan tanpa klon | 739 | 739 |
| Panggilan lukisan dengan klon | 985 | 769 |
| Primitif dengan klon | 434 675 | 434 675 |
| Purata masa bingkai dengan klon | 336.31 ms | 357.52 ms |
| Memori video yang dilaporkan dengan klon | 66 211 805 bait | 70 322 501 bait |

Dalam [perbandingan terkawal](MIRROR_FEINT_E12.md), 216 panggilan lukisan dapat dijimatkan bagi setiap bingkai dengan klon. Pemapar perisian Mesa llvmpipe mengambil masa lebih lama dalam sampel 20 bingkai selepas perubahan. Sampel ini tidak membuktikan peningkatan FPS dan tiada ukuran daripada GPU telefon.

### Ujian sebelum pengoptimuman klon

Rekod di bawah meliputi **189 semakan E12 daripada sumber** serta ujian regresi dan integriti berasingan. Set penuh ini tidak diulang selepas perubahan klon.

| Ujian | Keputusan |
|---|---|
| [Pertempuran E12](review/E12/combat.log) | 108/108. Bidikan, pembatalan, halangan, unit, kem, tanda, klon, zon, pengiraan kerosakan dan laluan kemenangan. |
| [Integrasi adegan E12](review/E12/verify.log) | 69/69. Kedua-dua hero, tiga bahasa, input sentuh simulasi serentak, tetikus, papan kekunci, kamera, kematian, kemenangan, kekalahan dan ulang main. Ralat maksimum unjuran pergi balik bagi sampel permukaan ialah kira-kira 0.000248 m. |
| [Penggantian aset E12](review/E12/replacements.log) | 12/12. Bahagian menara, penanda, bahan pasukan, adegan raksasa penuh, komponen minion dan penggunaan semula unit. |
| Regresi | [E11](review/E12/e11.log) 67/67 dan [E09](review/E12/legacy.log) 105/105. [Peraturan E08](review/E12/rules_E08.json) 391 semakan dan [arena E08](review/E12/arena_E08.json) 14,607 semakan tanpa ralat. |
| [Integriti](review/E12/integrity.txt) | 673/673 fail sepadan bait demi bait dengan objek Git rujukan masing-masing, termasuk 14 fail pelakon E12. Manifes Hana 500/500 dan asas 41/41 lulus. Fail GLB, kit dan senarai suara Marisa sepadan dengan rujukan E08. |

### Pembetulan semasa ujian

1. [Larian pertama](review/E12/combat_first.log) merekodkan 5 kegagalan dalam 48 semakan. Ujian lama menjangkakan serangan serta-merta. Semakan baharu menguji amaran, persediaan selama 0.18 saat, masa hentaman dan selang serangan seterusnya secara berasingan.
2. [Larian sebelum pembetulan](review/E12/combat_before_fix.log) merekodkan 5 kegagalan dalam 103 semakan serta cubaan membaca senarai peristiwa kosong. Pengiraan bonus kini menggunakan `90 × 115 / 100` sebelum pembundaran kepada 104. Toleransi titik akhir 0.0001 m mengelakkan kelewatan satu bingkai apabila baki jarak peluru terlalu kecil akibat ketepatan nombor perpuluhan. [Larian akhir](review/E12/combat.log) lulus.
3. Skrin kemenangan kini menggunakan ikon mahkota yang sah. Bar HP atas kepala disembunyikan semasa hero turun. Nama kemahiran dilukis di atas penunjuk seretan. Notis mod terdahulu tidak lagi menutup maklum balas pembatalan apabila sentuhan terputus.

### Semakan visual desktop

[Galeri asal](review/E12/README.md) mengandungi 22 tangkapan perlawanan dan 3 paparan menu sebelum pengoptimuman klon. Skrip mengawal kedudukan hero, masa dan kerosakan pada teras untuk mengulangi keadaan yang sama. [Log asal](review/E12/visual.log) menyimpan bacaan 718 panggilan lukisan semasa pertembungan minion dan 985 ketika klon aktif di lokasi lain.

Semakan tambahan dalam tetingkap 960 × 540 dan 1600 × 720 meliputi kawalan, bahasa, bidikan, pembatalan sentuhan dan keputusan. Kad hero, arahan dan butang keputusan kelihatan dalam ruang skrin. Label status minion boleh muncul terlalu dekat dengan hero. Kedua-dua fon Noto mengandungi semua aksara dalam [teks antara muka](e12/ui/locale.gd). [Lesen fon](e12/ui/OFL.txt) disertakan.

### APK debug ARM64

[APK akhir](release/E12/NEXUS-SAGA-E12-arm64-debug.apk) bersaiz 41 475 168 bait. [Manifest](review/E12/manifest.txt) merekodkan `com.neoframestudio.nexussaga`, versi `0.12.0-debug`, kod 112, API minimum 24 dan sasaran 36. [Semakan eksport](release/E12/verification.txt) mengesahkan tandatangan v2 dan v3 serta ujian asas Combat 46/46 dan Arena 21/21.

[Pemeriksa APK](tools/verify_e12.py) menyemak kandungan arkib, mengekstrak data permainan dan menjalankan 21 semakan terpilih yang sama dalam Godot desktop. [Log data APK](review/E12/packed.log) menunjukkan semua semakan lulus. Rujuk [SHA-256](release/E12/SHA256SUMS) dan [laporan APK](APK_E12_REPORT.md) untuk pengesahan fail.

## Belum diuji pada peranti fizikal

[Semakan ADB dan emulator](review/E12/adb.txt) mendapati tiada peranti tersedia. Pemasangan, pelancaran, bunyi, gerak isyarat, paparan bertakuk dan prestasi perlawanan panjang belum disahkan pada telefon. [Senarai ujian fizikal](KNOWN_ISSUES_E12.md) menerangkan semakan yang masih diperlukan.

## Risiko yang masih terbuka

- **Grafik.** Hana mengekalkan LOD automatik. Pokok sempadan kurang terperinci dan tumbuhan dikumpulkan mengikut kawasan. Unit serta kesan sementara digunakan semula. Beban klon, zarah dan gelombang minion yang bertindih pada telefon masih belum diketahui.
- **Kebolehbacaan.** Pada paparan kecil, penunjuk seretan E boleh melintasi nama F. Label “Perlahan” untuk minion yang berada dekat dengan Marisa boleh kelihatan seolah-olah merujuk kepada hero.
- **Imbangan.** Dalam [simulasi](review/E12/combat.log), Marisa menang dalam 34.70 saat kerana teras boleh diserang terus. Mod solo menggunakan tentera automatik tanpa hero lawan. Ujian *True Sight* menggunakan sasaran tersembunyi yang ditetapkan oleh skrip.

## Aset sementara

Model tempur Hana kekal statik dengan kedudukan dan putaran yang dikawal melalui kod. Marisa menggunakan rangka dan klip E08. Menara, teras, minion, raksasa, tumbuhan serta objek kemahiran termasuk Fat Clown menggunakan geometri yang dibina melalui kod. [Kesan bunyi sementara](e12/match.gd) menggunakan `zone` untuk ketibaan Hana, `mark` untuk Marisa dan `horn` untuk kemenangan. Tiada suara sintetik atau imej janaan AI digunakan.

## Aset yang diperlukan daripada founder

| Keperluan | Tempat digunakan |
|---|---|
| Rakaman kemunculan dan kemenangan yang diluluskan untuk setiap hero | Slot `spawn_voice` dan `win_voice` dalam [adegan Hana](e12/hana.tscn) serta [adegan Marisa](e12/marisa.tscn) masih kosong. [Senarai suara Marisa E08](prototype/marisa/voice.json) turut menyenaraikan 11 ID peristiwa tanpa rakaman. |
| Model dan animasi studio bagi bahagian yang mahu diganti | Utamakan komponen yang dipilih daripada [galeri](review/E12/README.md). [Panduan penggantian aset](ASSET_REPLACEMENT_E12.md) menerangkan model menara, teras, minion, raksasa dan hiasan hutan. |

## Rekod kerja

Kerja E12 berada di `phase-012-premium-moba-visual-upgrade` dengan titik kembali E11 `b8fb2cdf8e30c8533641a243b15fef975a8e283a`. [Rekod kemajuan](PROGRESS.md) membezakan galeri asal `bc2bbb0` daripada perubahan klon `556f9a9`. Cabang terdahulu dikekalkan. Tiada GitHub Actions, Git LFS atau `force push` digunakan. Kos tambahan ialah RM0.
