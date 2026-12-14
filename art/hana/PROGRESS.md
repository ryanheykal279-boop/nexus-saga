# NEXUS SAGA · Hana · Fasa 003.3

**14 Disember 2026 · Pemulihan selesai · Menunggu semakan artistik founder**

[Laporan, audit dan pautan model](experiments/0033/README.md) · [Perbandingan A/B/C](experiments/0033/review/overview.jpg) · [Manifest](SHA256SUMS)

- Cabang `phase-003-hana` mengekalkan baseline `b1adc9e`. A `c01660a`, B `3e9226a` dan C `0f2f827` mengandungi enam model eksperimen dan 45 PNG termasuk kawalan.
- Pemulihan `e976995` menyimpan enam helaian perbandingan, skrip, log dan tiga arkib draf. Kesemua 13 fail Blender boleh dibuka semula. Lima ilustrasi founder hanya tersedia dalam mesej.
- Fasa 003.2 diterima secara teknikal. Gaya akhir belum dipilih. Tiada eksperimen diulang atau pembangunan lanjut dimulakan.

---

## Arkib · Hana — Sincerity · Fasa 003.2

**14 Disember 2026 · NEOFRAME STUDIO · HANA_001 · ALTERRA SAGA**

## Founder Approval Checkpoint · Menunggu keputusan visual

**[Galeri, perbandingan A1 dan laporan audit](review/refined/README.md)** · [Ekspresi statik](review/refined/expressions.jpg) · [Manifest SHA-256](SHA256SUMS)

| Varian | Fail Blender boleh disunting | Showcase | Perbandingan potret | Audit |
|---|---|---|---|---|
| Mekanik | [mechanic.blend](models/refined/mechanic.blend) | [Buka](review/refined/mechanic-showcase.png) | [A1 dan 003.2](review/refined/mechanic-compare-portrait.jpg) | [JSON](review/refined/mechanic.json) |
| Bertopeng | [masked.blend](models/refined/masked.blend) | [Buka](review/refined/masked-showcase.png) | [A1 dan 003.2](review/refined/masked-compare-portrait.jpg) | [JSON](review/refined/masked.json) |

- `9df7991` ialah baseline Fasa 003.1. Kedua-dua fail asal dalam `models/` serta semua render A1 kekal sepadan dengan Git. Cabang pembangunan kekal `phase-003-hana`.
- `1e99772` mengasingkan laluan simpan dan memperhalusi bahan. `e5fcf96` menyimpan perubahan wajah, rambut, anggota, pakaian dan hud. `3c6537b` menyimpan master refined pertama serta audit awal.
- `ba922d4` menyimpan pembetulan terakhir pada lipatan, kelim dan sanggul. Tiada bucu terasing, tepi dikongsi lebih dua muka, segi tiga di bawah ambang atau persilangan segi tiga tanpa bucu bersama dalam komponen bersambung dikesan. Audit muka mekanik lulus untuk 51 keadaan berasingan. Kedua-dua fail dibuka semula daripada klon GitHub.
- `d28538e` menyimpan 28 PNG Cycles, tujuh helaian perbandingan dan ekspresi, skrip serta petikan log. Semua PNG sudah tersedia semasa sesi disambung. Tiada pemodelan atau render diulang untuk menutup checkpoint.
- **Had semasa** termasuk sentuhan antara lapisan dan geometri master yang tinggi, dengan 179,224 segi tiga untuk mekanik dan 137,344 untuk bertopeng. Ketepatan wajah dan kostum masih memerlukan pengesahan founder. Tiada kerja selepas semakan visual dimulakan.

## Arkib · Pemulihan Fasa 003

Status pada checkpoint 728a892 ialah semakan visual oleh founder. Sumber pemodelan prosedur dan bukti render ditemui dalam workspace asal. Checkpoint ini mengarkibkan fail sedia ada. Tiada skrip Blender dijalankan semasa pemulihan.

## Fasa 003.1 · Fail Blender boleh disunting

Pada 14 Disember 2026, kedua-dua adegan disimpan daripada sembilan skrip checkpoint `728a892`. Perubahan pada `studio.py` menambah pilihan `--save-only`, penciptaan direktori model dan pembingkaian viewport editor. Lapan modul pembinaan dan material kekal sepadan dengan checkpoint. Binaan menggunakan Blender 4.3.2 dengan `--height 960 --samples 3` seperti A1.

