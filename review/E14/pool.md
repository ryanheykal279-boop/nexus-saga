# E14 · Penggunaan semula objek

[Log 33 semakan](pool.log) · [Skrip](../../tests/e14/pool.gd)

Semua 33 semakan lulus dalam Godot 4.7.2 headless. Ujian menggunakan objek permainan sebenar dan memeriksa bilangan instans, identiti rekod dan hayat nod. Ia tidak mengukur FPS atau masa GPU.

| Komponen | Tingkah laku |
|---|---|
| Minion | Nod E13 digunakan semula mengikut jenis dan pasukan. Bahagian asal minion yang kelihatan dikumpulkan mengikut mesh dan pasukan dalam MultiMesh. Dalam ujian 36 minion melee, 32 daripadanya menghantar 128 bahagian melalui tiga kumpulan. Empat selebihnya menggunakan mesh individu. |
| Kesan hentaman | Minion yang terkena serangan menggunakan lapisan asal secara berasingan sehingga kesan reda. Mesh gantian dan bahan pasukan tersuai mengekalkan laluan individu. Kedudukan sasaran serangan, keadaan sorotan dan paparan mesh dibersihkan apabila nod dikembalikan. |
| Projektil | Sehingga 16 rekod tamat disimpan untuk penggunaan seterusnya. Ujian 21 peluru aktif mengesahkan had simpanan tidak menggugurkan peluru hidup. Rujukan sasaran diputuskan selepas pengendali hentaman selesai. |
| Kesan arena | Sehingga 192 sentuhan tanah berkongsi satu kumpulan. Instans visual arena dan rekod serpihan digunakan semula. Had 16 peristiwa serpihan serentak dan 192 objek kesan individu mengehadkan paparan ketika padat. Peraturan kerosakan tidak bergantung pada bilangan kesan. |
| Mirror Feint | Klon sedia ada masih menggunakan rig berasingan. Pemprosesan berhenti ketika klon tersembunyi. Ujian menyemak kemunculan, keadaan selepas letupan dan pelepasan klon apabila scene dimusnahkan. |
| Kemahiran | Dua aliran geometri sementara digunakan semula. Susunan UV dan indeks bagi bulatan di tanah dikongsi mengikut bilangan pecahan grid. Kawasan serangan dan masa kekal. Tetapan VFX menukar ketumpatan hiasan dan memperbaharui grid aktif sekali apabila tahap berubah. |

Keadaan ujian gabungan mahkota, Carnival dan letupan menghantar 154, 173, 193 dan 229 kuad masing-masing pada Low, Medium, High dan Ultra. Angka ini merangkumi kuad reben dan lapisan cahaya. Ia bukan jumlah sistem zarah bebas atau draw call.

Jalankan dari akar projek dengan `godot --headless --quit-after 200 --script tests/e14/pool.gd`. Pastikan `E14 POOL checks=33 failures=0` muncul tanpa ralat. Sahkan kepadatan, tindak balas sentuhan, penukaran tahap grafik dan penggunaan memori perlawanan panjang pada telefon ARM64 sebelum membuat kesimpulan prestasi.
