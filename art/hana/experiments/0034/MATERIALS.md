# Hana · Bahan 003.4

Build ini menggabungkan modul 003.3 B dan C dalam Cycles. Skrip memuat master refined yang dilindungi SHA-256, menggunakan semula pembentukan bahu 003.3, kemudian menggunakan modul setempat untuk wajah, rambut, bayang, dakwat dan bahan. Peta raster dibina dengan kod daripada kontur yang ditentukan secara manual dan ujian sinar pada rambut sebenar. Tiada lapisan ilustrasi founder dalam render.

| Bahagian | Keputusan dalam Blender | Jika diluluskan untuk Godot |
|---|---|---|
| Wajah dan leher | UV FacePlan, normal tersuai, campuran jarak bertanda 32°, 64° dan 92° sebelum ambang. Refleksi U mengikuti arah cahaya. Tiga peta bayang rambut disimpan dalam saluran satu tekstur. Sapuan kelopak, pipi, hidung, rahang dan klavikel diasingkan. | Kekalkan UV dan normal. Sampel peta linear, termasuk SDF berpusat pada 0.5 dengan julat ±8 cm. Tukar arah cahaya kepada ruang kepala. |
| Mata | Pigmen ambar dan tepi gelap pada geometri mengikut kelopak. Sapuan keemasan di bawah pupil, putih kecil di atas dan bayang iris atas. | Pindahkan pigmen ke atlas dan gabungkan secara eksplisit dengan pencahayaan mata. |
| Rambut | Tona ungu gelap, jalur melengkung mengikut mahkota dan sapuan tirus di permukaan setiap kelompok. | Bakar topeng dan koordinat rehat bagi mengelakkan sorotan terapung semasa bergerak. |
| Kain | Tiga aras utama, bayang tambahan pada lipatan dalam, sapuan arah serat, tepi terang terputus dan oklusi setempat. | Bakar oklusi dan sapuan permukaan. Hadkan sampel prosedur mudah alih. |
| But dan kulit | Serat lebih pendek, pantulan sempit dan jahitan berasingan. | Pisahkan kilau kulit daripada kain melalui topeng bahan. |
| Gangsa | Palet umber, tembaga dan madu, pantulan ufuk, jalur terpecah, calar halus dan tepi haus. | Bina semula dengan normal, arah pandangan, arah cahaya dan topeng haus. |
| Topeng dan visor | Satah logam kelabu gelap menerima pantulan ambar daripada celah visor. Teras memancar dan menggunakan Fog Glow. | Asingkan emisi dan semak semula bloom pada peranti. |
| Garis luar | Salinan permukaan terpilih diterbalikkan. Lebar ikut arah normal dan ruang pada tepi. Hanya salinan kulit dipermudah. Percubaan mengurangkan selubung kain menghasilkan tanda bersegi pada bahu dan dibatalkan. | Semak kos geometri tambahan dan orientasi culling. Lebar dunia tidak menjamin lebar piksel tetap. |

Gunakan Rendered dalam Cycles. Nod Emission memaparkan hasil pengiraan tona. Kumpulan **Hana | Light in head space** perlu disegerakkan dengan lampu melalui fungsi `npr.light`. Tiga arah sahaja diuji. Koordinat prosedur bergantung pada kedudukan rehat. Jika bentuk atau rambut diubah, bina semula selubung dan bayang. GLB tidak mengekalkan rangkaian nod ini secara automatik. Tiada pengesahan Godot atau Android dilakukan.

## Harimau Malaya · E

Tiga kepingan gangsa menggunakan koordinat Weave untuk pantulan nipis pada kedua-dua bibir plat dan tekstur prosedur pada tompok ketukan. Lampu spekular dikecilkan kepada jalur pecah mengikut normal dan arah kamera. UV CowlBias mengukur jarak dalam unit grid dari bukaan hud untuk mengawal lelasan tepi dan sapuan tirus. Kedua-duanya memerlukan pengiraan shader yang setara atau baking jika dipindahkan. Atlas Indigo berukuran 1024 × 2304 setiap master. Saluran merah mengawal lipatan, hijau lelasan dan biru garis gelap. [Semakan UV F](inspection/README.md) merekodkan kelim dan kolar yang belum dijamin bebas pengulangan.

F mengekalkan tiga azimut potret dan menambah cahaya belakang untuk memeriksa lipatan belakang dan sanggul. Kumpulan Studio hanya diaktifkan untuk dua kamera pentas. Tahap 0.31 digunakan untuk hud dan 0.92 untuk mekanik selepas pratonton pertama menghasilkan jalur terlalu terang di dalam hud. Semua pencahayaan ini hanya diuji dalam Cycles.
