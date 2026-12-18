# E12 · Galeri semakan visual

[![Peta penuh dengan kedudukan kedua-dua pasukan, menara dan kem](visual/map.png)](visual/map.png)

Godot 4.7.2 merakam [25 imej asal](visual/) sebelum pengoptimuman Mirror Feint, pada peringkat `bc2bbb0`. Buka [peta penuh](visual/map.png) pada 1920 × 1200 untuk meneliti ketiga-tiga lorong. Baki 24 imej asal berukuran 1280 × 720. Semua imej dikekalkan tanpa suntingan.

**Klon terkini** boleh diperiksa dalam tangkapan berasingan [sebelum](mirror/before/clone.png) dan [selepas](mirror/after/clone.png) perubahan `556f9a9`. [Laporan Mirror Feint](../../MIRROR_FEINT_E12.md) membandingkan beban grafik pada kedudukan kamera dan hero yang sama.

## Paparan tambahan untuk skrin kecil dan lebar

[26 imej tambahan](ui/) merangkumi dua set 13 tangkapan tetingkap desktop di Cloud. Setiap set menunjukkan pilihan hero, panduan BM, Inggeris dan Jepun, kemunculan, bidikan, pembatalan serta keputusan. Telefon fizikal belum diuji.

| Paparan | Contoh |
|---|---|
| [960 × 540](ui/small.log) | [Bidikan BM](ui/small_aim0.png) · [Batal](ui/small_cancel.png) · [Keputusan Jepun](ui/small_result2.png) |
| [1600 × 720](ui/wide.log) | [Bidikan Inggeris](ui/wide_aim1.png) · [Kawalan BM](ui/wide_controls_ms.png) · [Keputusan BM](ui/wide_result0.png) |

## Arena dan antara muka

| Bahagian | Paparan |
| --- | --- |
| Pilihan hero | [Hana · Bahasa Melayu](visual/select.png) · [Marisa · Bahasa Jepun](visual/select_ja.png) · [Kawalan · Bahasa Inggeris](visual/controls_en.png) |
| Ketibaan di pangkalan | [Hana](visual/hana_spawn.png) · [Marisa](visual/marisa_spawn.png) |
| Tiga lorong | [Atas](visual/top.png) · [Tengah dan jambatan](visual/mid.png) · [Bawah](visual/bottom.png) |
| Hutan dan sungai | [Kem elit](visual/jungle.png) · [Penjaga Relik](visual/guardian.png) |
| Pertahanan | [Menara biru](visual/tower.png) · [Pertembungan gelombang pertama](visual/wave.png) |

## Marisa

[![Fat Clown turun ke arah Penjaga Relik semasa Marisa meniup tanduk](visual/horn_detail.png)](visual/horn_detail.png)

| Kemahiran | Perkara yang boleh diperiksa |
| --- | --- |
| Deception Mark | [Tiga sasaran bersebelahan](visual/marks.png) memaparkan satu, dua dan tiga topeng dari kiri ke kanan. Skrip memanggil `sim.mark` bagi setiap sasaran supaya kesan Perlahan dan Terbongkar dapat dibandingkan serentak. |
| Q · Hidden Trap | [Mahkota perangkap](visual/trap.png) muncul di jambatan bawah selepas 0.18 saat. |
| E · Splitting Dynamite | [Seret dan tahan](visual/drag.png) menunjukkan jarak dan titik sasaran. [Tiga kad](visual/dynamite.png) berpisah pada 0.27 saat. [Letupan dan angka kerosakan](visual/impact.png) dirakam pada 0.57 saat. |
| F · Mirror Feint | [Bayangan dan jejak pergerakan](visual/mirror.png) pada 0.18 saat menunjukkan kedudukan asal dan arah lompatan. |
| R · Horn of Catastrophe | [Paparan permainan](visual/horn.png) dan [pandangan dekat tanpa HUD](visual/horn_detail.png) menunjukkan Fat Clown serta dua seruan HONK pada 0.32 saat. Hentaman berlaku pada 0.55 saat. [Zon Carnival](visual/carnival.png) pada 1.10 saat menunjukkan Penjaga Relik terangkat dan dua tanda topeng. |

Masa di atas dikira dari saat butang dilepaskan pada garis masa tangkapan 60 langkah sesaat, termasuk jeda singkat ketika serangan mengenai sasaran.

## Penghujung perlawanan

[Kristal retak pada 900 HP](visual/damage.png) → [pecahan kristal 0.90 saat selepas serangan terakhir](visual/shatter.png) → [kemenangan dan pilihan main semula](visual/victory.png).

## Cara rakaman

Skrip [capture.gd](../../tests/e12/capture.gd) menggunakan adegan perlawanan sebenar. Skrip menetapkan kedudukan hero, memajukan simulasi dan menggunakan kawalan seret untuk mencetuskan kemahiran. Skrip turut memberikan kerosakan terus kepada pangkalan bagi menguji penamat. Masa perlawanan pada skrin menggambarkan senario ujian. Paparan landskap dan pandangan dekat Fat Clown menggunakan kamera semakan dengan HUD disembunyikan.

Selepas mengimport projek, jalankan arahan ini dari direktori utama dengan paparan grafik aktif untuk merakam semula 22 imej perlawanan dalam direktori berasingan.

```sh
godot --resolution 1280x720 --audio-driver Dummy --fixed-fps 60 \
  --script tests/e12/capture.gd -- /tmp/e12-visual
```

Untuk memilih imej tertentu, tambahkan nama seperti `horn horn_detail mirror` selepas direktori keluaran. Tiga paparan menu dirakam berasingan daripada adegan pemilihan hero.

## Beban pemaparan sebelum pengoptimuman klon

[Petikan log Godot](visual.log) bagi empat bingkai dengan HUD aktif menggunakan OpenGL Compatibility, Mesa llvmpipe dan Xvfb pada Linux.

| Bingkai | Panggilan lukisan | Primitif |
| --- | ---: | ---: |
| Gelombang minion | 718 | 274 737 |
| Seretan E | 862 | 357 478 |
| Horn | 796 | 336 817 |
| Mirror Feint | 985 | 434 687 |

Angka 985 ialah bacaan asal bagi keseluruhan bingkai. [Perbandingan terkawal](../../MIRROR_FEINT_E12.md) selepas itu merekodkan 985 panggilan sebelum perubahan dan 769 selepasnya dengan klon aktif. Masa bingkai meningkat pada pemapar perisian. Kadar bingkai, penggunaan memori dan prestasi Android memerlukan ujian pada peranti.
