# E14 · Pek kandungan luar talian

**Status PROTOTYPE.** [Log Godot 4.7.2](content.log) merekodkan 38/38 semakan lulus dalam Cloud dengan pek contoh dipasang dalam profil sementara. Lapan ZIP sebenar berjumlah 520,156 bait. Ujian skala meliputi indeks 1,280 MiB sahaja. Tiada muat turun atau pelayan diperlukan untuk bermain.

## Kandungan contoh

| Kategori | ID | Kandungan |
|---|---|---|
| core | identity | Nama studio dan permainan dalam JSON |
| heroes | hana, marisa | Dua potret E13 berukuran 384 × 384 |
| skins | wardrobe | Senarai kostum asal dalam JSON |
| maps | lanes | Nama lorong dan pasukan dalam JSON |
| voice | slots | Senarai rakaman kosong dan pilihan senyap |
| hd_textures | skyline | PNG latar kota 2048 × 1024 daripada E13 |
| cinematics | chapters | Senarai bab ketibaan dan kemusnahan teras dalam JSON |

Fail contoh berada dalam [packs](packs/). Pek teras hanya membawa metadata pilihan. Kod, peraturan, arena dan hero asas kekal terbina dalam permainan. Pek JSON menunjukkan pemuatan data. Tiada pemasangan rig, kostum, peta, rakaman suara atau video tambahan dalam ujian ini.

## Kontrak pemuatan

1. [Katalog](../../e14/content/catalog.gd) menggunakan [manifes terbina dalam](../../e14/content/manifest.gd) dengan skema 1, versi pek 1 dan ABI kandungan 14. ABI di sini menyatakan keserasian data permainan. CPU ARM64 disemak berasingan semasa eksport.
2. `Packs.boot()` menyemak indeks serta kewujudan nama fail pilihan di `user://nexus/packs` sekali bagi setiap sesi. Fail yang tidak tersenarai diabaikan. Panggil `Packs.status("heroes")` untuk melihat keadaan setiap ID. `offline` bermakna fail tiada. `pending` bermakna fail belum dibaca.
3. `Packs.read(category, id, fallback)` dan `Packs.texture(category, id, fallback)` memeriksa saiz dan SHA-256 ZIP. Katalog menyalin data dalam blok 128 KiB ke fail sementara sambil mengira hash. ZIPReader membuka salinan yang diperiksa supaya perubahan fail asal di tengah bacaan tidak dapat menukar arkib yang digunakan.
4. ZIP mesti mengandungi tepat `pack.json` dan satu fail PNG atau JSON mengikut turutan manifes. Metadata, panjang dan SHA-256 kandungan turut diperiksa. JSON mesti menghasilkan kamus. PNG dihadkan kepada 2048 piksel setiap sisi sebelum penyahkodan. Tiada skrip, pengekstrakan ke laluan daripada ZIP atau tindanan sistem fail Godot.
5. Jika semakan gagal, aplikasi menerima aset asal pemanggil dan pek lain kekal tersedia. Mulakan semula permainan untuk mengesan fail yang baru dipasang atau dibaiki. Gunakan API semasa membuka halaman, elakkan pembacaan semula pada setiap bingkai.

Ujian padanan piksel mendapati pembaikan sempadan alfa perlu dijalankan sebelum penjanaan mipmap bagi kedua-dua potret. Latar kota menggunakan alfa pradarab tanpa kedua-dua proses tersebut. Selepas pelarasan, data piksel termasuk semua aras mip sepadan dengan ketiga-tiga tekstur import E13 dalam Godot headless. Ini mengesahkan kandungan tekstur pada CPU. Paparan pada GPU telefon belum diuji.

## Ulang ujian

Dari akar projek yang telah diimport dalam Godot 4.7.2, jalankan pada Linux dengan profil sementara. Ujian tidak menulis semula mana-mana ZIP dalam repositori.

```sh
set -eu
p=$(mktemp -d)
export HOME="$p" XDG_DATA_HOME="$p/data"
dest="$XDG_DATA_HOME/godot/app_userdata/Nexus Saga/nexus/packs"
mkdir -p "$dest"
cp review/E14/packs/*.zip "$dest/"
godot --headless --script tests/e14/content.gd -- --installed
```

Jangkaan akhir ialah `E14 CONTENT PASS checks=38`. Tanpa `-- --installed`, skrip menjalankan 35 semakan dan tidak memerlukan sebarang fail dalam profil pengguna. Ujian merangkumi pek tiada, data rosak dengan saiz kekal, fail terpotong, ID dan laluan tidak sah, skema dan ABI salah, imej terlalu besar, metadata tidak sepadan, pengasingan kegagalan, pemulihan selepas imbasan serta padanan tekstur.

Hanya jika sumber pek berubah, jalankan `python3 tools/e14_packs.py` dari akar projek. [Skrip pembinaan](../../tools/e14_packs.py) menulis semula ZIP contoh dan indeks dipercayai bersama-sama. Semak perubahan dan uji semula sebelum mengedarkan binaan baharu. Fail ZIP pilihan sahaja tidak boleh menambah kunci baharu pada indeks.

## Had skala dan kriteria tambahan

- Ujian bilangan dan kapasiti menggunakan 40 entri rekaan × 32 MiB. Ia mengesahkan pengiraan saiz dan penemuan entri tiada. Tiada 1.25 GiB kandungan sebenar dipasang atau dibaca.
- Had setiap muatan ialah 32 MiB, dengan tambahan maksimum 4096 bait untuk ZIP. Pembina menyimpan kandungan tanpa pemampatan ZIP. Pemeriksaan arkib menggunakan blok, tetapi pembacaan muatan dan penyahkodan imej masih segerak dan memerlukan memori untuk satu muatan penuh. Penggunaan storan sementara dan lonjakan memori perlu diukur pada telefon.
- SHA-256 membandingkan kandungan dengan indeks yang dipinkan dalam binaan. Tiada sistem kemas kini indeks melalui rangkaian, tandatangan pek berasingan, penyambungan semula muat turun atau pengurusan kuota cakera.
- Sebelum edaran berskala besar, uji pemasangan sebenar melebihi 1 GiB pada Android, bacaan semasa storan hampir penuh, pemulihan selepas gangguan, penggunaan memori puncak dan masa pemuatan. Sediakan pemasangan atomik serta kawalan versi dan pemulihan sebelum menyokong penghantaran jauh.
