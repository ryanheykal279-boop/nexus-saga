# NEXUS SAGA · Hana · Fasa 003.5
**NEOFRAME STUDIO · HANA_001 · Sincerity · Prototaip 3D mudah alih**

Kelapan-lapan model memenuhi had geometri. [Perbandingan MOBA](review/03-moba.jpg) memperlihatkan siluet, manakala [potret](review/02-face.jpg) memperlihatkan kehilangan butiran. Angka prestasi di bawah hanya untuk Cloud. **Menunggu keputusan founder tentang kompromi visual.**

[![Lima tahap bagi kedua-dua varian Hana](review/01-figure.jpg)](review/01-figure.jpg)

## Bukti untuk semakan

- Blender Cycles 4.3.2 · [Seluruh badan](review/01-figure.jpg) · [Mata, rambut dan visor](review/02-face.jpg) · [Pandangan atas](review/03-moba.jpg) · [Perisai](review/04-bronze.jpg) · [35 PNG asal](renders/)
- Godot 4.7.2 · [Perubahan arah cahaya](review/05-godot.jpg) · [1, 5 dan 10 karakter](review/06-crowd.jpg) · [Empat LOD](review/07-godot-lod.jpg) · [18 tangkapan dan log](godot-proof/)
- [Projek Godot berasingan](mobile/README.md) · [Shader](mobile/hana.gdshader) · [Had dan statistik teknikal](AUDIT.md) · [24 ukuran](frames.csv) · [Log Godot](bench.log) · [Manifest](../../SHA256SUMS)

## Muat turun

Bilangan segi tiga termasuk semua geometri yang kelihatan. Master menggunakan selubung luar. LOD menggunakan garisan dalam shader tanpa segi tiga tambahan. Kesemua fail GLB mempunyai satu mesh, satu permukaan dan satu bahan. Gunakan projek mobile untuk gaya anime. Penampil glTF biasa hanya menggunakan palet asas.

| Tahap | Had | Mekanik | Harimau Malaya |
|---|---:|---|---|
| V1.0 | — | [245,428](../0034/mechanic_0034.blend) | [155,554](../0034/masked_0034.blend) |
| Showcase | 80,000 | 78,113 · [Blender](mechanic/showcase.blend) · [GLB](mobile/models/mechanic_showcase.glb) | 76,734 · [Blender](masked/showcase.blend) · [GLB](mobile/models/masked_showcase.glb) |
| High | 35,000 | 34,175 · [Blender](mechanic/high.blend) · [GLB](mobile/models/mechanic_high.glb) | 34,133 · [Blender](masked/high.blend) · [GLB](mobile/models/masked_high.glb) |
| Medium | 20,000 | 19,463 · [Blender](mechanic/medium.blend) · [GLB](mobile/models/mechanic_medium.glb) | 19,372 · [Blender](masked/medium.blend) · [GLB](mobile/models/masked_medium.glb) |
| Low | 10,000 | 9,714 · [Blender](mechanic/low.blend) · [GLB](mobile/models/mechanic_low.glb) | 9,734 · [Blender](masked/low.blend) · [GLB](mobile/models/masked_low.glb) |

## Penilaian visual

Dalam Cycles, setiap lajur menggunakan lampu dan kamera yang sama termasuk kawalan V1.0. Medan ortografik badan 190 cm, potret 44 cm, bahu 56 cm dan pandangan atas 175 cm pada azimut 37° dan elevasi 48°. Tinggi 800 px, enam sampel. Helaian menggunakan keseluruhan imej tanpa retouching. Tangkapan Godot dinilai berasingan kerana bahan dan kamera berlainan.

