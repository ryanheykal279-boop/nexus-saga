# NEXUS SAGA · E14 · Technical Foundation

**NEOFRAME STUDIO · Semakan founder** · Godot 4.7.2 · Android debug 114

[Muat turun APK ARM64](https://raw.githubusercontent.com/ryanheykal279-boop/nexus-saga/d29b25cb9c58149a16b1ce42b532802a0d163cfb/release/E14/NEXUS-SAGA-E14-arm64-debug.apk) · [Pemasangan](RUN_E14.md) · [Laporan E14](PHASE_E14_REPORT.md) · [Galeri Godot](review/E14/) · [Audit produksi](NEXUS_SAGA_PRODUCTION_READINESS.md)

E14 dipulihkan pada cabang phase-014-mobile-performance-foundation. APK disahkan dalam Cloud. Prestasi Android fizikal dan kestabilan letupan Mirror Feint masih memerlukan ujian.

| Checkpoint | Hasil |
|---|---|
| bc7110e | Pemulihan pertama selepas E13 9147989 |
| f985a0d | A · Profil rujukan |
| 32fa760 | B · Marisa, medan dan penggunaan semula |
| f8af02e | C · Kawalan dan kamera |
| bcef41e | D · Grafik |
| b7cd2f0 | E · Pek luar talian |
| 93cd7f1 | F · Diagnostik |
| 5cbc10a | G · Pemulihan bukti regresi dan audit |
| d29b25c | G · APK dan pengesahan data |
| [e14-arm64-debug](https://github.com/ryanheykal279-boop/nexus-saga/releases/tag/e14-arm64-debug) | Laporan akhir dan manifes |

## Arkib E13 · Rekod pada waktu keluaran

# Nexus Saga · E13 · NeoFrame

**Semakan founder.** Cabang `phase-013-neoframe-ui-system` berasaskan E12 `6f866ac0436cc118de12908e6f19d5ab4bdf21ad`. [Rujukan dilindungi](review/E13/protected-refs.txt) kekal. E14 belum dimulakan.

| Checkpoint | Hasil |
|---|---|
| `33a812f` | [Audit](design/E13/AUDIT.md), token, fon dan komponen asas |
| `ff082da` | Studio, logo, pemuatan, pentas 3D dan potret |
| `32de655` | Menu, lobi, mod dan persediaan |
| `bd4db57` | Pilihan hero, butiran, pasif, kemahiran dan kostum |
| `66dacdd` | HUD, jeda, keputusan dan navigasi kedua-dua arena |
| `ae9f013` | Profil, bahasa, grafik, audio dan simpanan setempat |
| `19c9ea8` | Ruang selamat, latar prarender, peralihan dan konfigurasi Android |
| Commit yang menambah [laporan E13](PHASE_E13_UI_REPORT.md) | Ujian, APK, 25 tangkapan, pemalam Figma setempat dan dokumentasi |

Godot 4.7.2 lulus 205 semakan daripada sumber dan 205 lagi daripada data APK menggunakan desktop. Combat 46/46, Arena 21/21 dan regresi E12 21/21. [APK debug](release/E13/NEXUS-SAGA-E13-arm64-debug.apk) bertandatangan ARM64, 42,425,348 bait. [SHA-256](release/E13/SHA256SUMS) · [Panduan](RUN_E13.md) · [Galeri](UI_SCREEN_INDEX.md) · [Isu terbuka](KNOWN_ISSUES_E13.md).

Akses Figma masih disekat oleh proksi. Tiada penulisan pada canvas. [Pemalam](design/E13/README.md) lulus simulasi tempatan sahaja. Emblem studio rasmi, padanan pemuatan dengan fail Education dan ujian Android fizikal belum disahkan.

---

## Arkib kemajuan

# Nexus Saga • E12

**Prototaip solo untuk semakan founder.** Godot 4.7.2 membuka [Pilih Hero](e12/select.tscn). Pemasangan, pelancaran dan prestasi Android masih perlu diuji pada peranti fizikal.

[APK ARM64](release/E12/NEXUS-SAGA-E12-arm64-debug.apk) · [Panduan](RUN_E12.md) · [Semakan APK](APK_E12_REPORT.md) · [Laporan E12](PHASE_E12_REPORT.md) · [Galeri](review/E12/README.md) · [Isu terbuka](KNOWN_ISSUES_E12.md)

Cabang kerja ialah `phase-012-premium-moba-visual-upgrade`. Titik kembali E11 ialah `b8fb2cdf8e30c8533641a243b15fef975a8e283a` pada `phase-011-e11-moba-experience`. [Rekod GitHub](review/E12/protected-refs.txt) menyenaraikan SHA bagi main, Hana, Marisa, E09, E10 dan E11. [Semakan integriti](review/E12/integrity.txt) merekodkan fail asal yang dibandingkan.

| Commit | Hasil |
|---|---|
| `0139175` | Permukaan arena 92 × 62 m, tiga lorong berturap, jambatan dan sungai |
| `16a3388` | Tumbuhan, sempadan, semak dan kem hutan |
| `9367ede` | Menara, kristal, minion dan raksasa dengan komponen yang boleh diganti |
| `1177141` | Kesan kemahiran Marisa, tanda topeng, bidikan dan simulasi pertempuran |
| `3ca8f19` | Ketibaan kedua-dua hero, kamera, kemusnahan teras dan keputusan |
| `bc2bbb0` | Pilih Hero, HUD, tiga bahasa, ujian dan 25 tangkapan Godot sebelum pengoptimuman klon |
| `556f9a9` | Penggabungan permukaan klon Mirror Feint, perbandingan sebelum dan selepas, serta ujian akhir terpilih |

### Pengesahan di Cloud

- Sebelum pengoptimuman klon, 189/189 semakan sumber E12 lulus. Lihat [pertempuran](review/E12/combat.log), [adegan](review/E12/verify.log) dan [penggantian aset](review/E12/replacements.log).
- Selepas perubahan [Mirror Feint](MIRROR_FEINT_E12.md), jumlah panggilan lukisan bagi bingkai dengan klon turun daripada 985 kepada 769. Masa bingkai pada pemapar perisian meningkat. [Ujian akhir terpilih](review/E12/final_smoke.log) lulus 21/21 daripada sumber. Set 189 semakan terdahulu tidak diulang sepenuhnya.
- [Tandatangan APK v2 dan v3](release/E12/verification.txt) sah. [Data APK pada Godot desktop](review/E12/packed.log) lulus 21/21 semakan yang sama. [26 tangkapan tambahan](review/E12/ui/) menunjukkan susun atur dua saiz tetingkap.
- [Ujian Android](KNOWN_ISSUES_E12.md) masih terbuka. Model persekitaran dan kesan bunyi sementara boleh diganti apabila founder menyediakan [aset studio](ASSET_REPLACEMENT_E12.md) serta rakaman suara.

## Arkib E11

**Sedia untuk semakan founder dan ujian Android fizikal.** Prototaip solo Godot 4.7.2 bermula di Pilih Hero. [APK ARM64](release/E11/NEXUS-SAGA-E11-arm64-debug.apk) · [Panduan](RUN_E11.md) · [Bukti ujian](PHASE_E11_REPORT.md) · [Isu terbuka](KNOWN_ISSUES_E11.md)

Branch kerja ialah `phase-011-e11-moba-experience`. Titik kembali E09 ialah `7975707201998b735447cb27e3ae8e5eabeae171` pada `phase-005-nexus-roster-integration`. Gunakan checkout berasingan pada commit tersebut untuk mengulang versi latihan.

| Commit | Hasil |
|---|---|
| `135673bba79199fe5dc02826711f7dad5054d2a6` | Bidikan, pembatalan, trajektori dan input |
| `3257267ffeaadfcec8fc93c636fc08db0a4ad730` | Peta, halangan dan kamera |
| `1f7ef86e6b6cb8dd0186583e5a011f81c4ec4396` | Jungle, tower, minion dan peraturan |
| `c09e97152542a9651ff68b043c5c0ed20c21a484` | Pilih Hero, spawn, HUD, kesan dan pengakhiran |
| `E11 tests, APK and documentation` | Laluan minion dibaiki, semakan aset semasa eksport, ujian, APK, dokumentasi dan manifest |

67 semakan E11 lulus daripada sumber dan sekali lagi menggunakan data APK pada desktop. Pemasangan, pelancaran, bunyi, kawalan jari dan prestasi telefon masih perlu diuji. Rakaman suara dan model akhir tower serta minion menunggu aset studio.
