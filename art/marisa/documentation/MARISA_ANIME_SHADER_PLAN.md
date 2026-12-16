# 06 · Pelan shader anime untuk Marisa

**Soalan utama.** Apabila penonton beralih dari potret terang ke latar rumput yang gelap, adakah wajah masih halus, rambut masih perak-lavender, kedua-dua pipi berbeza dan emas masih terbaca sebagai logam? Rujuk R02 untuk identiti dan R05 untuk suasana. Semua nilai di bawah ialah rancangan ujian.

## 1 · Bandingkan kaedah

| Kaedah | Kekuatan | Kelemahan dan keputusan |
|---|---|---|
| Dua tona dan normal geometri sahaja | Murah, corak jelas | Perubahan satah hidung serta pipi memecah wajah. Gunakan sebagai kawalan A dan pilihan jauh pada kain. |
| Tiga tona, normal dilukis dan topeng permukaan | Bentuk lembut di kulit sambil mengekalkan blok cahaya jelas | Perlu UV dan arah cahaya stabil. Pilihan B untuk asas produksi. |
| Bayang dilukis terus dan sorotan perspektif terkunci | Potret tetap paling terkawal | Cahaya berputar kelihatan dicat pada kulit. Pilihan C untuk perincian ekspresi wajah dan tepi kain sahaja. |
| Bahan fizikal penuh | Logam bertindak balas dengan mudah | Boleh meratakan bahasa anime, perubahan suasana terlalu tinggi. Hadkan eksperimen kepada respons emas. |

**Laluan disyorkan.** Sediakan rujukan Blender Cycles menggunakan nod pengiraan sendiri dengan output terkawal. Di Godot sediakan ShaderMaterial spatial bebas daripada nod Blender, bermula dengan satu arah cahaya yang boleh dikawal. Gunakan GL Compatibility mengikut projek asal. Uji laluan bercahaya standard berasingan jika interaksi lampu diperlukan kemudian. Bahan unshaded tidak menerima tingkah laku bayang pemandangan secara automatik. Jangan janjikan kesetaraan GLB sahaja.

## 2 · Kontrak data

- Simpan albedo atau palet sRGB dengan nama konsisten, sumber data linear bagi topeng, SDF, normal, ID bahan dan AO. Gunakan source_color bagi tekstur warna yang memerlukannya. Catat kelakuan renderer sebenar, termasuk OUTPUT_IS_SRGB. Uji carta nilai kelabu dan lapan tompok warna dengan pendedahan sama sebelum menilai rupa. Jangan lakukan penukaran gamma dua kali. Pilih transform paparan Blender yang didokumenkan, bermula Standard dengan exposure 0 dan gamma 1, dan semak pemetaan tona Godot.
- UV0 untuk albedo, cetakan dan ciri muka kekal. UV1 glTF (UV2 dalam Godot) bagi koordinat setempat seperti muka dan arah helaian jika diperlukan. Jangan jana UV lightmap di atas data ini. Padankan tanda tangan eksport bagi setiap primitif. Simpan ID diskret secara tetap dalam primitif atau saluran tidak bertapis yang tidak melintasi sempadan segi tiga.
- Cadangan atlas kepala bagi warna mata, tanda dan rambut. Atlas kostum bagi warna gading, ungu, magenta, trim serta jahitan. Peta data linear kain R lipatan, G kilau tepi, B zon logam, A garis dalaman. Peta wajah RGB untuk tiga sudut SDF, A bayang poni lembut awal. Jika topi mengubah bayang penuh, gunakan varian peta bermatriks sama. Catat penggunaan saluran dan syarat mampatan. Elak menumpang data linear pada RGB sRGB tanpa penyahkodan.
- Pastikan topeng tanda tidak terpantul bersama SDF. Dalam Blender dan Godot, jadikan cahaya dari permukaan ke sumber sebagai konvensyen. Kira arah dalam ruang kepala daripada asas putaran tulang kepala semasa, bukan paksi dunia atau akar badan. Jika model dicerminkan semasa import, semak tanda hasil dot dengan ujian lampu KW.

## 3 · Resipi yang akan diuji

