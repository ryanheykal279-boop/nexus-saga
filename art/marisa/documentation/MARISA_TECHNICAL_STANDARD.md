# 07 · Standard teknikal dan bukti prestasi

**Mandat R05 dan pengasas.** Blender boleh sunting, GLB untuk Godot, rig humanoid penuh, ekspresi melalui shape keys, gerakan susulan pada rambut, topi dan kain. Tiada satu pun aset ini dibina dalam Fasa 001. Angka peruntukan ialah cadangan perancangan, bukan hasil pengukuran.

## 1 · Peruntukan segi tiga

| Kumpulan tanpa pengiraan berganda | LOD0 | LOD1 | LOD2 |
|---|---:|---:|---:|
| Kulit kepala, muka, leher dan telinga | 7500 | 3700 | 1450 |
| Mata, kelopak, mulut dan gigi | 3500 | 1700 | 550 |
| Rambut | 8200 | 3900 | 1600 |
| Topi, jalur, lapik dan loceng kepala | 6300 | 3200 | 1800 |
| Tubuh yang kelihatan, sendi dan tangan | 5100 | 2550 | 1200 |
| Bodis, ruf, bahu dan pinggang | 4700 | 2350 | 1250 |
| Lengan, gelang dan manset | 5200 | 2600 | 1200 |
| Seluar, tabard dan buku lali | 5400 | 2800 | 1700 |
| But, tapak dan loceng kaki | 3100 | 1700 | 1000 |
| Rizab termasuk selubung garis tambahan | 1000 | 500 | 250 |
| **Jumlah kerja** | **50000** | **25000** | **12000** |
| **Julat diminta** | **40000–60000** | **20000–30000** | **8000–15000** |

Kira selepas penilaian pengubah, triangulasi dan eksport, termasuk mata, logam dan semua geometri garis yang benar-benar dihantar. Laporkan juga geometri dikirim semula dalam pass kedua, bucu selepas pecahan UV/normal, bilangan primitif, material, panggilan lukis, bentuk muka, tulang dan kos piksel. Jika selubung melebihi rizab, kurangkan selubung atau agih semula dahulu. Jangan memotong jari dan kontur mata secara rawak untuk mengejar jumlah.

**Alasan.** Pada LOD0, 19,200 segi tiga diperuntukkan kepada muka, mata dan rambut kerana perubahan kecil pada iris, profil, poni serta bentuk ekspresi jelas pada potret. Topi dan kedua-dua kaki seluar mengekalkan sebahagian besar peruntukan jauh kerana profil dua lobus dan belon masih terbaca dari atas. Petak, tenunan, sulaman serta alur kebanyakan loceng ditangani melalui UV. Hana menggunakan tahap 80k/35k/20k/10k untuk prototaip statik berlainan. Marisa memerlukan gelung deformasi dan rizab aksesori, dengan tiga LOD tersendiri. Jangan menyalin jaringan atau sempadan Hana.

**Showcase** tidak diwajibkan. Uji dahulu render induk terhadap LOD0 pada paparan potret. Jika kontur muka atau sorotan gagal selepas pengagihan semula, cadangkan eksport pratonton berasingan dengan kos berprofil dan kelulusan baharu. Tiada auto-pilih dalam permainan.

## 2 · Tekstur dan memori

- Sumber induk 2048–4096 setiap sisi berdasarkan ketumpatan sebenar, bukan 4K bagi setiap objek. Cadangan percubaan mudah alih ialah dua warna 2048² serta dua topeng linear 1024². Banding varian kedua warna 1024² dan topeng 512². Gunakan tekstur sama antara LOD jika sesuai dan ukur puncak ketika kedua-dua tahap hidup.
- Kiraan kasar memori rantai mip penuh = lebar × tinggi × bit per piksel ÷ 8 × 4/3. Set pertama kira-kira 53.33 MiB jika RGBA8, 13.33 MiB jika semua format efektif 8 bpp. Set kedua sekitar 13.33 MiB dan 3.33 MiB. Ini tidak termasuk penjajaran blok, normal tambahan, baker, mesh, fail pendua atau penimbal renderer. Jangan anggap fail PNG kecil bermakna VRAM kecil.
- Uji ETC2 atau ASTC hanya jika disokong sasaran. Banding tepi mata dan wajik pada mip 0–4 sebelum memilih format. Beri ruang atlas berdasarkan mip terkecil yang perlu kekal terasing. Contoh mip 3 memerlukan sekurang-kurangnya 16 texel aras asas untuk dua texel penampan sebelah pada mip itu. Tambah peluasan warna dan semak pendarahan dengan penapisan sebenar.
- Sasaran percubaan 2–4 permukaan legap pada LOD0 dan 1–3 pada LOD jauh. Ukur kos pecah bahan berbanding satu shader bercabang besar. Kurangkan tindihan dan sampel sebelum merendahkan butiran wajah.

## 3 · Pelan humanoid dan ekspresi masa hadapan

