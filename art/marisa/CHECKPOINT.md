# E08 · Marisa dan arena kemahiran

Cabang `phase-004-marisa`, asas E07 `476cdb30c7f1684fdf29a4df05cdf60653e6040f`. [Projek Godot](godot/E08/project.godot) · [Laporan](documentation/PHASE_E08_REPORT.md) · [Pemulihan](recovery/E08_RESTORE.md). Hash commit penerbitan dari akar klon boleh disemak melalui `git log -1 --format=%H -- art/marisa/godot/E08/project.godot`. Rekod terdahulu dikekalkan di bawah.

---

# E07 · Prototaip Marisa dalam Godot

Cabang `phase-004-marisa`, asas E06 `59fbc3ae1ea1c24975e221b9ae58c5d2bd1691f1`. [Projek E07](godot/E07/project.godot) · [Laporan](documentation/PHASE_E07_REPORT.md) · [ZIP dan checksum](recovery/E07_RESTORE.md). Hash commit penerbitan boleh dibaca dari akar klon dengan `git log -1 --format=%H -- art/marisa/godot/E07/project.godot`. Rekod di bawah ialah sejarah.

---

# E06 · MARISA_001
Cabang phase-004-marisa. Asas E05 d4c3da64083849353f08311421b4f20b8377e685. Fail models/MARISA_001_E06_rig_refined_v001.blend, 22,872,282 bait. SHA-256 `5976161bbe1f4cd195404f5096702f18d02e69bd5de08ee87511c6d38d692072`. Blender 4.3.2. Semak SHA256SUMS dan [panduan pemulihan](RECOVERY_INSTRUCTIONS.md). Di GitHub, rujuk recovery/E06_RESTORE.md dan recovery/Marisa_E06.zip.sha256 untuk semakan arkib. Rekod di bawah ialah sejarah.

---

# E05 · Rig humanoid v001

