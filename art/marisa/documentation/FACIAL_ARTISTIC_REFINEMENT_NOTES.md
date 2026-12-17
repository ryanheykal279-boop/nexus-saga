# MARISA_001 · 002C · Kajian tatapan dan kontur

Buka [PDF perbandingan](../review/002C/MARISA_002C.pdf) bersama R02. Halaman 1 menunjukkan perubahan depan. Halaman 2 dan 3 menguji kesan pemendekan mata jauh. Halaman 4 mengasingkan profil. Halaman 5 menggabungkan tanah liat, jaringan, profil kanan dan siluet. Setiap pasangan menggunakan sudut, cahaya dan pembingkaian 002B yang sama.

## Keputusan seni

- **1000968579.png (R02)** — rujuk Neutral, Smile, Eye Shape & States serta pandangan tanpa topi. Kurangkan kesan terkejut dengan menurunkan tengah lengkung kelopak atas lebih banyak daripada penjuru. Kekalkan mata terbuka dan tatapan ke depan. Kedudukan minimum gelang bukaan kekal 5.83361H. Kelopak atas melindungi lebih banyak bahagian atas iris. Bentuk bujur pupil dan titik kilau dipulihkan selepas ujian awal menunjukkan mampatan.
- **Pandangan 37°** — laras kedalaman sisi luar orbit secara beransur-ansur, tanpa penipuan kamera atau pertukaran mesh mengikut sudut. Lebar dari depan hanya berubah sedikit. Garis atas ditipiskan ke arah hujung. Jalur tambahan Outer flick kini bermula tirus dan menyatu dengan garis atas secara visual. Kekalkan dua bulu halus setiap sisi.
- **Hidung** — licinkan kedalaman bucu sisi secara setempat dan pulihkan sedikit unjuran tengah supaya hidung anime kecil masih terbaca dari sisi. Perubahan terbesar di zon ukur hidung 1.30 mm pada skala kerja.
- **Dagu** — rapat dan angkat sisi bawah dagu tanpa memanjangkan muka. Anjakan maksimum zon dagu 3.53 mm. Sudut senyuman kekal. Di bahagian belakang tempurung, lembutkan peralihan gelang rapat ke gelang luas di atas tengkuk tanpa menambah subdivisi. Anjakan maksimum zon belakang 1.97 mm.
- **1000968538.png (R01)** — gunakan siluet dan nisbah 6.5H. Ukuran model 6.50005H. H ialah unit kerja 0.25 m. **1000968587.png (R05)** hanya panduan mutu. R03 dan R04 ditangguhkan. Aset rujukan asal kekal di luar Git dan ZIP.

## Pengukuran pada mesh dalam Blender

| Ukuran | 002B | 002C | Tafsiran |
|---|---:|---:|---|
| Tinggi bukaan | 0.14131H | 0.12501H | Turun 11.5% |
| Lebar depan | 0.23800H | 0.23420H | Turun 1.6% |
| Lebar mata jauh pada 37° | 0.12832H | 0.11812H | Turun 8.0% |
| Pupil, tinggi dibahagi lebar | 1.7013 | 1.7013 | Sama |
| Ketebalan menegak maksimum Outer flick | 0.02465H | 0.01080H | Jalur hujung sahaja |

Kaedah dalam [compare_002C.py](../tests/compare_002C.py) mengambil rentang X dan Z bagi 58 bucu Aperture. Untuk mata jauh, darab titik dengan vektor kanan kamera Face34 atau Face34Left, kemudian ambil beza unjuran terbesar dan terkecil. Kedua-dua sisi memberikan keputusan yang sama selepas pembundaran. Ketebalan celak diukur sebagai rentang Z maksimum antara empat bucu merentas satu keratan jalur. Ini ukuran geometri sebelum oklusi. Peratus menerangkan perubahan relatif terhadap 002B sahaja.

## Perlindungan bentuk

Struktur indeks, urutan muka, tugasan bahan serta transformasi 34 mesh sama. Kesemua 42 pilihan kumpulan bucu dipelihara. Kedudukan tanda pipi, telinga, gelang bibir dan gelang pangkal leher tidak berubah. Bahagian peralihan luar Mouth.Transition bergerak sehingga 0.0642 mm di 40 bucu. Kumpulan Neck bahagian atas turut membentuk dagu dan bawah tempurung. Hingga 5.49H kesemua 111,403 bucu tepat sama. Dua bucu antara 5.49H dan 5.50H berubah maksimum 0.000453 mm pada batas pelicinan. Permukaan utama tetap tertutup dan bersambung. Tiada tuntutan kesediaan animasi.

[Bacaan kedua-dua fail](../review/002C/comparison.json) · [Sejarah percubaan dan pembetulan](../review/002C/ITERATIONS.md)