Cadangan hierarki akar, pelvis, tulang belakang, dada, leher, kepala, mata, rahang jika perlu, selangka, lengan, putaran lengan bawah, pergelangan, tangan dan jari, paha, betis, buku lali dan jari kaki. Pisahkan tulang kawalan DCC daripada tulang deformasi eksport. Kekalkan paksi, pose rehat, nama dan ikatan silang LOD. Uji sehingga empat pengaruh ternormal setiap bucu sebagai calon mudah alih. Jika pemotongan pemberat mengubah kontur, ubah pembahagian atau uji alternatif berprofil.

Pemetaan satu kawalan semantik ke bentuk berlainan bagi setiap topologi. Bekukan urutan bucu sebelum menyimpan key. Pegang bentuk asas dan delta berhash. Jangan decimate selepas shape key tanpa pemindahan dan ujian semula. Uji 0, 0.25, 0.5, 0.75 dan 1 setiap kawalan serta pasangan berkaitan. Hadkan kawalan bertindih pada zon dan sisi sama. Jangan normalisasi kedua-dua mata sebagai satu kumpulan yang menghalang mata tertutup serentak. Tolak nilai bukan nombor, kawalan tidak dikenali dan pose melanggar had sebelum menulis apa-apa. Pertukaran LOD semasa senyum atau kenyit mesti dipadankan, atau dipudarkan secara terancang jika mata terlalu kecil. Keputusan mengurangkan set ekspresi perlu bukti.

Rambut sisi dan tengkuk, lobus dan loceng, bahagian bebas tabard serta lipatan besar diberi gerakan sekunder terhad. Dahulukan tulang dan had fizikal ringkas berbanding fabrik tersimulasi penuh. Kurangkan frekuensi hanya selepas semakan kehilangan langkah, clipping dan pemulihan pose. Elakkan menukar hierarki aktif tanpa pemetaan.

## 4 · Kontrak penghantaran

1. Pisahkan sumber induk, salinan eksport dan varian LOD. Gunakan meter dan paksi dipersetujui, tiada skala negatif pada keluaran. Rekod transform, nama primitif dan had tinggi neutral. Simpan versi terdahulu dan manifes.
2. Buka semula .blend dalam proses Blender berasingan, semak data pautan, font dan semua imej, pek jika dibenarkan. Pindah ke direktori bersih tanpa pautan laluan asal. Banding render neutral, bilangan objek, bahan dan nama key.
3. Eksport glTF 2.0 GLB biasa Y-up melalui pengeksport yang menyokong skin dan morph. Elakkan kebergantungan Draco. Periksa header, panjang chunk, penjajaran, jenis atribut, julat indeks, nilai terhingga, normal, UV0/UV1, JOINTS_0, WEIGHTS_0, inverse bind, susunan morph, saiz dan uri luar. Kira segi tiga setiap primitif termasuk kes tanpa indeks. Semak berat, nama dan pose selepas import semula.
4. Uji bacaan bebas di Godot 4.7.2 GL Compatibility dalam makmal terasing kelak. Tetapkan sama ada LOD manual atau import automatik, elakkan pengurangan berganda. Bawa ShaderMaterial, topeng dan fail pemetaan secara berasingan jika perlu. Pastikan warna lalai GLB munasabah tanpa shader. Hadirkan bukti hasil paparan, bukan log import sahaja.
5. Bawa satu salinan ZIP yang mengandungi binari sebenar, kod sumber yang dibenarkan, peta bahan, manifes, bukti dan arahan. Uji integriti, ekstraksi dan fungsi selepas perpindahan. Tiada perubahan pada permainan atau eksport Android dalam skop ini.

## 5 · Profil kamera dan prestasi

Kamera semasa dalam game/arena/moba_camera.gd menggunakan unjuran ortografik dengan offset (5,14,12) dan size 14.1. Sudut tingginya atan2(14,13) ≈ 47.1°, azimut dari +Z ≈ 22.6°. Untuk viewport 1280 × 720 dengan ketinggian dipegang, skala satah imej kira-kira 51.1 px/m. Satu meter tegak memprojeksikan sekitar 34.75 px kerana sudut tinggi. Ini anggaran satu segmen sahaja. Tinggi Marisa tidak diketahui dan topi serta kaki menyumbang kedalaman. Gunakan kotak siluet terunjur sebenar, termasuk lebar topi pada sudut 89° dan 90°.

Banding 64, 96, 160, 240 dan 360 px tinggi siluet bersama pilihan lebar dominan. Cari ambang kesalahan LOD secara empirik dengan kamera masuk dan keluar. Uji ambang berbeza naik dan turun serta lengah pendek berbanding pertukaran segera. Angka 100/220 px, margin 12 dan 120 ms milik eksperimen Hana hanya kawalan perbandingan. Pastikan pemuatan gagal tidak menghilangkan watak atau menukar bahan watak lain. Tiada logik ini dipasang dalam permainan.

Masa bingkai calon ialah 16.67 ms untuk 60 fps atau 33.33 ms untuk 30 fps bagi keseluruhan aplikasi. Pengasas perlu menetapkan peranti, resolusi, kadar, bajet memori dan bahagian untuk watak sebelum ujian. Lihat protokol QC. Tiada keputusan FPS Marisa.