- Cabang phase-004-marisa daripada 3017ca1de132b3f3a9c4e67c9de902ccebc380e4. Dari akar klon, semak penerbitan melalui `git log -1 --format=%H -- art/marisa/models/MARISA_001_E05_rig_v001.blend` dan bandingkan dengan GitHub.
- models/MARISA_001_E05_rig_v001.blend, 22,463,245 bait. SHA-256 `9ee53b27619ac03a64c5b5417952910f459bb6387f771a7d241cedac0af82675`. Kekalkan semua versi terdahulu.
- Blender 4.3.2, Python Blender 3.13.5, NumPy 2.2.4, Cycles CPU maksimum empat bebenang setiap proses. Python sistem 3.12.14, NumPy 2.3.5 dan Pillow 13.0.0. Baki kuota tidak dipaparkan.
- Model, kod src/E05, ujian tests/*E05.py, imej dan audit review/E05, laporan documentation, rekod akar, manifest dan pemulihan. 236 mesh, 35 tulang, 16 bentuk utama, tiada Action atau sumber luar. Ujian 37 keadaan, 10 semakan badan dan 15 imej lulus. [Arahan](RECOVERY_INSTRUCTIONS.md) menerangkan pemulihan. Bukti ZIP di recovery/E05_RESTORE.md bersama SHA selepas pembungkusan.
- Topeng bahan, lengan rapat dan julat mata mempunyai had. Hentikan kerja pada semakan pengasas. Tiada kelulusan E06.

---

# D04 · MARISA_001 · Bahan v001

- Cabang phase-004-marisa, asas 9e93c00756ebb3eed1a771516cfb1c39673eb7fd. Dapatkan commit sebenar dengan `git log -1 --format=%H -- art/marisa/models/MARISA_001_D04_materials_v001.blend` dari akar repo dan semak GitHub.
- Model models/MARISA_001_D04_materials_v001.blend, 5,358,488 bait. SHA-256 `2edda2408dc5c082dfbba29d75cd716bd9381ea9b93340d02b9253d534974da3`. 28 bahan bebas fail luar, 9 kumpulan, 13 warna tepat, geometri 003R kekal dan 11 render lulus.
- Blender 4.3.2, Python Blender 3.13.5, NumPy 2.2.4, Cycles CPU empat bebenang. Python sistem 3.12.14, NumPy 2.3.5 dan Pillow 13.0.0 untuk semakan PNG.
- Fail baharu dalam models, review/D04, src/D04, tests/*D04.py, documentation dan recovery. Rekod akar dan manifest dikemas kini. Lihat [arahan pemulihan](RECOVERY_INSTRUCTIONS.md) dan recovery/D04_RESTORE.md pada GitHub untuk keputusan ujian selepas pembungkusan. SHA arkib direkodkan di luar ZIP.
- Baki kerja meliputi semakan pengasas terhadap rambut, emas dan keterbacaan jarak jauh. Kunci geometri, sumber dan model lama. Jangan mulakan E05.

---

# 003R · Geometri bersih

Cabang phase-004-marisa. Asas GitHub 6dcf4e9828f03a6a50d95cbe3a92dfdeedde3888. Blender 4.3.2 CPU. Model models/MARISA_001_D03R_clean.blend SHA-256 8a393322525b01a03def944cf4cf35caa8234aec0f5d16bb1eb8dcb0362980ed. Semua 11 PNG, ujian neutral dan daftar sentuhan berada di review/003R. Skrip src/003R dan tests/*003R.py. R01–R03 direkod di review/003R/STAGES.md. Bukti R04 dan hash arkib disimpan bersebelahan ZIP di recovery/ untuk mengelakkan rujukan hash kepada diri sendiri.

236 mesh. Tiada isu topologi dalaman dikesan. Sambungan bahu perlu semakan deformasi. Untuk pulih ikut RECOVERY_INSTRUCTIONS.md. Tunggu pengasas. Semak commit penerbitan dengan git log -1 --format=%H -- art/marisa/models/MARISA_001_D03R_clean.blend dari akar repo.

---

# CFinal · Fasa 002C · Tatapan dan kontur

- Cabang phase-004-marisa. Asas abfedd298b8147c418e751c6575d39b7c094179c. C00 6c7a601 sebelum suntingan, C01 c661652 model disahkan. Dapatkan commit akhir melalui git log -1 --format=%H --grep='Marisa 002C CFinal' dan sahkan dengan laporan penerbitan.
- Model models/MARISA_001_blockout_v002C.blend. SHA-256 386495f38057d69aed77c053a53a12daa9e29b495ee96b213aa422d8b4d9323d. Sumber src/002C, ujian tests/*002C.py, review/002C, laporan serta nota dalam documentation, rekod akar dan manifest. Hanya art/marisa diubah.
- Blender 4.3.2, Cycles CPU 4 bebenang, Python Blender 3.13.5, NumPy 2.2.4. Python sistem 3.12.14, NumPy 2.3.5, Pillow 13.0.0, SciPy 1.17.0 dan ReportLab 4.4.9. Tiada bacaan kuota. RM0.
- Hasil teknikal 6.50005H, 254,104 segi tiga dinilai, tiga sentuhan dijangka, sambungan badan kekal. Tiada perubahan indeks. Lapan render dan PDF lima halaman disemak. Tatapan, celak dan profil menunggu kelulusan. Tiada ujian deformasi atau permainan.
- Pulih melalui snapshots/Marisa_002_CFinal.zip dan .zip.sha256, jalankan sha256sum -c Marisa_002_CFinal.zip.sha256 dari snapshots dan ikut RECOVERY_INSTRUCTIONS.md. Log ujian bersih di sisi ZIP. ZIP tempatan tidak dimuat naik ke Git. Sahkan kandungan jauh melalui pembacaan semula commit.
- Tindakan seterusnya semakan pengasas sahaja. Rekod di bawah ialah sejarah.

---

# BFinal · Fasa 002B · Wajah dan topologi neutral

- **Cabang** phase-004-marisa. Asas jauh A02 829dd9fc983b84815396868b7a2ae71bd5433016. B00 0e585f0 sebelum geometri, B01 e25b11d titik ralat awal, B02 507a674 selepas buka semula dan B02F 06c600c untuk enam paparan. Kenal pasti commit akhir melalui git log --oneline --grep='Marisa 002B BFinal' dan banding dengan laporan jauh. Izin pengasas merangkumi penerbitan 002B sahaja.
- **Lokasi** art/marisa/models/MARISA_001_blockout_v002B.blend, src/002B, tests/*002B.py, review/002B, empat dokumen baharu di documentation, rekod akar dan SHA256SUMS. SHA-256 Blender 13847a83a01948e4b04c8ba6b882a0a5e11bed9488512fab36b85ec671129952. A02 asal kekal di models/002 dan Git. Fail rujukan asal tiada dalam pakej.
- **Hasil** Sambungan kepala, leher dan badan berterusan. Gelung mata serta bibir dan tanda pipi berasingan untuk semakan. 6.50005H, 250,496 segi tiga asas dan 254,104 dinilai. Ujian proses kedua, geometri neutral, tiga sentuhan dijangka, 13 PNG dan semakan PDF lima halaman selesai. Tiada kebergantungan luar. Semak laporan penuh di documentation/PHASE_002B_REPORT.md.
- **Peralatan** Blender 4.3.2, Cycles CPU 4 bebenang, Python Blender 3.13.5 dan NumPy 2.2.4. Python 3.12.14, NumPy 2.3.5, SciPy 1.17.0, Pillow 13.0.0, ReportLab 4.4.9. Godot 4.7.2 tidak digunakan. RM0, baki kuota tidak dipaparkan.
- **Pemulihan** Gunakan snapshots/Marisa_002_BFinal.zip dan .zip.sha256, jalankan sha256sum --check Marisa_002_BFinal.zip.sha256 dari snapshots, kemudian ikut RECOVERY_INSTRUCTIONS.md. Log ekstraksi dan ujian pascaarkib berada di sisi ZIP. ZIP tempatan dikecualikan daripada Git. Sahkan fail jauh secara berasingan.
- **Belum selesai** Pengasas perlu menilai tatapan, profil dan kesan bersegi halus pada hidung. Tiada pengesahan ekspresi, rig atau prestasi. Baca NEXT_TASK.md dan tunggu arahan. Semua rekod A02 di bawah ialah sejarah.

---

# A02 · Blok pertama Fasa 002 · Untuk pengasas

- Selesai — v001 boleh sunting, 11 render Blender dan PDF, audit geometri dan arahan pulih di art/marisa. C03 dikekalkan dalam 9d317fe, sebelum geometri cee61f0, model f3ad188 dan rekod kepala be96cc6. Cari commit A02 melalui git log pada cabang phase-004-marisa.
- Lokasi — models/002/MARISA_001_blockout_v001.blend, review/002/renders, review/002/MARISA_002_v001.pdf, review/002/geometry.json, sections.json, render_checks.txt, src/002, tests, rekod akar dan SHA256SUMS. Berbanding A01F, ditambah baki paparan, README semakan, PDF, log dan rekod semasa.
- Asas — main 92ba39b66e623dba11f2a40e06312b164f4f7694 sahaja. Hana 42b11caf10848201e0eaac033b44ad8738e96755. Semua perubahan terhad pada art/marisa. Cabang tempatan sahaja. RM0.
- Peralatan — Blender 4.3.2, Python terbina 3.13.5, NumPy terbina 2.2.4, Python berasingan 3.12.14, NumPy 2.3.5, SciPy 1.17.0, Pillow 13.0.0, ReportLab 4.4.9. Cycles CPU 4 bebenang. Godot 4.7.2 tidak disentuh.
- Ujian — buka semula model, 6.50017H, 265476 segi tiga asas, 338684 dinilai, 4 isipadu tertutup, 34 penanda muka terbuka. Tanpa kebergantungan luar. Lulus 11 PNG berbeza, dimensi dan bingkai, sisi tanda serta siluet bersambung. PDF 4 halaman disemak. A01 dibuka semula selepas pemulihan dan laporan sama bait demi bait.
- Keputusan — semak sebagai blok arca neutral dan muka sahaja. Lihat review/002/MANDAT.md untuk U01–U10. Enam pasangan sentuhan sengaja dalam KNOWN_ISSUES.md. Tiada model berambut atau berkostum. Ketinggian meter ialah skala kerja. Belum ada penerimaan seni atau kesesuaian runtime.
- Pulih — snapshots/Marisa_002_A02.zip dan .zip.sha256. Jalankan sha256sum --check Marisa_002_A02.zip.sha256, ikuti RECOVERY_INSTRUCTIONS.md dan semak log di sisi ZIP. Fail .blend SHA-256 10c4a27ccc7b3a5f492951e73258e1a9bdeac4603517cf65959803a584526084. Arkib mesti disalin keluar daripada mesin oleh pemilik untuk simpanan jangka panjang.
- Tindakan — henti dan tunggu semakan visual pengasas. Tiada kebenaran fasa lain atau penerbitan.