**Tiga aras.** Gunakan normal unit N yang sepadan dengan ruang L. Nilai d = dot(N,L). Ambil dua peralihan licin a dan b pada ambang t1 dan t2 dengan lebar terhad mengikut jejak piksel. Campur warna bayang, tengah dan terang menggunakan (1−a), a(1−b), ab. Uji t1 = 0.05 dan t2 = 0.65 sebagai titik mula kain, bukan kunci rupa. Tona bayang diwarnakan, bukan hitam berkelegapan seragam. Tambah kilau terkawal selepas warna asas. Pastikan tepi tidak bergetar apabila cahaya berpusing perlahan.

**Muka.** Reka medan jarak bertanda bagi Marisa sendiri. Ambil kontur bayang pilihan pada cahaya sisi kira-kira 30°, 60° dan 90° dalam ruang kepala. Nilai tengah 0.5 ialah sempadan awal. Interpolasi jarak dahulu kemudian ambang. Pada sudut depan campur kepada peta hadapan lembut, ujian 0° mesti berterusan di kedua-dua tanda azimut. Jika asimetri poni terlalu kuat, pisah peta bayang kiri dan kanan atau gunakan dua topeng poni. Pantulkan koordinat bayang simetri sahaja. Tambah pengaruh elevasi untuk lampu atas dan belakang. Jangan lanjutkan SDF sisi sebagai satu-satunya pencahayaan bagi 180°. Bayang dagu berpaut pada anatomi dan topeng leher. Uji leher dan muka sebagai pasangan supaya tiada garis pemisah mendatar ketika mendongak.

**Mata.** Simpan bentuk kelopak, gelang iris dan pupil dalam asas stabil. Tambah gradien bawah, bintik sekunder dan kilau putih utama melalui topeng berasingan. Nilai emisi terhad kepada pusat kilau jika diperlukan, tanpa bloom sebagai asas. Semak pandangan silang dan tepi apabila satu mata ditutup. Garis kelopak kekal gelap tanpa outline kedua. Tanda pipi boleh teduh bersama kulit tetapi perlu mengekalkan hierarki warna.

**Rambut.** Gunakan kedudukan pada helaian, tangen stabil dan topeng jalur yang dilukis. Bahagian terang melengkung melalui mahkota dengan pecahan kecil setiap kelompok. Akar dan bawah lapisan menuju bayang lila, bukan kelabu. Salurkan jalur rendah frekuensi pada LOD2. Alternatif jalur berasaskan ketinggian dunia ditolak kerana ia terapung bila kepala tunduk. Uji gerak cahaya dan gerak kepala secara berasingan.

**Fabrik.** Kain ungu mengambil dua aras lipatan serta teras terang sempit. Gading menyimpan tepi pic dan lembah lebih tepu daripada kulit. Kunci tenunan ke UV rehat. Petak ialah warna di bawah lapisan teduh yang sama, supaya tepi sel tidak kelihatan sebagai geometri timbul. Mula dengan tekstur ber-mipmap yang dibakar. Alternatif fungsi petak analitik memberi kepadatan berubah tetapi memerlukan penapisan berasaskan terbitan skrin untuk menangani moiré. Uji putaran kamera dan jarak. Apabila sel menghampiri dua piksel, banding mip khusus dengan penapisan biasa. Jika hilang identiti, kemukakan pilihan corak LOD khusus untuk kelulusan. Jangan besarkan corak secara senyap.

**Emas.** Gunakan zon bayang ambar, pita ufuk gelap, pantulan madu lebar dan satu kilau pucat sempit. Pancarkan gradien pada normal dan pandangan setempat, bukan titik statik koordinat model Hana. Uji putaran loceng, tepi pita dan batang kecil. Bukaan hitam berakhir pada alur, tanpa menambah lubang berpoligon pada LOD jauh. Elak gading dan emas sama putih apabila rim magenta aktif.

