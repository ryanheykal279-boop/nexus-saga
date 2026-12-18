# Nexus Saga E10 Mobile UX · Godot 4.7.2

Gunakan **NEXUS_SAGA_E10_MOBILE_UX_FIXED.zip**. ZIP mengandungi sumber projek tanpa preset eksport Android. Projek ini muncul dalam Project Manager sebagai **Nexus Saga E10 Mobile UX**. Semua fail berada di bawah satu root projek.

## Cara membuka

1. Buka Project Manager dalam **Godot 4.7.2 Standard**. Tekan **Import** dan pilih ZIP pembetulan ini.
2. Pilih lokasi pemasangan **baharu dan kosong** di luar mana-mana projek Godot. Biarkan **Create Folder** dan **Edit Now** aktif, kemudian tekan **Import**. Jangan gabungkan kandungan dengan E09 atau salinan yang gagal.
3. Tunggu pengimbasan dan import aset selesai. Pada import pertama Godot membina cache tempatan. Tekan **F5**. Skrin **Pilih Hero** memaparkan Hana dan Marisa.
4. Pilih hero, tekan **Main** dan gunakan **Hero** atau Tab untuk kembali. [Lihat kawalan permainan](MOBILE_UX.md).

Jika anda mengekstrak dengan alat ZIP biasa, ekstrak **semua** fail terlebih dahulu ke folder baharu. Dalam Project Manager pilih **Import**, kemudian pilih fail `project.godot` yang bersebelahan dengan folder `roster`. Jangan cipta projek Godot lain di folder induk.

```text
project.godot
roster/
    select.tscn
    select.gd
    hana/play.tscn
    marisa/play.tscn
game/
    arena/training.tscn
    combat/
    ui/
assets/
art/
prototype/
    marisa/
lod.gd
lod_v02.gd
safe_cache.gd
shared_cache.gd
```

## Jika projek lama masih terbuka

- Dalam FileSystem, `res://` mesti terus memaparkan `roster`, `game`, `assets` dan `prototype` pada aras yang sama. Jika nama folder repositori muncul antara `res://` dan `roster`, buka semula melalui `project.godot` dalam folder yang betul. Biarkan E09 di tempat asal.
- Dalam **Project Settings → Application → Run**, nilai **Main Scene** ialah `res://roster/select.tscn`. Buka scene tersebut dari FileSystem. Jika fail tiada, gunakan salinan baharu arkib ini.
- Jika menjalankan projek sumber melalui terminal, jalankan arahan berikut dari folder yang mengandungi `project.godot`. Perintah pertama menyediakan fail import GLB, fon dan audio sebelum pelancaran pertama.

```sh
godot --headless --path . --import
godot --path .
```

## Audit arkib

Versi lama menyimpan fail tanpa entri direktori. Semasa ujian Import ZIP dalam Godot 4.7.2, 179 daripada 197 fail gagal diekstrak. Arkib ini menyimpan direktori induk sebelum kandungan setiap direktori. Ia tidak mengandungi cache, projek bersarang atau APK.

Setiap fail projek dalam arkib disenaraikan dalam `SHA256SUMS` kecuali manifest itu sendiri. Fail SHA-256 untuk ZIP diterbitkan secara berasingan. Untuk menjalankan keseluruhan ujian secara automatik pada ekstraksi kedua yang masih bersih, gunakan Python 3 dan Godot 4.7.2 dalam PATH.

```sh
python3 tools/verify_mobile_ux.py
```
