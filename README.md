# NEXUS SAGA · E14 · Technical Foundation

**NEOFRAME STUDIO · Semakan founder** · Godot 4.7.2 · Android debug 114

[Muat turun APK ARM64](https://raw.githubusercontent.com/ryanheykal279-boop/nexus-saga/d29b25cb9c58149a16b1ce42b532802a0d163cfb/release/E14/NEXUS-SAGA-E14-arm64-debug.apk) · [Pemasangan](RUN_E14.md) · [Laporan E14](PHASE_E14_REPORT.md) · [Galeri Godot](review/E14/) · [Audit produksi](NEXUS_SAGA_PRODUCTION_READINESS.md)

E14 dipulihkan pada cabang phase-014-mobile-performance-foundation. APK disahkan dalam Cloud. Prestasi Android fizikal dan kestabilan letupan Mirror Feint masih memerlukan ujian.

## Arkib E13 · Rekod pada waktu keluaran

# Nexus Saga

**NEOFRAME STUDIO · E13 · Godot 4.7.2 · Android ARM64**

Pilih Hana atau Marisa dan pertahankan kristal Azure dalam perlawanan solo tiga lorong. Buka `project.godot` dan tekan **F5** untuk bermula di skrin NeoFrame.

[Muat turun APK debug](release/E13/NEXUS-SAGA-E13-arm64-debug.apk) · [Pemasangan dan kawalan](RUN_E13.md) · [20 skrin Godot](UI_SCREEN_INDEX.md) · [Laporan E13](PHASE_E13_UI_REPORT.md) · [Batasan](KNOWN_ISSUES_E13.md)

[![Menu Marisa dalam Godot](review/E13/visual/marisa_main.png)](UI_SCREEN_INDEX.md)

Binaan untuk semakan founder. Ujian dijalankan dalam Cloud. Pemasangan dan prestasi telefon masih belum diuji. Fail Figma rasmi belum disunting. [Pemalam pembangunan](design/E13/README.md) dan [pemetaan UI](FIGMA_TO_GODOT_MAPPING.md) tersedia untuk semakan.

## Arkib E12

Arahan di bahagian ini untuk checkpoint E12. Gunakan [panduan E13](RUN_E13.md) bagi E13.

**NEOFRAME STUDIO · E12 · Godot 4.7.2 · Android ARM64**

Pilih Hana atau Marisa, mara bersama minion melalui tiga lorong dan musnahkan kristal merah sambil mempertahankan kristal biru. E12 ialah prototaip solo luar talian.

[Muat turun APK debug ARM64](release/E12/NEXUS-SAGA-E12-arm64-debug.apk) · [SHA-256](release/E12/SHA256SUMS) · [Pemasangan dan kawalan](RUN_E12.md) · [Semakan APK](APK_E12_REPORT.md)

**Ujian setakat ini dijalankan di Cloud sahaja.** [Ujian akhir](review/E12/final_smoke.log) di Godot desktop meliputi kedua-dua hero, kemahiran Marisa, kemusnahan teras dan ulang main. Pemasangan, sentuhan sebenar, bunyi dan prestasi pada telefon Android belum diuji.

[Laporan E12](PHASE_E12_REPORT.md) · [Galeri Godot](review/E12/README.md) · [Mirror Feint sebelum dan selepas](MIRROR_FEINT_E12.md) · [Risiko dan ujian telefon](KNOWN_ISSUES_E12.md) · [Ganti aset](ASSET_REPLACEMENT_E12.md) · [Kemajuan](PROGRESS.md)

![Marisa membidik Splitting Dynamite di sungai](review/E12/visual/drag.png)

## Mula di desktop

Buka `project.godot` dalam Godot 4.7.2 dan tekan **F5**. Pilih **1** untuk Hana atau **2** untuk Marisa, kemudian tekan **Enter**. **H** membuka panduan kawalan. **L** menukar BM, Inggeris dan Jepun.

Gunakan **WASD** untuk bergerak dan tahan **Space** untuk menyerang. Tahan **Q**, **E** atau **F**, gerakkan kursor untuk membidik dan lepaskan untuk menggunakan kemahiran. Marisa juga mempunyai **R**. Tekan **Esc** untuk batal, **T** untuk bertukar antara AUTO dan MANUAL atau **Tab** untuk kembali ke Pilih Hero.

## Mula di Android

Semak [SHA-256 APK](release/E12/SHA256SUMS) dan ikuti [panduan pemasangan](RUN_E12.md). Dalam mod landskap, ketik kad hero dan butang emas. Seret kayu ria kiri untuk bergerak. Tahan butang **Serang** atau seret ikon kemahiran dan lepas untuk menggunakannya. Untuk batal, lepaskan di luar bulatan merah.

## Arkib E11

Pautan di bawah merujuk kepada binaan terdahulu. Gunakan [arahan E13](RUN_E13.md) untuk cabang semasa.

**NEOFRAME STUDIO · E11 · Godot 4.7.2 · Android ARM64**

Pilih Hana atau Marisa dan serang base Crimson dalam prototaip solo tiga lane.

[APK Android debug](release/E11/NEXUS-SAGA-E11-arm64-debug.apk) · [Pemasangan dan kawalan](RUN_E11.md) · [Laporan E11](PHASE_E11_REPORT.md) · [Batasan](KNOWN_ISSUES_E11.md)

![Marisa membidik Splitting Dynamite](review/E11/marisa.png)

## Arkib Fasa 002.3

Arahan lama di bawah menerangkan arena latihan. F5 pada branch E11 membuka Pilih Hero.

**NEOFRAME STUDIO · Fasa 002.3 · Godot 4.7.2 · Android ARM64**

Versi 0.2.3 ialah binaan baharu berdasarkan spesifikasi founder. Kod dan aset latihan dihasilkan dalam fasa ini. Fail asal dan laporan penuh Fasa 002 tidak tersedia dalam workspace semasa.

Sasaran reka bentuk ialah MOBA 3D isometrik 5v5 yang menyatukan ALTERRA SAGA, TERRA SAGA dan NIHILUS SAGA. Reka bentuk jangka panjang merangkumi 50 hero dan perlawanan 20–30 minit. Binaan semasa menyediakan satu arena latihan luar talian, satu profil hero ujian, satu penjaga automatik dan dua pangkalan. Musnahkan kristal merah untuk menang. Pangkalan biru perlu dipertahankan.

## Bermain

Buka `project.godot` dalam Godot 4.7.2 dan tekan F5. Pada Android, pasang APK debug ARM64 pada peranti yang sesuai dan gunakan orientasi landskap.

| Tindakan | Android | Desktop |
| --- | --- | --- |
| Bergerak | Seret kayu ria kiri | W A S D |
| Serangan asas | Tahan butang emas | Space |
| Denyut kawasan | Butang 1 | Q |
| Pecut mengikut arah semasa | Butang 2 | E |
| Pulihkan nyawa | Butang 3 | F |
| Tukar BM, EN atau Jepun | Butang bahasa kanan atas | L |
| Jeda | Butang jeda | P atau Esc |
| Main semula selepas tamat | Butang tengah | R |

Serangan asas memilih musuh terdekat dalam jarak. Penjaga mengejar pemain berhampiran atau bergerak ke pangkalan biru. Hero dan penjaga hidup semula selepas empat saat. Hanya pemusnahan pangkalan menamatkan pusingan.

## Ujian

Jalankan dari akar repositori. Import pertama menyediakan cache kelas GDScript dan fail GLB.

```bash
godot --headless --editor --import
godot --headless --script tests/combat.gd
godot --headless --script tests/arena.gd
```

[Dokumentasi teknikal Fasa 002.3](docs/fasa-0023.md) menerangkan sumber Blender, kontrak Fusion Fortitude, ujian dan binaan Android. [Panduan migrasi](docs/migrasi-github.md) ialah rekod Fasa 002.1.

![Arena latihan dalam Godot 4.7.2](docs/arena-bm.png)
