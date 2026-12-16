# 09 · Pelan pembangunan dan pintu kelulusan

**Kini Fasa 001.** Semua nombor seterusnya ialah cadangan urutan dan boleh diubah oleh pengasas. Tiada kerja pelaksanaan di bawah telah dimulakan. Kelulusan seni, izin memulakan fasa, izin menerbit dan hak agihan ialah keputusan berasingan.

| Peringkat | Jika dibenarkan kelak | Syarat sebelum keluar |
|---|---|---|
| 001 · spesifikasi | Tiga pusingan, daftar keputusan, QC dan pemulihan dokumen | Pengasas menyemak U01–U10. Sahkan ID, sisi dan skop. Henti di sini. |
| 002 · bentuk asas | Kajian wajah, rahang, leher, tangan dan perkadaran. Bentuk proksi topi, kaki dan lengan untuk siluet, tanpa pemuktamadan tekstur | Q01–04, profil dan bawah dagu terbaca, mercu dipersetujui, tiada pengecilan kepala untuk mengimbangi topi |
| 003 · wajah dan rambut | Perincian mata, tanda, poni, tengkuk, fit topi, loceng dan pratonton warna sederhana | Kunci pandangan neutral, kedua-dua profil dan siluet atas. Uji tempat kelopak sebelum membeku topologi |
| 004 · pakaian | Pasang lapisan R04, selesaikan laluan petak dan tabard. Tangan dan kasut diperiksa dekat | Q05, Q07–09 dan semakan semua sudut. Tiada kehilangan ruang lengan, lambang atau sentuhan lantai |
| 005 · bahan | Banding A/B/C dan tiga cahaya. Terjemah ke makmal Godot berasingan tanpa menyunting permainan | Q06 dan bukti Blender serta Godot sebenar. Rekod perbezaan nada dan batas GLB |
| 006 · topologi dan rig | Bekukan topologi deformasi selepas ujian awal. Rancang pemindahan bentuk ke LOD. Rig humanoid, bentuk ekspresi dan gerakan sekunder hanya atas mandat | Q02, Q08–10, kelulusan sepuluh emosi dan julat pose. Peta bayang dikemas kini selepas sebarang perubahan rambut |
| 007 · LOD dan penilaian | LOD0–2, ujian GLB bebas, bahan, makmal dan profil sasaran tanpa integrasi permainan | Q04, Q11–15. Tiada pengesahan mudah alih sebelum ujian peranti berasingan dibenarkan |
| 008 · penyerahan seni | Induk, eksport, sumber, lesen, render, rekod versi dan pemulihan | Pengasas menerima seni serta pakej yang telah dipulihkan. Tiada Track B tersirat |

## Sempadan GitHub

Repositori yang dimaksudkan ialah ryanheykal279-boop/nexus-saga. Sediakan cabang phase-004-marisa dari main yang disahkan selepas izin nyata. Jangan buat cabang pada komit Hana. Banding main semasa dengan checkpoint dan semak pertindihan. Jika cabang Marisa telah wujud, jangan buat semula. Jangan salin folder pemulihan, log operasi peribadi, rujukan asal, binari pihak ketiga atau arkib sandaran ke staging.

Pakej setempat mengekalkan struktur art/marisa/{references,documentation,src,models,experiments,review,exports,tests}. Git tidak menyimpan direktori kosong. Kekalkan direktori belum digunakan dalam ZIP. Semak cabang aktif sebelum setiap ubah suai, gunakan laluan eksplisit dan tinjau diff sebelum sesuatu commit dibenarkan. Periksa konfigurasi Actions sebelum sebarang push pada masa hadapan. Jika ada pencetus, berhenti sehingga mandat dan kaedah tanpa Actions disahkan. Selepas setiap push yang dibenarkan, padankan SHA cawangan jauh dan baca fail sebenar ke lokasi bersih untuk disemak dengan SHA256SUMS. Jika tidak dapat, laporkan ketiadaan sandaran jauh dan kembalikan ZIP yang disahkan.

## Aturan kos, kegagalan dan bukti

- Simpan dahulu sebelum subdivisi, render panjang atau eksport. Uji dahulu satu bahagian, kamera dan resolusi kecil. Anggarkan masa siri melalui masa median sampel × bilangan pandangan × varian, dengan ruang simpanan sekurang-kurangnya untuk sumber, salinan eksport dan satu pemulihan. Gunakan empat bebenang atau kurang pada mesin semasa. Henti jika penggunaan sumber mengancam fail kerja.
- Nama binaan baharu secara menaik. Simpan direktori berbeza mengikut ID. Jangan usik versi diluluskan. Catat mesej kegagalan, input, langkah diagnosis, kesan dan hasil pembetulan. Jalankan semula ujian terjejas sahaja. Jika kelulusan atau alat benar-benar tiada, simpan titik sambung dan laporkan batas.
- Pakejkan versi kerja yang bermakna, termasuk kemajuan separa jika kuota menurun. Semak binari sebenar dan hak pengagihan. Lakukan pemulihan sebelum menganggap pakej sah. Kekalkan semua pencapaian terkini di luar stor sementara melalui salinan yang dimuat turun pemilik atau remote yang dibenarkan.
