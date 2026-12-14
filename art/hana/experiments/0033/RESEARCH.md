# Hana · Kajian bayang, warna dan garisan anime

**Fasa 003.3 · 14 Disember 2026 · Panduan eksperimen**

Anchor A menentukan wajah, rambut dan penyamaran mekanik. Anchor B menentukan hud, visor dan perisai. Guilty Gear Strive, Granblue Fantasy Versus Rising, Genshin Impact dan Wuthering Waves menjadi penanda aras visual. Kajian ini merujuk kepada dokumentasi dan kod awam. Teknik dalaman khusus setiap permainan tidak dapat disahkan daripada imej akhir.

## Cara membaca perbandingan

| Pendekatan | Persoalan artistik | Tanda kelemahan yang perlu diperiksa |
|---|---|---|
| A · Cel anime bersih | Bolehkah dua tona memisahkan pipi, hidung dan rahang sambil mengekalkan pandangan mata? | Hidung hilang apabila wajah berpusing atau pipi menjadi rata. |
| B · Render permainan anime | Adakah tona ketiga dan kilauan terpilih membantu membezakan rambut, kulit dan gangsa? | Pantulan putih luas pada kulit atau rambut kelihatan seperti plastik. |
| C · Ilusi lukisan tangan | Bolehkah bentuk bayang yang dilukis dan hujung garisan tirus mengekalkan ekspresi dari sisi? | Tanda pada pipi meluncur, garis luar bertindih atau corak rambut kelihatan berulang. |

Bandingkan A, B dan C pada sudut kamera serta arah cahaya yang sama. Untuk memeriksa kestabilan, tahan cahaya tetap ketika kamera berubah, kemudian tahan kamera tetap ketika cahaya berubah. Bandingkan letak bayang dengan sudut mata, hujung hidung dan bawah dagu. Jika geometri turut berubah sejak 003.2, perbezaan hasil dengan baseline merangkumi bentuk dan bahan. Beberapa imej pegun hanya membuktikan rupa pada sampel tersebut.

## Bayang muka dan arah normal