| Metrik | [Mechanic](models/mechanic.blend) | [Masked](models/masked.blend) |
| --- | ---: | ---: |
| Saiz dalam bait | 1,752,484 | 1,043,400 |
| Objek termasuk satu kamera | 245 | 308 |
| Objek mesh | 148 | 138 |
| Objek lengkung | 96 | 169 |
| Bucu mesh asas | 64,115 | 37,920 |
| Segi tiga mesh asas | 110,808 | 67,190 |
| Bucu selepas modifier dan penukaran lengkung | 92,472 | 71,185 |
| Segi tiga selepas modifier dan penukaran lengkung | 167,332 | 131,116 |
| Material digunakan | 61 | 50 |
| Shape keys wajah termasuk Basis | 6 | 0 |
| Tepi sempadan | 15,892 | 10,262 |

Setiap fail dibuka semula dalam proses Blender berasingan dengan autoexec dimatikan. Semua koordinat geometri dan shape keys bernilai terhingga. Tiada objek geometri kosong, indeks material rosak atau pautan perpustakaan luaran. Pada mekanik, `Hana • expression contours` mengandungi Basis, Focused, Determined, Calm, Blink dan Mouth. Hanya satu render hadapan setiap fail dibuka semula untuk perbandingan. Kedua-duanya sepadan dengan A1 pada kesemua 589,440 piksel RGBA setiap imej (614 × 960). Sudut lain dan deformasi belum diuji semula.

**Penemuan audit geometri.** Setiap varian mempunyai dua bucu terasing, satu bagi setiap tangan atau sarung tangan. Pada setiap varian, dua tepi pada `Mantle • torn fall.001` dikongsi lebih daripada dua muka. Mekanik turut mempunyai 198 segi tiga berkeluasan kurang daripada 10⁻⁸ unit Blender persegi pada kontur ekspresi. Tepi sempadan termasuk permukaan terbuka dan lengkung yang ditukar kepada mesh. Tiada pembetulan geometri dibuat. Kedua-dua kiraan segi tiga selepas penilaian melebihi sasaran percubaan showcase 100,000.

[Audit mekanik](review/persistence/mechanic.json) dan [audit bertopeng](review/persistence/masked.json) merekodkan hash fail, hash piksel, statistik dan pemerhatian mengikut objek. Semak semua fail dari direktori `art/hana` dengan `sha256sum --check SHA256SUMS`. Status semasa ialah semakan founder.

## Rekod terdahulu · Versi yang dilindungi

- Cabang pembangunan ialah `phase-003-hana`. Sebelum pemulihan, komit terakhir ialah `a2212fb6f66bf006c1d64d788965946e2bdada38`. Komit itu hanya menyimpan `references.md` dan `src/kit.py` untuk Hana.
- `main` dan tag `phase-002.3-stable` menunjuk kepada `92ba39b66e623dba11f2a40e06312b164f4f7694`. Untuk kembali kepada binaan yang diuji, pilih tag tersebut dalam checkout bersih.
- SHA komit checkpoint boleh dilihat dalam sejarah Git fail ini. Manifest [SHA256SUMS](SHA256SUMS) menyenaraikan fail berserta hash relatif kepada `art/hana/`.

## Sumber yang tersedia

| Fail utama | Kandungan yang disimpan |
| --- | --- |
| [references.md](references.md) | Tafsiran lima helaian, mercu tanda dan perbezaan antara pandangan |
| [src/kit.py](src/kit.py) | Bahan Blender, palet, pencahayaan cel, tekstur prosedur dan pembinaan geometri |
| [src/face.py](src/face.py) | Kepala, leher, hidung, telinga, mata, kelopak, kening, bibir dan bentuk ekspresi |
| [src/hair.py](src/hair.py) | Rambut berlapis, sanggul rendah dan helaian lepas |
| [src/hood.py](src/hood.py) | Hud, topeng dan visor |
| [src/torso.py](src/torso.py) | Torso, lapisan tunik, kolar, tali silang, jalur gangsa, tali pinggang dan poket |
| [src/arms.py](src/arms.py) | Lengan, pergelangan, tangan, jari, sarung tangan dan manset |
| [src/lower.py](src/lower.py) | Seluar, lipatan, balutan buku lali dan but bertali |
| [src/mantle.py](src/mantle.py) | Jubah, kerongsang cincin dan perisai bahu |
| [src/studio.py](src/studio.py) | Pemasangan komponen kedua-dua varian, kamera, tetapan Cycles dan pilihan simpan fail Blender |