- **Mekanik.** Showcase mengekalkan iris ambar, belahan rambut, sanggul dan cincin. Helaian terlepas lebih jarang. High masih mengekalkan banyak garis lipatan. Pada Medium dan Low, leher dan hujung rambut semakin bersegi. Low kehilangan garisan lipatan bahu dan beberapa jahitan serta tali but. Jangan gunakan Low untuk potret.
- **Harimau Malaya.** Visor V dan tiga jalur bahu kekal. Medium dan Low kehilangan kelim, paku dan tepi halus. Pada sudut atas, hud menyembunyikan kebanyakan visor seperti pada master. Jalur gangsa lebih berguna untuk mengenali varian ini.
- **Godot.** Peta muka menggerakkan sempadan bayang apabila azimut lampu berubah. Sorotan rambut dan warna visor jelas. Tepi jubah dan logam lebih rata daripada Cycles. Jalur pantulan gangsa lebih ringkas. Garisan pada sudut tangen boleh hilang atau menebal. Tiada bukti kestabilan dalam gerakan.
- [Pertindihan siluet](silhouette.csv) membandingkan topeng objek dengan V1.0. Dalam kamera MOBA, julat IoU ialah 0.97000–0.99369 bagi mekanik dan 0.98343–0.99661 bagi Harimau Malaya. Kaedah menggunakan perbezaan maksimum saluran RGB melebihi 35 daripada piksel latar penjuru kiri atas, kemudian luas persilangan dibahagi luas gabungan. Ia tidak mengukur ketepatan wajah, tekstur atau nilai artistik.

## Prestasi Cloud

[![Perbandingan model sebenar dalam Godot](review/07-godot-lod.jpg)](review/07-godot-lod.jpg)

960 × 640, OpenGL Compatibility, Mesa llvmpipe pada CPU, Xvfb, tanpa arena, animasi atau AI. Setiap sel menunjukkan **FPS / ms per bingkai**.

| Varian | Tahap | 1 | 5 | 10 |
|---|---|---:|---:|---:|
| Mekanik | Showcase | 46.8 / 21.36 | 10.3 / 97.06 | 5.8 / 171.02 |
| Mekanik | High | 80.0 / 12.50 | 27.1 / 36.97 | 14.6 / 68.45 |
| Mekanik | Medium | 124.5 / 8.03 | 36.3 / 27.54 | 22.2 / 45.07 |
| Mekanik | Low | 154.0 / 6.49 | 51.9 / 19.25 | 35.3 / 28.34 |
| Harimau Malaya | Showcase | 42.4 / 23.60 | 13.5 / 73.87 | 7.1 / 140.24 |
| Harimau Malaya | High | 78.8 / 12.69 | 26.1 / 38.27 | 14.5 / 69.11 |
| Harimau Malaya | Medium | 81.4 / 12.28 | 38.9 / 25.70 | 23.0 / 43.39 |
| Harimau Malaya | Low | 114.6 / 8.73 | 63.7 / 15.69 | 34.2 / 29.23 |

Godot mengukur 1, 5 dan 10 draw calls untuk 1, 5 dan 10 salinan. Dalam semua 24 keadaan bilangan primitif sepadan dengan segi tiga GLB × jumlah salinan. Panggilan berasingan bagi setiap karakter kekal. Tiada ujian MultiMesh.

**Batas keputusan.** Hanya Low melebihi 30 FPS dengan 10 karakter dalam sesi ini. Masa tidak termasuk muatan awal. Tiada keputusan Android fizikal, haba, bateri, pertukaran LOD automatik, rig atau gameplay. Pemilihan LOD bagi permainan sebenar masih terbuka.

## Pembangunan boleh diulang

Gunakan Blender 4.3.2 dengan NumPy terbina. Python 3 bersama NumPy dan Pillow untuk pengesahan, ImageMagick dengan DejaVu untuk helaian. Godot perlu paparan OpenGL yang berfungsi. Jalankan dari direktori ini pada klon bersih.

```bash
./verify.sh
python3 metrics.py
```

Untuk pembinaan semula gunakan direktori kerja berasingan. generate.sh mengekalkan model yang sudah ada. Pindahkan salinan LOD sedia ada keluar daripada direktori pembinaan sebelum membina semula. Simpan master 003.4 pada laluan asal.

```bash
for hero in mechanic masked; do
  blender -b -t 4 --factory-startup --disable-autoexec "../0034/${hero}_0034.blend" --python-exit-code 1 -P baseline.py
  ./generate.sh "$hero" showcase high medium low
done
blender -b --factory-startup --disable-autoexec ../0034/mechanic_0034.blend --python-exit-code 1 -P morph.py
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P quality.py -- quality.json
./export.sh
python3 verify_glb.py > glb.json
./render.sh
godot --path mobile --audio-driver Dummy -- --proof "$PWD/godot-proof"
godot --path mobile --audio-driver Dummy -- --bench "$PWD/frames.csv"
python3 plates.py
python3 metrics.py
```

render.sh melangkau PNG yang sudah wujud. Gunakan direktori hasil kosong untuk render baharu. Periksa [catatan audit](AUDIT.md) sebelum membuat keputusan.
