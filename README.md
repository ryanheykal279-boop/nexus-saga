# Nexus Saga E10 · Mobile UX

[Cara import E10 di Godot 4.7.2](BUKA_E10.md) · [SHA-256 ZIP](release/NEXUS_SAGA_E10_MOBILE_UX_FIXED.zip.sha256)

**Hana dan Marisa** berkongsi arena latihan E09. [Panduan bermain dan kawalan sentuh](MOBILE_UX.md) · [ZIP projek Godot 4.7.2](release/NEXUS_SAGA_E10_MOBILE_UX_FIXED.zip)

Buka `project.godot` dan tekan **F5**. Branch ini menyediakan projek sumber untuk ujian kawalan, kamera dan bidikan. Tiada APK disertakan.

![Pratonton bidikan Marisa](review/MobileUX/aim.png)

<details>
<summary>Rekod asal Fasa 002.3</summary>

# Nexus Saga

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

</details>
