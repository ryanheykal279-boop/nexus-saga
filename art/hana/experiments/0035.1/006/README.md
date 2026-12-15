# Automatic LOD V0.2 · Keselamatan pemuatan 006

Jalankan `bash run.sh` dengan Godot 4.7.2. Pelancar memasang scene 004, pengawal dan pembaca GLB 005 serta enam GLB gameplay dalam direktori sementara. Hanya salinan sementara dinamakan semula untuk ujian kegagalan. [Log ringkas](results.txt) memuatkan baris versi, amaran yang disengajakan dan keputusan PASS.

## Penggunaan dalam prototaip

Gunakan satu safe_cache.gd bagi scene dengan pembaca read_pair daripada 005 dan satu safe_lod.gd bagi setiap karakter. Panggil admit sebelum add_child seperti dalam check.gd. Jangan panggil setup atau tambah karakter secara berasingan. Sebelum kemasukan, Low, Medium dan High bagi pakaian yang diminta mesti sah. Showcase dikecualikan. Pemeriksaan merangkumi satu permukaan berindeks, shader, penanda pakaian dan tekstur palet, muka serta kain. Ini bukan pemeriksaan checksum ketika permainan.

Jika admit gagal, karakter kekal di luar scene. Pemanggil bertanggungjawab untuk mencuba lagi selepas sela retry atau membebaskan nod. Sebab tersedia melalui last_error dan amaran Godot. Selepas kemasukan, Low kekal dalam cache karakter. Jika permintaan gagal, pengawal mengembalikan false dan menggunakan Low varian yang sama. Panggilan automatik seterusnya atau permintaan manual baharu boleh memulihkan tahap sasaran selepas sela retry. invalidate membuang entri bersama sahaja. Pasangan tempatan yang masih sah kekal boleh digunakan.

ShaderMaterial disalin sekali bagi setiap tahap yang digunakan oleh setiap karakter. Perubahan parameter setempat tidak menjejaskan templat atau karakter lain. Mesh, shader dan tekstur masih dikongsi dan mesti dianggap baca sahaja. Salinan menambah penggunaan memori yang tidak diukur. Perlindungan ini tidak meliputi pemusnahan sumber bersama oleh kod luar.

## Bukti dan batasan

Kedua-dua varian diuji dengan dua karakter setiap satu. Ujian menyembunyikan Low kemudian Medium sebelum kemasukan, memulihkan kedua-duanya, mengubah parameter combat satu karakter dan memeriksa karakter kedua serta templat. Kemudian entri Low dan High bersama dibuang dan kedua-dua fail disembunyikan. Permintaan High dari Medium menggunakan Low tempatan tanpa bacaan semula Low. Permintaan segera disekat. Setelah fail dipulihkan, High berjaya dimuatkan.

Ujian menggunakan sela 30 ms untuk menjimatkan masa. Lalai cache kekal 1,000 ms. Ujian awal menggunakan pemasa scene dan mencuba terlalu awal. Ujian akhir menunggu jam monotonik yang digunakan cache. Tiada ujian visual, peranti Android, animasi atau integrasi permainan utama.
