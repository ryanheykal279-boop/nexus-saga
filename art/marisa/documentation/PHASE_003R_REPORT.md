# MARISA_001 · Fasa 003R · Pembersihan geometri dan siluet

**Lulus teknikal untuk semakan pengasas dalam pose neutral.** Fail [MARISA_001_D03R_clean.blend](../models/MARISA_001_D03R_clean.blend) disimpan dengan Blender 4.3.2. SHA-256 `8a393322525b01a03def944cf4cf35caa8234aec0f5d16bb1eb8dcb0362980ed` untuk 5,288,650 bait. D04 menunggu arahan pengasas.

![Depan](../review/003R/front.png)

## Hasil yang disahkan

Cabang `phase-004-marisa` bermula pada `6dcf4e9828f03a6a50d95cbe3a92dfdeedde3888`. Model D03R asal sepadan dengan GitHub dan salinan tempatan. ZIP lama disahkan secara berasingan. A02, 002B, 002C dan D03R dikekalkan. Semua perubahan dalam art/marisa. Tiada eksport, animasi, rig, shape key, LOD atau bahan produksi. Tiada gambar rujukan asal dimasukkan.

| Ukuran selepas modifier dalam pose neutral | D03R | 003R |
|---|---:|---:|
| Objek mesh | 236 | 236 |
| Bucu | 84,125 | 88,800 |
| Segi tiga | 161,030 | 172,294 |
| Tepi sempadan terbuka | 6,520 | 4,600 |
| Gelung sempadan | 126 | 77 |
| Pasangan sesama kumpulan rambut, topi atau kostum | 519 | 515 |
| Semua pasangan termasuk dua telinga dan satu lengkung pipi | 522 | 518 |
| Silang antara kumpulan | 0 | 0 |
| Persilangan kendiri tanpa bucu sepunya | 0 | 0 |

Semakan Blender selepas buka semula mendapati sifar mesh tidak sah, segi tiga luas sifar, bucu terpencil, gelung bercabang, tepi dalaman bukan manifold, arah tepi bersebelahan tidak konsisten dan isipadu bertanda negatif pada objek tertutup. Tiada laluan fail luaran. [Rekod sebelum](../review/003R/before.json) dan [selepas](../review/003R/after.json) menyimpan butiran setiap objek.

Pengesahan bebas membandingkan koordinat, indeks bucu setiap muka, matriks dunia dan indeks bahan 34 objek asas antara 002C, D03R dan 003R. Semuanya sepadan. Kepala ke leher ke badan kekal satu komponen asal dengan 118,430 bucu sebelum Mask, tinggi 1.625 m dan unit kepala 0.25 m. Tanda pipi kekal dua lengkung yang membentuk satu lambang ungu di kanan (−X) serta satu wajik magenta di kiri (+X). Tiada titik baharu. Lihat [identiti, sisi dan corak](../review/003R/identity.json).

## Keputusan seni dan had

R01 (1000968538) memandu siluet badan dan imbangan kaki. R02 (1000968579) mengawal muka dan mata. R03 (1000968580) memandu aliran poni, lapisan tengkuk, lengkungan jalur dan gantungan loceng. R04 (1000968583) memandu lipatan kolar, lengan, tabard, seluar dan kasut. R05 (1000968587) digunakan untuk menilai keterbacaan bentuk besar sahaja. Kulit masih menggunakan bahan kelabu 002C. Warna, bentuk dan tahap kemasan akhir menunggu semakan seni.

Jumlah segi tiga meningkat sebanyak 11,264 kerana penutup lubang dan ketebalan tepi yang boleh dimatikan. Model suntingan ini melebihi sasaran LOD0 40,000–60,000. Tiada tuntutan prestasi mudah alih atau kelulusan deformasi.

- [Geometri, toleransi dan audit sentuhan](GEOMETRY_CLEANUP_NOTES.md)
- [Siluet dan semua render](SILHOUETTE_REVIEW.md)
- [Risiko terbuka](KNOWN_ISSUES.md)
- [Rekod checkpoint](../review/003R/STAGES.md)
- [Cara pulih dan mengulang ujian](../RECOVERY_INSTRUCTIONS.md)
