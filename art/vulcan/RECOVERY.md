# Pemulihan Vulcan V01

Gunakan Blender 4.3.2. Muat turun `VULCAN_V01_RECOVERY.zip` dan `VULCAN_V01_RECOVERY.zip.sha256` ke folder kosong yang sama. Semak SHA-256 dahulu. Ekstrak semua fail ke direktori baharu. Jangan gabungkan hasil ekstraksi dengan projek Godot semasa.

## Cara semak

1. Buka `VULCAN_V01/models/VULCAN_V01_WRATH.blend`. Semua tekstur terbenam. Fail ini boleh terus disunting tanpa menjalankan skrip.
2. Tekan F12 untuk paparan tiga suku. Koleksi Studio disembunyikan dalam viewport supaya kamera, lampu dan alas tidak menghalang suntingan.
3. Semak lapan PNG dalam `review` dan baca `VISUAL_COMPARISON.md`. Gunakan `models/VULCAN_V01_WRATH.glb` untuk pratonton statik. Pentas, kamera, pencahayaan studio dan compositor tidak termasuk dalam GLB.
4. Simpan versi suntingan dengan **Save As** ke nama baharu. Kekalkan fail asal serta C01, C02 dan C03. Hentikan kerja pada V01 sehingga pengasas memberi arahan.

## Ujian terminal pilihan

Perintah ini menggunakan Bash, utiliti ZIP, SHA-256, Python 3 dan Blender 4.3.2. Mula dari folder muat turun kosong tadi. Setiap destinasi perlu baharu.

```sh
sha256sum -c VULCAN_V01_RECOVERY.zip.sha256
unzip -tq VULCAN_V01_RECOVERY.zip
unzip -q VULCAN_V01_RECOVERY.zip -d check
cd check/VULCAN_V01
sha256sum -c SHA256SUMS
mkdir ../tests
blender -b models/VULCAN_V01_WRATH.blend --python-exit-code 1 -P source/audit_v01.py -- ../tests/mesh.json
blender -b --factory-startup --python-exit-code 1 -P source/inspect_glb.py -- models/VULCAN_V01_WRATH.glb ../tests/glb.json
blender -b models/VULCAN_V01_WRATH.blend --python-exit-code 1 -P source/compare_v01.py -- ../tests/geometry.json
blender -b models/VULCAN_V01_WRATH.blend --python-exit-code 1 -P source/check_seats.py -- ../tests/contact.json
blender -b models/VULCAN_V01_WRATH.blend --python-exit-code 1 -P source/plates.py -- ../tests front
```

## Jika sesi tergendala

- Guna fail terkini yang lulus dalam `models`. Jika rosak, ekstrak semula arkib yang disahkan atau ambil fail daripada commit `58fc7f9` pada branch `phase-007-vulcan`. Elakkan menjalankan pemasangan asal semula.
- Jika hanya C03 boleh dipulihkan, dari akar ekstraksi buat folder baharu seperti `../restore`. Jalankan `blender -b checkpoints/VULCAN_V01_C03.blend --python-exit-code 1 -P source/finish_v01.py -- ../restore/VULCAN_V01_WRATH.blend`. Skrip ini menyelesaikan perubahan selepas C03. Bandingkan geometri dan render dengan rekod audit. Fail Blender yang disimpan semula boleh mempunyai checksum berbeza.
- Untuk satu PNG yang hilang, gunakan arahan render di atas dan pilih namanya tanpa sambungan fail. Untuk GLB sahaja, gunakan `blender -b models/VULCAN_V01_WRATH.blend --python-exit-code 1 -P source/export_v01.py -- ../tests/VULCAN_V01_WRATH.glb`.
- Manifest dalam ZIP menyenaraikan semua fail muatan kecuali manifest itu sendiri. Checksum ZIP diterbitkan di luar arkib. `source/package_v01.py` ialah utiliti pembungkusan khusus untuk folder penerbitan baharu tanpa manifest atau ZIP sedia ada.
