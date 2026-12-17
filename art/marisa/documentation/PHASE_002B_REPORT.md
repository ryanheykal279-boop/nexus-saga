# NEOFRAME STUDIO · NEXUS SAGA · MARISA_001

## Fasa 002B · Wajah dan asas topologi

**LULUS BERSYARAT** — model boleh disunting dan ujian pose neutral lulus. Pengasas masih perlu menilai sama ada tatapan, senyuman dan profil sudah sesuai untuk dikunci. Henti di sini.

[Buka PDF semakan lima halaman](../review/002B/MARISA_002B.pdf) · [Model Blender](../models/MARISA_001_blockout_v002B.blend) · [Perbandingan R02 dan R01](FACIAL_REFINEMENT_NOTES.md) · [Topologi](TOPOLOGY_NOTES.md) · [Isu terbuka](KNOWN_ISSUES.md)

### Hasil pada model

Tempurung dan dahi dibentuk semula. Kelopak berisipadu mengelilingi dua sisipan mata, dengan iris ungu, pupil bujur menegak, garis kening dan bulu mata berasingan. Hujung bibir kiri naik sedikit untuk mengekalkan senyuman Trickster. Dagu diselaraskan selepas pelicinan. Peralihan rahang, tengkuk dan leher menggantikan pertindihan kepala dengan badan A02. Penanda pipi boleh dipilih secara berasingan. Tiada titik tambahan.

| Ukuran | A02 | 002B |
|---|---:|---:|
| Segi tiga asas | 265,476 | 250,496 |
| Segi tiga selepas pengubah | 338,684 | 254,104 |
| Objek mesh | 38 | 34 |
| Nisbah tubuh dalam unit kepala | 6.50017 | 6.50005 |
| Isipadu tertutup berasingan | 4 | 5 |

Perbezaan kiraan berpunca daripada pembinaan semula kepala dengan gelang setempat tanpa subdivisi global dan sisipan mata tertutup. Ini masih model kerja. Tiada tuntutan prestasi permainan. Belum ada rig, animasi, LOD, rambut, topi, aksesori, pakaian atau bahan akhir.

### Semakan visual

| Paparan | Fail sumber |
|---|---|
| Wajah | [Depan](../review/002B/face_front.png) · [¾ kanan](../review/002B/face_three_quarter.png) · [¾ kiri](../review/002B/face_three_quarter_left.png) · [Profil kanan](../review/002B/face_profile_right.png) · [Profil kiri](../review/002B/face_profile.png) |
| Badan | [Depan](../review/002B/front.png) · [¾ kanan](../review/002B/three_quarter_right.png) · [¾ kiri](../review/002B/three_quarter_left.png) · [Profil kanan](../review/002B/profile_right.png) · [Profil kiri](../review/002B/profile_left.png) |
| Diagnostik | [Tanah liat](../review/002B/clay.png) · [Siluet](../review/002B/silhouette.png) · [Jaringan sebenar](../review/002B/wireframe.png) |

Semua sisi mengikut pemakai. Kamera ortografik asal dan pencahayaan studio A02 dikekalkan. Pasangan baharu dilihat dari sudut bertentangan. Skala kamera wajah 0.34 m, tubuh 1.805 m. Cycles CPU, 4 bebenang, maksimum 96 sampel wajah dan tanah liat, 64 badan, 12 siluet dan 24 jaringan. Jaringan menggunakan lengkung diagnostik sementara di atas tepi anatomi dalam proses render sahaja. Paparan tanah liat menyembunyikan penanda dengan bahan seragam. Tiada pengubahsuaian imej selepas render.

**Penilaian** — arah pandangan, tanda pipi dan senyuman mengenalkan Marisa. R02 menunjukkan mata yang lebih santai dan dagu lebih tajam. Sisi hidung dan sapuan celak belum cukup halus. Kesan lebar mata jauh perlu dinilai pada kedua-dua sudut 37°. Saya syorkan semakan wajah khusus sebelum meluluskan kerja seterusnya. Pengasas memegang keputusan akhir.

### Bukti dan had

- [Geometri](../review/002B/geometry.json) dan [keratan](../review/002B/sections.json) dijana dalam proses Blender berasingan dengan autoexec dimatikan. Tiada laluan fail luaran. Tiada persilangan mata dan kulit dikesan. Dua sentuhan telinga dan satu sambungan tanda pipi disengajakan. Tiada ujian perubahan bentuk.
- [Pemeriksaan PNG](../review/002B/render_checks.txt) meliputi 13 fail unik, bingkai tubuh, satu komponen siluet dan piksel warna di jalur pipi. Warna hanya mengesahkan sisi penanda. Tiada skor keserupaan automatik.
- [Rekod percubaan](../review/002B/ITERATIONS.md) membezakan kecacatan awal dan pembetulan. Model baharu 4,400,492 bait. A02 asal dan rujukan bertulis dikekalkan. Arkib tidak mengandungi helaian asal atau aset pihak ketiga.
- [Pemulihan](../RECOVERY_INSTRUCTIONS.md) menerangkan ujian selepas ekstraksi. Log ZIP dan checksum di sisi arkib supaya tiada rujukan hash kepada diri sendiri. Sahkan commit melalui bacaan jauh selepas penerbitan. Tiada perubahan pada Hana, permainan atau persekitaran. Tiada ujian permainan, APK atau Actions dijalankan untuk kajian ini. RM0.