**Garisan.** Bandingkan selubung normal terbalik terpilih dengan penggelapan tepi berdasarkan sudut pandangan. Selubung memegang bentuk luar tetapi kos gandaan geometri, rekahan dan garis di tengkuk mesti dihitung. Kaedah sudut lebih murah tetapi boleh gagal pada permukaan bertangen dan menghasilkan kontur dalaman berlebihan. Cadangan hibrid menggunakan garis UV untuk mata dan jahitan, selubung terhad di profil rambut atau bahu jika muat bajet, sesuaikan lebar dalam skrin dan pudarkan apabila terlalu jauh. Semak juga tanpa garis. Tiada selubung pada iris, tanda atau pusat muka.

## 4 · Pelajaran yang boleh diaudit daripada Hana

Semua laluan di bawah relatif kepada art/hana pada 42b11caf. Kesan yang pernah berlaku dibezakan daripada risiko yang perlu diuji.

| Bukti | Implikasi untuk Marisa |
|---|---|
| 0033/RESEARCH.md dan 0034/MATERIALS.md dalam experiments | Gunakan kamera dan cahaya tetap semasa menilai pilihan A/B/C. Jana semula peta poni selepas perubahan bentuk. Jangan pindahkan koordinat kepala Hana. |
| PROGRESS.md dan experiments/0034/src/ink.py | Pembetulan pada jahitan tengkuk dan tindihan perisai dengan kain memerlukan pemeriksaan bawah rahang, lapisan dalam, jahitan serta trim di samping siluet. |
| experiments/0034/inspection/README.md | 26 dan 27 lengkung tanpa UV yang diminta. 204/1616 sudut setiap kolar melebihi V=1. Sahkan UV selepas penukaran lengkung dan ujian wrap, termasuk kelim yang sangat kecil. |
| experiments/0035/AUDIT.md dan 0035.1/003 | 15 silang dalaman pada Low mekanik dan empat sentuhan kontur neutral sebelum pembetulan. Banding BVH setiap LOD. Kekalkan sempadan kelopak, telinga dan akar helaian ketika mengurang. |
| experiments/0035/AUDIT.md | 11 daripada 18 pasangan di luar julat ekspresi gagal dalam audit itu. Hadkan kumpulan kawalan sebelum menulis pose dan uji keadaan tidak sah. Jangan salin formula muka statik Hana ke semua bentuk Marisa. |
| experiments/0035/mobile/hana.gdshader | Kod menggunakan unshaded, koordinat kedudukan setempat, ambang ketinggian untuk rambut dan rahang, swatch UV serta tekstur luar. Gantikan andaian saiz tetap dengan ruang tulang dan UV rehat. Pengeksport Hana menggabungkan geometri statik, tiada kontrak kulit humanoid. |
| experiments/0035.1/005 dan 006 | Perubahan jubah boleh terlihat ketika pertukaran. Pin bentuk utama tabard dan siluet LOD. Gunakan ujian sumber dikongsi, parameter pelakon berasingan dan pemulihan fail sebagai pola ujian makmal sahaja. |

## 5 · Bukti yang diperlukan sebelum kelulusan shader

Ambil sudut sama dengan cahaya depan, ±30°, ±60°, ±90°, belakang, elevasi tinggi dan rim dimatikan. Simpan albedo sahaja, topeng, normal, tona tanpa garis dan hasil penuh. Buat tiga jujukan berasingan dengan kamera, cahaya atau kepala sahaja bergerak. Banding muka dan nilai emas antara Blender dan Godot pada saiz paparan sama. Ciri yang berubah tanpa punca fizikal, kilau terlepas, warna terbalik dan garisan putus direkod sebagai kecacatan. Semua kerja ini menunggu mandat fasa kemudian.

## Risiko eksport khusus

UV muka simetri tidak sesuai untuk tanda bersisi. Uji dengan peta KW/KiW berlabel, lampu ±45° dan pose kepala bertentangan. Jika perkongsian bahan menyamakan cahaya kepala dua pelakon, asingkan parameter melalui sokongan per-instance renderer sasaran yang disahkan atau gunakan bahan tempatan sambil berkongsi tekstur. Jangan ubah sumber kongsi untuk seorang pelakon. Semak normal selepas blend shape, tangen selepas belahan UV, culling selepas pertukaran paksi, dan mip tanpa mampatan sebelum menyalahkan tekstur apabila warna atau kedudukan berubah.
