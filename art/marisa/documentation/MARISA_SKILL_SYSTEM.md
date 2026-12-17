# Marisa E08 · Panduan latihan dan peraturan

Buka `godot/E08/project.godot` di Godot 4.7.2 dan tekan **F5**. Pilih sasaran dengan klik atau sentuhan pada lantai. Bidikan kekal di lokasi itu hingga **Esc**, klik kanan atau **G**. Jika tiada bidikan tetap, Marisa memilih musuh terdekat yang kelihatan. Kawasan serangan masih boleh mengenai musuh tersembunyi.

| Kawalan | Kesan |
|---|---|
| WASD, anak panah, kayu bedik | Lapan arah mengikut kamera. Seretan pendek berjalan, seretan jauh atau kekunci berlari |
| Space / Serang | Kad asas ke satu sasaran dalam jarak 6 unit |
| Q / Trap | Pasang Hidden Trap di lokasi sasaran |
| E / Dynamite | Lancarkan Splitting Dynamite |
| Shift / Feint | Mirror Feint mengikut arah bidikan |
| R / Horn | Horn of Catastrophe |
| H / K | Uji reaksi dengan 225 kerosakan atau jatuh serta-merta |
| G / T | Pulihkan arena atau tambah sasaran latihan, maksimum lapan |
| P / V / L | Ronda dan serang Marisa, samarkan sasaran, buka log |
| 1 / 2 / 3 | Kamera MOBA, tiga suku atau dekat |

## Angka prototaip

Angka masa menggunakan saat. Masa sedia semula dikira dari input yang diterima. Jarak ke pusat dihadkan oleh julat dan batas latihan. Simulasi menggunakan 60 langkah fizik sesaat.

| Kemahiran | Julat | Radius | Mana | Cooldown | Kesan pada MAG 200 |
|---|---:|---:|---:|---:|---|
| Basic Attack | 6 | satu musuh | 0 | 0.8 | 90 ATK, tiada mark baharu |
| Hidden Trap | 7.5 | 1.05 | 0 | 8 | Stun 1.2 s, slow 40% selama 2 s, +1 mark |
| Splitting Dynamite | 7.5 | 2.5 | 40 | 6 | 240 + 80% MAG = 400, +1 mark |
| Mirror Feint | 5.5 | 3 | 60 | 12 | 180 + 60% MAG = 300, slow 40% selama 2 s, +1 mark |
| Horn of Catastrophe | 8 | 5.5 | 150 | 45 | 600 + 150% MAG = 900, +2 mark, airborne dan stun serentak 1.5 s |

Kos, julat dan nilai yang tiada dalam arahan atau pek ialah andaian ujian. Keseluruhan set angka E ialah cadangan prototaip. Marisa bermula dengan HP 1,200, MP 500 dan MAG 200. Setiap dummy mempunyai HP 3,600. G memulihkan sumber tanpa regenerasi pasif. Kerosakan magis menggunakan MAG tanpa rintangan. Semua nilai boleh disemak di [kit.gd](../godot/E08/prototype/marisa/kit.gd). Kod dalaman F mewakili Shift.

## Masquerade of Lies

| Stack | Paparan | Kesan |
|---|---|---|
| [1](../review/E08/mark_1.png) | Satu topeng lavender | Tanda selama 4 s |
| [2](../review/E08/mark_2.png) | Dua topeng magenta | Slow 15% selama 2 s |
| [3](../review/E08/mark_3.png) | Tiga topeng emas | Slow 30% dan true sight selama 2 s. Bonus kerosakan 15% daripada Marisa selama mark penuh |

Setiap penambahan menyegarkan pemasa 4 s untuk keseluruhan stack. Had tiga. Kerosakan dikira dahulu berdasarkan stack sebelum impak. Bonus dibundarkan kepada integer terdekat, termasuk 90 × 1.15 → 104. Slow paling kuat digunakan. Apabila kesan terkuat tamat, kesan lebih lemah yang masih aktif boleh berkuat kuasa. V menguji true sight dengan dummy bersamaran. Ia tidak boleh dipilih serangan asas sehingga didedahkan.

## Turutan dan kombinasi

1. **Perangkap.** Klik di antara Marisa dan sasaran, tekan Q, kemudian P. Perangkap menunggu 10 s selepas dipasang. Jejak samar hanya untuk pemilik. Maksimum dua perangkap, satu mangsa terdekat setiap perangkap. Pengaktifan tidak memberi kerosakan langsung.
2. **Kad dan pasif.** Tekan G, kemudian Q, E dan R selepas setiap petunjuk impak selesai. Tiga kad E mewakili satu letupan. Tiada kerosakan tambahan bagi kad kedua dan ketiga. Uji Space ketika topeng emas masih kelihatan.
3. **Cermin.** Tekan G dan Shift. Klon 300 HP menarik dummy dalam 7 unit. Dummy memukul klon sebanyak 110 setiap serangan. Klon meletup sekali apabila HP habis atau selepas 4 s. Untuk melihat [root](../review/E08/clone_root.png), tekan R kira-kira 1.8 s selepas Shift ketika dummy menghampiri klon. Sekurang-kurangnya dua mark sebelum letupan mengunci pergerakan selama 0.6 s. Root masih membenarkan serangan dalam jarak.
4. **Karnival.** Tekan G, T dua kali, klik tengah kumpulan dan tekan R. Ketiga-tiga dummy menerima 900 setiap satu. Zon kekal 4 s, mengurangkan kelajuan gerakan 40% dan kelajuan serangan 30%. Memasuki zon selepas impak tidak mengulangi kerosakan. Masa antara serangan yang dimulakan dalam zon meningkat daripada 54 kepada 78 langkah fizik. Kesan kawasan berakhir apabila keluar. Mark individu mempunyai pemasa sendiri.
5. **Pemulihan.** K membatalkan pelancaran yang belum mencapai impak. Objek yang sudah wujud mengikut tempoh masing-masing. G membuang kesan, klon, perangkap, dummy tambahan dan acara audio tertunda serta mengembalikan satu dummy asal. L menunjukkan sembilan entri terkini daripada 80 entri log.

Input berulang semasa pelancaran atau dash ditolak tanpa mengenakan kos kedua. Selepas impak, gerakan dan arahan baharu boleh memotong baki animasi. Tiada sambungan kepada pertarungan global.
