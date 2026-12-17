# Nexus Saga · Dua hero, satu arena

![Pilihan Hana dan Marisa](review/E09/hero_select.png)

## Membuka permainan

1. Pasang **Godot 4.7.2 Standard**. Projek menggunakan GL Compatibility.
2. Ekstrak keseluruhan `NEXUS_SAGA_E09_ROSTER_INTEGRATION.zip` ke folder kosong. Biarkan struktur `art/`, `assets/`, `game/`, `roster/` dan `prototype/` pada kedudukan asal.
3. Dalam Project Manager, tekan **Import**, pilih `project.godot` di akar folder yang diekstrak dan buka projek. Tunggu pengimportan aset selesai. Godot membina cache baharu pada kali pertama.
4. Tekan **F5** untuk membuka **Pilih Hero**. Menjalankan satu scene dengan F6 boleh melangkau pemilihan.
5. Klik atau sentuh kad **Hana**, kemudian tekan **Main sebagai Hana** untuk menggunakan pengawal asal. Pakaian tempur Harimau Malaya menggunakan model statik daripada GitHub. Anggota badan kekal dalam pose asal ketika bergerak dan menyerang.
6. Tekan **Tab** atau butang **Hero** dalam arena. Pilih kad **Marisa** dan tekan **Main sebagai Marisa**. Setiap pilihan memulakan pusingan baharu. Di menu, gunakan 1 atau 2, anak panah kiri atau kanan dan Enter sebagai alternatif.

## Kawalan

| Tindakan | Hana | Marisa |
|---|---|---|
| Bergerak | WASD atau kayu ria kiri | WASD, anak panah atau kayu ria kiri. Seret pendek untuk berjalan |
| Serangan asas | Tahan Space atau butang emas | Space atau Serang bagi setiap kad |
| Q | Denyut kawasan | Hidden Trap |
| E | Pecut | Splitting Dynamite |
| F | Pulihkan HP | Tiada |
| Shift | Tiada | Mirror Feint |
| R | Main semula selepas keputusan | Horn of Catastrophe |
| G | Pulihkan arena | Pulihkan arena, HP, mana dan masa sedia semula |
| 1 / 2 / 3 | MOBA / tiga suku / dekat | MOBA / tiga suku / dekat |
| P | Jeda | Hidup atau hentikan rondaan dummy |
| L | Tukar bahasa | Log kemahiran |
| Esc | Jeda | Batal bidikan |
| Tab | Kembali ke pilihan hero | Kembali ke pilihan hero |

**Objektif** ialah memusnahkan kristal merah sambil melindungi kristal biru. Penjaga hidup semula selepas empat saat. Dalam mod Marisa, klik atau sentuh lantai di kaki sasaran untuk menetapkan bidikan. Klik kanan atau Esc mengaktifkan semula pemilihan musuh terdekat. Apabila penjaga menghampiri, pin kristal supaya serangan terus ditujukan kepadanya.

Untuk latihan Marisa, tekan T untuk menambah dummy. Gunakan V untuk samaran dummy, H untuk reaksi terkena serangan dan K untuk menguji kematian. Tekan G untuk mula semula. Kawalan skrin menyokong seretan dan sentuhan. Gunakan orientasi landskap.

## Semakan pilihan untuk pembangun

Dari akar salinan yang **belum dibuka**, jalankan `python3 tools/verify_E09.py` dengan Godot 4.7.2 dalam PATH sebagai `godot`. Skrip menyemak SHA-256, import, kedua-dua cabang pilihan, pertempuran, E08, E09 dan pembukaan semula. Ia berhenti jika folder `.godot` sudah wujud supaya cache semasa kekal selamat. Untuk semakan fail sahaja, gunakan `sha256sum --strict -c SHA256SUMS`.

[Laporan E09](PHASE_E09_REPORT.md) · [Batasan](KNOWN_ISSUES_E09.md)
