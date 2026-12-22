# Nexus Saga · Vulcan / Wrath · V01

Model statik untuk semakan pengasas. Vulcan ialah Fighter berelemen magma yang bertarung dengan tangan kosong. Fail induk ialah [VULCAN_V01_WRATH.blend](models/VULCAN_V01_WRATH.blend). [GLB](models/VULCAN_V01_WRATH.glb) membolehkan semakan bentuk dan bahan di luar Blender.

[Hadapan](review/front.png) · [Belakang](review/back.png) · [Kiri](review/left.png) · [Kanan](review/right.png) · [Tiga suku](review/three_quarter.png) · [Wajah](review/face_closeup.png) · [Tangan](review/hand_closeup.png) · [MOBA](review/moba_camera.png)

## Sumber dan pemulihan

E10 Mobile UX pada `63f0b9c8d969f0f91da770b7c412599d5da71419` menjadi induk branch `phase-007-vulcan`. Checksum ZIP pembetulan E10 telah disemak. Folder ini mempunyai `.gdignore` untuk mengecualikan aset kajian daripada import permainan.

Sesi terdahulu meninggalkan sepuluh skrip sumber dan render kajian. Tiada fail Blender Vulcan yang sudah disimpan ketika sesi disambung. Susunan modul asal dikekalkan semasa memulihkan mesh. Tiga fail dalam `checkpoints` merakam perkembangan daripada pemasangan asal hingga bahan bertekstur. Lihat [rekod kemajuan](VULCAN_V01_PROGRESS.md).

| Commit | Kandungan |
|---|---|
| `68f7185` | C01, mesh dan empat kajian asal |
| `6e65c55` | C02, bentuk bahu, kolar, abdomen, rekahan serta rambut |
| `bff3bf2` | C03, UV dan tekstur yang disimpan dalam Blender |
| `58fc7f9` | Model untuk semakan dan eksport GLB |
| `c28fbbe` | Lima pandangan badan penuh dan ujian padanan geometri |

## Ukuran daripada fail yang dibuka semula

Blender 4.3.2 menggunakan paksi +Z ke atas dan arah hadapan −Y. Tapak kaki bermula pada Z = 0. Ketinggian termasuk hujung rambut ialah 1.883 m. Lebar keseluruhan ialah 0.817 m dan kedalaman termasuk kain berjuntai ialah 0.445 m. Skala kerja ditetapkan pada 2.5 mm bagi setiap unit lukisan master. Ketinggian ini untuk semakan model.

| Kumpulan | Objek | Verteks | Segi tiga | Tepi terbuka |
|---|---:|---:|---:|---:|
| Wajah | 17 | 6,845 | 11,689 | 1,603 |
| Rambut | 12 | 20,653 | 38,754 | 1,532 |
| Torso | 418 | 19,345 | 36,910 | 180 |
| Kolar dan bahu | 130 | 6,504 | 12,504 | 0 |
| Lengan | 12 | 12,456 | 20,088 | 4,392 |
| Tangan | 6 | 8,176 | 15,968 | 0 |
| Kain dan lilitan | 50 | 13,665 | 20,186 | 7,156 |
| Kaki dan perisai | 11 | 9,803 | 17,226 | 0 |
| **Jumlah** | **656** | **97,447** | **173,325** | **14,863** |

Model mempunyai 105,370 muka dan 199,464 tepi. Dua objek studio untuk paparan lantai dan pentas dikecualikan daripada kiraan. Audit pada salinan mesh mendapati sifar mesh tidak sah, verteks terasing, segi tiga tanpa luas, tepi tanpa muka, tepi dikongsi lebih dua muka dan tepi dengan arah lilitan bercanggah. Sempadan terbuka dibincangkan dalam [isu diketahui](KNOWN_ISSUES_V01.md).

## Bahan dan tekstur

26 bahan karakter berasingan boleh disunting melalui Material Properties. Kulit kelabu lembayung, rambut perak, sklera, iris, obsidian, batu basalt, kain hangus dan jalur magma mempunyai tetapan tersendiri. Empat peta PNG 512 × 512 dibina daripada corak berulang asli untuk butiran permukaan. Salinan asal dalam `textures` mempunyai SHA-256 yang sama dengan imej yang tersimpan di dalam kedua-dua fail model.

| Tekstur | Kegunaan |
|---|---|
| `Wrath_Cinder_skin.png` | Variasi halus pada kulit |
| `Wrath_Silver_filament.png` | Serat perak pada helaian rambut |
| `Wrath_Vesicular_glass.png` | Urat mineral dan permukaan batu |
| `Wrath_Ash_twill.png` | Tenunan kain serta lipatan |

**Cara melaras magma** — Pilih bahan `V01 • lava` dalam Shader Editor. Buka kumpulan `V01 • Magma intensity` dengan Tab. Laraskan nilai `HEAT` daripada 1.0. Nilai 0 mematikan pancaran magma sambil mengekalkan warna dasar dan pencahayaan mata. Pengganda di luar kumpulan ialah 1.75 untuk ember, 5.5 untuk lava, 10 untuk gold dan 18 untuk core. Iris mempunyai saluran berasingan. Kesan cahaya lembut pada render datang daripada nod Fog Glow dalam compositor. Tiada api serangan atau kesan tempur dipasang pada karakter.

## Ujian eksport

Eksport statik menggabungkan salinan sementara mengikut lapan kawasan tanpa mengurangkan jumlah segi tiga. Pengeksport glTF asal mengabaikan faktor warna nod MixRGB. Skrip eksport menukar operasi darab pada salinan sementara kepada nod Mix yang disokong lalu menyemak faktor warna. Fail GLB akhir mempunyai 8 mesh, 74 bahagian lukisan glTF, 26 bahan dan 4 imej PNG terbenam. Tiada kamera, lampu, pentas, armature, animasi atau pautan tekstur luar. Import semula menghasilkan 270,163 verteks akibat pemisahan normal, sempadan UV dan bahan.

Kedudukan ketiga-tiga bucu setiap segi tiga dibundarkan kepada 0.001 mm dan disusun bersama arah lilitan serta indeks bahan. Tandatangan Blender dan GLB adalah sama. Ujian ini tidak menilai persamaan sistem pencahayaan antara pemapar.

- [Geometri, saiz dan bahan Blender](validation/model.json)
- [Struktur GLB dan import semula](validation/preview.json)
- [Padanan setiap segi tiga](validation/triangle_match.json)
- [Sentuhan bahu, lengan dan tangan](validation/contacts.json)
- [Perbandingan lima helaian](VISUAL_COMPARISON.md)
- [Arahan pemulihan](RECOVERY.md)
