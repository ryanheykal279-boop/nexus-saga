# NEXUS SAGA · Hana — Sincerity · Checkpoint pemulihan Fasa 003

**14 Disember 2026 · NEOFRAME STUDIO · HANA_001 · ALTERRA SAGA**

Status semasa ialah semakan visual oleh founder. Sumber pemodelan prosedur dan bukti render ditemui dalam workspace asal. Checkpoint ini mengarkibkan fail sedia ada. Tiada skrip Blender dijalankan semasa pemulihan.

## Versi yang dilindungi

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

## Had pemulihan

- Direktori `models/` kosong semasa audit. Tiada `masked.blend`, `mechanic.blend`, fail sandaran Blender atau eksport GLB Hana ditemukan. Arahan A1 terdahulu merender tanpa pilihan `--save` yang diperlukan oleh `studio.py` untuk menyimpan adegan. Adegan 3D tersunting secara langsung belum tersedia sebagai fail binari.
- Tiada fail tekstur imej luaran atau atlas Hana ditemukan. Imej rujukan founder tersedia dalam mesej terdahulu. Catatan analisis disimpan dalam repositori.
- Set A1 belum meliputi sisi kiri badan penuh, wireframe, pandangan rig, kamera arena atau pencahayaan showcase khusus. Tiada keputusan ujian rig, animasi, integrasi Godot atau prestasi Android Hana dalam checkpoint ini.
- Kerja dihentikan untuk semakan founder. Tiada penjanaan semula, pembetulan visual, eksport baharu atau larian GitHub Actions dibuat semasa pemulihan.

## Integriti

Sebanyak 79 fail dari direktori sementara disahkan sepadan bait demi bait dengan salinan dalam repositori. Semua 50 imej berjaya dibaca dan 25 skrip Python berjaya dihuraikan tanpa melaksanakan kod. Cache Python terjana dikecualikan. Manifest meliputi semua fail dalam direktori ini kecuali manifest itu sendiri dan cache. Untuk mengesahkan salinan, jalankan `sha256sum --check SHA256SUMS` dari `art/hana/`.
