# Nexus Saga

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
