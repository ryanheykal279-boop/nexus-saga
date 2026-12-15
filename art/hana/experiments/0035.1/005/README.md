# NEXUS Automatic LOD Controller V0.2

Jalankan dari direktori 005 dengan Godot 4.7.2. `bash run.sh` menguji tanpa paparan. `bash run.sh preview` membuka empat karakter dengan zum ↑/↓. `bash run.sh shots` menangkap tiga PNG pada paparan OpenGL. Pelancar memasang scene demo.tscn dan lod.gd asal 004 dalam projek sementara bersama skrip 005, pengawal ekspresi 002 dan makmal 003.5. Mechanic memakai Low 003, Showcase 002, Medium dan High 003.5. Semua Harimau Malaya menggunakan GLB masked 003.5.

## Penggunaan

- Cipta satu Shared Cache bagi scene dengan fungsi pembaca pasangan mesh dan material seperti read_pair dalam demo.gd. Jalankan warm_gameplay bagi pakaian yang diperlukan semasa skrin pemuatan. Ia segerak. Ia mengembalikan false jika mana-mana pasangan gagal. Ia tidak memanaskan shader GPU.
- Setiap pelakon mempunyai satu lod_v02.gd. Gunakan setup dengan cache.fetch.bind("mechanic") atau cache.fetch.bind("masked") dan lod.cfg. Cache dikunci mengikut pakaian dan tahap. Cache V0.1 setiap pelakon menyimpan rujukan pasangan yang sama. Jangan ubah parameter material bersama untuk satu pelakon sahaja. Tiada pengusiran automatik sepanjang hayat scene.
- Panggil automatic setiap bingkai gameplay. Hentikan panggilan untuk manual atau showcase. Hanya showcase() meminta tahap pratonton. Pemilihan automatik mengukur nilai lebih besar antara unjuran tinggi 1.70 m dan lebar anggaran 0.70 m sepanjang paksi kanan kamera, mengambil kira skala pelakon. Ini anggaran siluet.
- Ambang V0.1 kekal 100 dan 220 piksel dengan margin 12. Penurunan automatik memerlukan permintaan tahap lebih rendah berterusan selama 120 ms. Tahap lebih tinggi, arahan manual dan keluar pratonton diproses segera. Tiada campuran visual antara tahap.
- Jika bacaan gagal, pasangan lama kekal dan permintaan cakera seterusnya ditangguhkan 1,000 ms bagi kunci itu. Jika permintaan pertama gagal tanpa mesh terdahulu, pelakon boleh kosong sehingga percubaan seterusnya berjaya. Ujian kehilangan fail memeriksa pengekalan dan sekatan segera, tanpa menunggu pemulihan fail.

## Bukti

[Log](results.txt) menguji empat karakter, perkongsian mengikut identiti sumber, transform, kamera, masa, kegagalan dan kedua-dua pratonton. OS.get_static_memory_usage diukur selepas tekstur bersama tersedia, sebelum dan selepas pramuat. Dalam ujian headless, pertambahan kumulatif 1,797,888 bait selepas Mechanic dan 3,253,506 bait (3.10 MiB) selepas kedua-dua varian. Ini perubahan pengagih memori Godot termasuk kos pemuat. Ia tidak mengukur VRAM, puncak memori, penjimatan berbanding tanpa cache atau memori Android.

[Low](low.png) · [Medium](medium.png) · [High](high.png). Godot OpenGL Compatibility, Mesa llvmpipe, 480 × 320, kamera tetap, Harimau Malaya di kiri. Pasangan manual bertukar pada pelakon sama. Visor dan gangsa kekal, tanpa pertukaran material antara pakaian yang kelihatan. Lipatan jubah Mechanic dan tali kasut muncul dengan ketara dari Low ke Medium. Imej statik tidak membuktikan peralihan lancar semasa pergerakan. Tiada rig atau ujian telefon.
