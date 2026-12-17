# Nexus Saga · Integrasi roster E09

[Petunjuk permainan](RUN_NEXUS_SAGA.md) · [Integriti Hana](HANA_INTEGRITY_REPORT.md) · [Integrasi Marisa](MARISA_INTEGRATION_REPORT.md) · [Batasan](KNOWN_ISSUES_E09.md)

**Satu projek, dua pilihan, satu arena.** Pemain boleh memilih hero melalui papan kekunci atau sentuhan dan kembali ke menu dengan Tab. Persembahan Hana menggunakan model Harimau Malaya statik. Tiada rig animasi badan Hana tersedia untuk disahkan dalam sumber GitHub.

![Hero Select](review/E09/hero_select.png)

## Sumber dan pengasingan

Branch `phase-005-nexus-roster-integration` berasal daripada `phase-003-hana` pada `42b11caf10848201e0eaac033b44ad8738e96755`. Marisa diambil daripada `phase-004-marisa` pada `539faba71ce4a844de1037b2ee711b7239b08c26`. Komponen E08 dipindahkan secara terpilih tanpa menggabungkan sejarah branch. Courtyard, shader air dan shader cel asal sepadan dalam kedua-dua sumber.

Satu-satunya perubahan pada fail sedia ada ialah laluan scene F5 dalam `project.godot`. Pemilih berada dalam `roster/select.tscn`. Kedua-dua scene permainan memuatkan `game/arena/training.tscn`. Pilihan baharu menggantikan scene terdahulu bersama input, HUD, keadaan perlawanan dan kesan sementara. Pengawal asal Hana kekal. Marisa menggunakan adapter berasingan di `roster/marisa` dan fail E08 di `prototype/marisa`.

## Keputusan yang boleh diulang

| Semakan | Hasil |
|---|---|
| Pertempuran asal | [46/46](review/E09/base-combat) |
| Arena asal | [21/21](review/E09/base-arena) |
| Peraturan E08 | [391 semakan, 40 kes](review/E09/base_rules_E08.json) |
| Integrasi rujukan E08 | [14,607 semakan, 120 kombinasi](review/E09/base_arena_E08.json) |
| Pemilihan dan permainan dalam arena bersama | [105 semakan tanpa kegagalan](review/E09/roster.log.txt) |
| Integriti Hana | 500/500 hash sama. Rig dan klip Hana tiada pada sumber |
| Semakan visual | 13 PNG pada 1280 × 720. Tiada T-pose Marisa, tekstur utama hilang atau clipping kritikal kelihatan |

Ujian meliputi pemilihan Hana → Marisa → Hana, input kayu ria dan papan kekunci, kamera, lantai, serangan, kawalan status, HP kristal, menang, kematian dan hidup semula. Ujian objektif meletakkan Marisa dalam jarak serangan dan menetapkan bidikan melalui input sentuhan. Nombor 14,607 merujuk kepada scene regresi E08. Ujian 105 semakan memeriksa fungsi dalam arena bersama.

## Fail dan pemulihan

- [Perubahan Git](CHANGED_FILES_E09.txt) dan [manifes projek boleh main](SHA256SUMS).
- [Hana di arena](review/E09/hana_arena.png) · [Marisa di arena](review/E09/marisa_arena.png) · [Horn of Catastrophe](review/E09/marisa_ultimate.png).
- ZIP membawa projek Godot, sumber masa jalan, ujian, bukti dan panduan. Cache, sejarah Git dan sumber pembangunan yang tidak diperlukan untuk bermain kekal di luar ZIP. Semua fail sejarah asal kekal di branch sumber.
- Semak fail `release/NEXUS_SAGA_E09_ROSTER_INTEGRATION.zip.sha256` dari folder release dalam klon. Selepas ekstraksi, `SHA256SUMS` meliputi setiap fail dalam ZIP kecuali manifes itu sendiri. Fungsi F5 tidak memerlukan Python.