[Contoh pencahayaan cel Colin Leung](https://github.com/ColinLeung-NiloCat/UnityURPToonLitShaderExample/blob/master/SimpleURPToonLitOutlineExample_LightingEquation.hlsl) mengenakan ambang pada hasil darab titik antara normal permukaan dan arah cahaya, kemudian mengehadkan kesannya pada wajah. Di muka Hana, perubahan normal yang mendadak di tepi hidung boleh menghasilkan tompok kecil yang lebih menonjol daripada bentuk mata. Normal tersuai boleh mengumpulkan pipi dan dahi ke dalam bidang cahaya yang lebih luas. Kekalkan bentuk sebenar hidung untuk profil. Perubahan normal sahaja tidak mengubah siluet.

**Medan jarak bertanda atau SDF.** Untuk topeng bayang binari, kira jarak ke kawasan cerah ditolak jarak ke kawasan gelap. Dengan konvensyen ini nilai positif menunjukkan bayang. Kontur sifar memisahkan kedua-dua kawasan. Simpan julat jarak dan kedudukan sifar semasa mengekod tekstur. Gunakan peralihan sempit di sekitar kontur untuk mengawal tepi. Lihat [pengiraan jarak Euclidean bertanda](https://github.com/xht8723/Anime-SDF-Gen/blob/ec7a1cd3a0ddfdb0c1fbae5c66ec2750b091961b/anime_sdf_gen/core/distance.py#L48-L76) dalam Anime SDF Gen.

**Peta ambang sudut.** Pelukis boleh menetapkan garis bayang bagi beberapa arah cahaya. SDF membantu interpolasi sempadan antara lukisan tersebut. Jika hasil akhir menyimpan sudut apabila setiap piksel bertukar daripada terang kepada gelap, unit teksturnya ialah ambang arah. [Fungsi pembacaan ambang](https://github.com/xht8723/Anime-SDF-Gen/blob/ec7a1cd3a0ddfdb0c1fbae5c66ec2750b091961b/anime_sdf_gen/core/thresholds.py#L10-L24) memperlihatkan perbezaan ini. Simpan topeng sebagai data linear. Tentukan sisi cahaya relatif kepada paksi kepala dan semak sambungan apabila cahaya melalui tengah dahi. Apabila cahaya hampir tegak, arah mendatar sukar ditentukan. Gunakan keadaan neutral yang stabil.

## Warna, tekstur dan garisan

- **Dua atau tiga tona.** Pilih warna terang, bayang pertama dan, jika perlu, bayang dalam secara berasingan. Satu ambang memisahkan dua tona. Dua ambang memberikan tiga tona. Lembutkan hanya jalur peralihan yang diperlukan. Dokumentasi Unity Toon Shader menerangkan [palet dan peta kedudukan bayang](https://github.com/Unity-Technologies/com.unity.toonshader/blob/a04621d8ea682de3a0ae760c12e150d76430992d/com.unity.toonshader/Documentation~/Basic.md) serta [ambang dan lebar peralihan](https://github.com/Unity-Technologies/com.unity.toonshader/blob/a04621d8ea682de3a0ae760c12e150d76430992d/com.unity.toonshader/Documentation~/ShadingStepAndFeather.md).
- **Tekstur lukisan tangan.** Dalam UV, asingkan warna asas daripada topeng yang mengawal bayang kelopak, bawah rambut dan pertemuan lipatan jubah. Cat bentuk besar dahulu. Jika menggunakan topeng yang dibina melalui kod atau jalur geometri, nyatakan asalnya dengan tepat. Kekalkan sorotan iris kecil agar cincin ambar masih terbaca.
- **Kilauan rambut dan gangsa.** [Topeng kilauan](https://github.com/Unity-Technologies/com.unity.toonshader/blob/a04621d8ea682de3a0ae760c12e150d76430992d/com.unity.toonshader/Documentation~/Highlight.md) mengehadkan kawasan yang menerima pantulan. Arahkan sapuan pendek mengikut lengkung rambut, tinggalkan ruang gelap antara kelompok dan asingkan jalur terang pada gangsa daripada kain kusam. [Angel Ring](https://github.com/Unity-Technologies/com.unity.toonshader/blob/a04621d8ea682de3a0ae760c12e150d76430992d/com.unity.toonshader/Documentation~/AngelRing.md) menunjukkan pendekatan alternatif dengan UV kedua dan kilauan yang kekal pada kedudukan tertentu dalam pandangan kamera. Uji pada profil agar kilau tidak kelihatan terapung.
- **Garis luar berubah lebar.** Kaedah *inverted hull* mengembangkan salinan permukaan mengikut normal dan memaparkan bahagian belakangnya untuk membentuk kontur. [Peta lebar garisan](https://github.com/Unity-Technologies/com.unity.toonshader/blob/a04621d8ea682de3a0ae760c12e150d76430992d/com.unity.toonshader/Documentation~/Outline.md) membolehkan dakwat lebih halus di dagu dan lebih tegas pada rambut. Elakkan salutan kedua pada iris, bulu mata dan helaian halus. Periksa ruang sempit di telinga, bawah dagu dan celah kolar. Normal untuk mengembangkan kontur boleh berbeza daripada normal yang menentukan bayang pipi.

## Blender 4.3.2 dan pemindahan kemudian ke Godot 4.7

| Perkara | Blender | Keperluan Godot apabila integrasi diluluskan |
|---|---|---|
| Tona dan bayang | Dalam Cycles, gabungkan normal, arah cahaya, ambang warna dan Emission. [Shader to RGB](https://github.com/blender/blender/blob/v4.3.2/source/blender/nodes/shader/nodes/node_shader_shader_to_rgb.cc) dikhususkan untuk EEVEE. | Bina semula pengiraan dalam shader spatial. Jika menggunakan `unshaded`, tentukan arah cahaya secara eksplisit dalam `fragment()`. Jika menggunakan `light()`, pastikan semua vektor dalam ruang yang seragam. |
| Normal, UV dan topeng | [API normal tersuai](https://github.com/blender/blender/blob/v4.3.2/source/blender/makesrna/intern/rna_mesh_api.cc#L280-L302) menerima normal mengikut bucu atau sudut muka. Tetapkan tekstur data sebagai Non-Color. | Semak normal, UV dan warna bucu selepas import. Gunakan [`source_color`](https://github.com/godotengine/godot-docs/blob/4.7/tutorials/shaders/shader_reference/shading_language.rst) untuk warna sRGB. Kekalkan SDF dan topeng linear tanpa penukaran warna sRGB. |
| Garisan | [Solidify](https://github.com/blender/blender/blob/v4.3.2/source/blender/makesrna/intern/rna_modifier.cc#L5424-L5469) menyediakan ketebalan dan kawalan kumpulan bucu. Dalam Cycles, tapis sisi yang dipaparkan melalui bahan pada selubung kedua. | Untuk selubung yang kekal berorientasi ke luar, gunakan `cull_front` pada [laluan bahan kedua](https://github.com/godotengine/godot-docs/blob/4.7/classes/class_material.rst). Periksa susunan lukisan dan kos tambahan pada peranti sebenar. |

[Spesifikasi glTF 2.0](https://github.com/KhronosGroup/glTF/blob/main/specification/2.0/Specification.adoc) mentakrifkan atribut mesh dan bahan standard. Simpan juga aturan palet, julat SDF, orientasi kepala serta unit ketebalan garisan supaya graf shader boleh dibina semula. [Dokumentasi shader spatial Godot 4.7](https://github.com/godotengine/godot-docs/blob/4.7/tutorials/shaders/shader_reference/spatial_shader.rst) mengingatkan bahawa `light()` tidak berjalan jika `vertex_lighting` atau Force Vertex Shading aktif. Semak tetapan eksport mudah alih sebelum menganggap hasil Blender boleh dikekalkan pada Android.

Semua pautan merujuk kepada sumber primer bagi teknik atau API masing-masing. Contoh komuniti digunakan untuk memahami algoritma. Cadangan pemindahan ke Godot masih memerlukan pengesahan dalam enjin selepas kelulusan founder.