Kesemua sembilan skrip utama ada dan lulus semakan sintaks statik. Data badan dan kostum terkandung dalam fungsi pembinaan komponen. Material serta corak permukaan ditakrifkan dalam kod. Ketepatan visual akhir dan kesiapan untuk produksi masih menunggu semakan.

## Render asal yang ditemukan

Kedua-dua log A1 merekodkan lima simpanan PNG setiap satu dan tamat dengan `Blender quit`. Kesemua sepuluh fail itu disalin daripada `/tmp/a1`. Paparan badan bersaiz 614 × 960 piksel dan potret 960 × 960 piksel.

| Varian | Hadapan | Tiga suku | Belakang | Sisi kanan | Potret |
| --- | --- | --- | --- | --- | --- |
| Pertempuran | [Buka](review/a1/masked-front.png) | [Buka](review/a1/masked-three_quarter.png) | [Buka](review/a1/masked-back.png) | [Buka](review/a1/masked-right.png) | [Buka](review/a1/masked-portrait.png) |
| Mekanik | [Buka](review/a1/mechanic-front.png) | [Buka](review/a1/mechanic-three_quarter.png) | [Buka](review/a1/mechanic-back.png) | [Buka](review/a1/mechanic-right.png) | [Buka](review/a1/mechanic-portrait.png) |

- [review/components](review/components) memuatkan 40 imej ujian dan helaian perbandingan termasuk kepala, rambut, lima ekspresi, hud, torso, tangan, pakaian dan but. Sebahagiannya menunjukkan iterasi awal.
- [recovery/scripts](recovery/scripts) mengandungi 16 draf dan skrip ujian terdahulu dalam bentuk asal. Skrip arkib menggunakan laluan sementara atau laluan mutlak. `lower_changes.py` ialah skrip suntingan lama yang menulis semula sumber seluar. Simpan sebagai rekod sahaja.
- [recovery/logs](recovery/logs) mengandungi 13 log asal, termasuk [masked-a1](recovery/logs/masked-a1.log) dan [mechanic-a1](recovery/logs/mechanic-a1.log). Beberapa log mengandungi amaran cache sambungan Blender pada sistem fail baca sahaja.

## Had pemulihan pada 728a892

- Direktori `models/` kosong semasa audit. Tiada `masked.blend`, `mechanic.blend`, fail sandaran Blender atau eksport GLB Hana ditemukan. Arahan A1 terdahulu merender tanpa pilihan `--save` yang diperlukan oleh `studio.py` untuk menyimpan adegan. Adegan 3D tersunting secara langsung belum tersedia sebagai fail binari.
- Tiada fail tekstur imej luaran atau atlas Hana ditemukan. Imej rujukan founder tersedia dalam mesej terdahulu. Catatan analisis disimpan dalam repositori.
- Set A1 belum meliputi sisi kiri badan penuh, wireframe, pandangan rig, kamera arena atau pencahayaan showcase khusus. Tiada keputusan ujian rig, animasi, integrasi Godot atau prestasi Android Hana dalam checkpoint ini.
- Kerja dihentikan untuk semakan founder. Tiada penjanaan semula, pembetulan visual, eksport baharu atau larian GitHub Actions dibuat semasa pemulihan.

## Integriti pada 728a892

Sebanyak 79 fail dari direktori sementara disahkan sepadan bait demi bait dengan salinan dalam repositori. Semua 50 imej berjaya dibaca dan 25 skrip Python berjaya dihuraikan tanpa melaksanakan kod. Cache Python terjana dikecualikan. Manifest meliputi semua fail dalam direktori ini kecuali manifest itu sendiri dan cache. Untuk mengesahkan salinan, jalankan `sha256sum --check SHA256SUMS` dari `art/hana/`.
