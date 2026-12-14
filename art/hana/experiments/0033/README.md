# Hana · Pemulihan Fasa 003.3

**14 Disember 2026 · NEOFRAME STUDIO · HANA_001 · Menunggu semakan founder**

[Potret mekanik dan kawalan 003.2](review/mechanic.jpg) · [Bertopeng dan kawalan 003.2](review/masked.jpg) · [Sanggul](review/hair.jpg) · [Cahaya pada wajah](review/mechanic-light.jpg) · [Cahaya pada hud](review/masked-light.jpg)

![Hana dalam tiga pendekatan dari kiri ke kanan, A, B dan C](review/overview.jpg)

## Bukti dan fail suntingan

| Pendekatan | Mekanik | Bertopeng | Audit JSON |
|---|---|---|---|
| A · Cel bersih · c01660a | [Blender](A/mechanic.blend) | [Blender](A/masked.blend) | [Mekanik](A/mechanic.json) · [Topeng](A/masked.json) |
| B · Tiga tona · 3e9226a | [Blender](B/mechanic.blend) | [Blender](B/masked.blend) | [Mekanik](B/mechanic.json) · [Topeng](B/masked.json) |
| C · Ilusi lukisan tangan · 0f2f827 | [Blender](C/mechanic.blend) | [Blender](C/masked.blend) | [Mekanik](C/mechanic.json) · [Topeng](C/masked.json) |

Setiap direktori [A](A), [B](B) dan [C](C) mengandungi 13 PNG Cycles. Kedua-dua varian mempunyai pandangan depan, tiga suku, profil, dua perubahan cahaya dan bingkai bahu. Mekanik turut mempunyai pandangan sanggul. Enam [potret kawalan](control) berasal daripada master 003.2 di commit `b1adc9e790aa7c85107ae17c57d7e18325de5eff`. Semua 45 PNG menggunakan 1024 × 1024 piksel dan lapan sampel setiap piksel. [Petikan log Cycles](review/cycles.txt) merekodkan render terdahulu. Tiada render diulang semasa pemulihan.

Kamera ortografik potret meliputi 44 cm pada aras 151.4 cm. Sudut depan 0°, tiga suku −37° dengan dongakan kamera 1°, profil 90° dan sanggul 144°. Bingkai bahu meliputi 60 cm. Ujian cahaya mengekalkan kamera hadapan, dengan azimut dari kiri pemerhati 32°, kanan 32° dan kanan 72°. Ketiga-tiga gaya berkongsi geometri asas eksperimen. Perbandingan terhadap 003.2 merangkumi perubahan geometri dan bahan serentak.

## Perbandingan dengan ilustrasi founder

Anchor A (1000950631.png) dan B (1000951644.png) mengatasi tiga helaian tambahan untuk kostum, wajah dan belakang. Kelima-lima ilustrasi dapat dilihat dalam mesej terdahulu. Fail sumber tidak tersedia dalam workspace untuk diarkib atau diberikan SHA-256. Penilaian ini berdasarkan pemerhatian visual. Tiada perbandingan piksel atau skor kesamaan.

- **A** menggantikan bayang lembut pada hidung 003.2 dengan tanda pendek dan tepi rahang yang jelas. Mata ambar dan belahan rambut menyerupai Anchor A, tetapi pipi rata dan hidung sukar dibaca dari depan. Visor V jelas, sementara bidang hud dan gangsa lebih rata daripada Anchor B.
- **B** menambah bayang kedua, kilauan terputus pada rambut dan jalur pantulan gangsa. Pipi lebih berbentuk daripada A. Cahaya kanan 72° menghasilkan jalur bayang ketara dekat mata dan mulut. Rambut lebih berkilat daripada Anchor A dan pantulan perisai lebih sekata daripada logam lusuh Anchor B.
- **C** menggunakan garis berubah lebar, lorekan pipi dan tekstur pigmen. Kain berlipat lebih jelas daripada 003.2. Lorekan pipi lebih ketara daripada Anchor A dan tekstur hud boleh mengganggu bacaan lipatan halus Anchor B pada skala kecil.

Ketiga-tiga profil masih menunjukkan helaian melintasi mata. Sanggul lebih padat dan kurang berjurai daripada Anchor A. Bukaan hud dan visor lebih simetri daripada Anchor B. Perbezaan A, B dan C agak halus pada paparan kecil. Semakan ini meliputi kepala dan bahu sahaja. Founder belum memilih gaya atau meluluskan rupa akhir.

