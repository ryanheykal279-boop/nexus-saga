# D04 · Palet Marisa

Warna di bawah ialah nilai input sRGB lapan bit yang diluluskan. Dalam Blender buka Shader Editor untuk bahan berawalan `D04 •`. Edit soket kumpulan yang dinamakan di sini. [Daftar bahan dan slot](../review/D04/verified.json) merekodkan kesemua 28 bahan, warna sekunder, parameter dan pautan per objek.

| Peranan | sRGB | Nama bahan | Soket |
|---|---|---|---|
| Ungu utama | `#4B2766` | Violet cloth | Base |
| Ungu aksen | `#853665` | Berry cloth | Base |
| Magenta hiasan | `#C13A7A` | Magenta piping | Base |
| Gading krim | `#F5DFC2` | Ivory cloth | Base |
| Logam emas | `#D7A45C` | Gold trim and bells | Base |
| Lavender rambut | `#D9C8DF` | Hair / Silk, Light, Lilac, Shade | Base |
| Bayang rambut | `#B997F2` | Keempat-empat variasi rambut | Shadow |
| Sorotan rambut | `#F4E8F8` | Keempat-empat variasi rambut | Light |
| Iris | `#A764D9` | Violet iris, Lower iris | Base |
| Bahagian dalam iris | `#6E3AA6` | Violet iris, Lower iris | Deep |
| Kulit | `#FFE7D9` | Peach skin | Base |
| Lengkung pipi kanan Marisa | `#7A3DA6` | Curl / wearer right | Base |
| Wajik pipi kiri Marisa | `#C13A7A` | Diamond / wearer left | Base |

## Cara semakan

`src/D04/shade.py` menukar setiap saluran sRGB ternormal kepada nilai linear dengan fungsi pindahan sRGB. `tests/verify_D04.py` membaca soket sebenar daripada Blender yang dibuka semula, menggunakan fungsi songsang dan membundarkan semula ke lapan bit. Ketiga-tiga belas peranan lulus. Dua peranan menggunakan magenta yang sama tetapi boleh disunting berasingan. Blender menggunakan Standard, paparan sRGB, pendedahan 0, gama 1 dan tiada Look tambahan.

Cahaya arah, oklusi, lengkung sorotan dan penapisan piksel mempengaruhi warna akhir. Pada [potret](../review/D04/face_material_closeup.png), median kawasan 7 × 7 di bahagian dalam lengkung ialah RGB (122, 61, 166) dan pada wajik (190, 56, 120). Perbezaan kecil pada wajik datang daripada tindak balas bahan terhadap arah cahaya. Nilai input kekal seperti jadual.

## Warna pelengkap

Pilihan kerja D04 termasuk bayang kulit `#E5A3AB`, kulit terang `#FFF0E4`, pupil `#341248`, rim iris `#482166`, bibir `#842F48`, pantulan emas `#FFF8DA`, kulit kasut `#59236A` dan tapak `#371E48`. Semua ini boleh dilaras selepas semakan pengasas. Corak dam berkongsi dua bahan kain pada muka poligon sedia ada. Kekalkan susunan ungu dahulu, gading kemudian untuk keenam-enam permukaan bercorak.