## Pelaksanaan dan batasan

[Nota kajian dan sumber](RESEARCH.md) · [Kod eksperimen](src) · [Semakan fail Blender](review/reopen.txt)

Salinan mekanik menggunakan kontur mata, kening, bibir, hidung dan rahang setempat serta rambut tersapu ke sanggul rendah. Sapuan jubah mengikut segi tiga kain. Peta wajah menggunakan jarak bertanda ke tiga garis bayang pada 32°, 64° dan 92°, normal tersuai dan bayang rambut yang disampel daripada mesh. Lima peta data linear dibungkus dalam setiap fail mekanik. Topeng menggunakan bahan prosedur. Garis luar ialah selubung terbalik berasingan.

Dalam percubaan terdahulu, bayang dahi diselaraskan dengan rambut dan kesan peta muka di belakang telinga dikurangkan. Arah cahaya dikawal melalui kumpulan nod dan fungsi `npr.light`. Memutar lampu sahaja tidak menyegerakkan semua bahan. Topeng bayang rambut dan selubung perlu disemak semula jika bentuk berubah. Tiga arah cahaya pegun tidak membuktikan kestabilan ketika bergerak. Shader Godot dan prestasi Android belum diuji dalam fasa ini.

| Ukuran setiap gaya | Mekanik | Bertopeng |
|---|---:|---:|
| Objek keseluruhan termasuk kamera dan lampu | 297 | 280 |
| Mesh / lengkung tanpa selubung | 172 / 92 | 162 / 107 |
| Bucu / segi tiga selepas penilaian tanpa selubung | 110,408 / 194,410 | 76,347 / 138,970 |
| Objek selubung / segi tiga tambahan | 31 / 64,900 | 9 / 18,644 |
| Bahan digunakan | 69 | 55 |
| Tepi sempadan | 23,842 | 12,380 |
| Pasangan segi tiga bertindih antara komponen berasingan dalam objek sama | 29,765 | 1,623 |

Audit terdahulu tidak menemui bucu terasing, tepi dikongsi lebih dua muka, segi tiga di bawah 10⁻⁸ cm² atau pertindihan dalam komponen bersambung bagi geometri utama. Tepi terbuka termasuk helaian dan sapuan. Pertindihan antara komponen masih wujud. Audit ini tidak menjamin semua lapisan bebas tembusan. Setiap mekanik mempunyai Basis, Focused, Determined, Calm, Blink dan Mouth. Kesemua 51 keadaan individu bagi setiap fail lulus ujian kontur. Kombinasi serentak dan deformasi rangka belum dinilai.

## Rekod pemulihan

GitHub dan workspace bermula pada `0f2f827`. Kesemua 210 entri manifest asal sepadan. Commit `e9769954651dd68d9887cb026ded1d9a5b761140` menyimpan sembilan fail belum dijejaki yang merangkumi enam helaian JPEG, petikan log, skrip susun atur dan pemeriksa set, bersama tiga arkib berikut.

| Arkib | Kandungan, selain manifest dalaman |
|---|---|
| [passes.zip](recovery/passes.zip) | 56 fail termasuk tiga draf Blender mekanik dan 34 PNG ujian |
| [studies.zip](recovery/studies.zip) | 54 fail kajian wajah, rambut dan jubah termasuk 19 PNG |
| [evidence.zip](recovery/evidence.zip) | Lapan log audit dan render serta tujuh JPEG semakan |

Ketiga-tiga ZIP lulus CRC dan SHA-256 dalaman. Skrip sementara di dalam ZIP menyimpan laluan sesi lama. Gunakan fail A/B/C di atas untuk semakan. Blender 4.3.2 membuka enam eksperimen, empat master terdahulu dan tiga draf dengan skrip automatik dimatikan. Laluan draf dalam log pembukaan dipadankan kepada arkib selepas semakan. Tiada fail Blender ditulis semula.

Dari direktori ini, jalankan semakan baca sahaja berikut untuk menyemak audit terhadap fail, cap jari geometri, peta dan 45 PNG serta manifest seluruh Hana.

```sh
python3 src/check_set.py
(cd ../.. && sha256sum --check --quiet SHA256SUMS)
```

Tiada penggunaan Git LFS, perkhidmatan berbayar atau GitHub Actions. Tiada kos tambahan yang dikenal pasti. Baki bil sebenar tidak dapat disahkan. Kerja dihentikan untuk semakan founder.
