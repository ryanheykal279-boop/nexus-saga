# NEXUS SAGA — NeoFrame UI System · E13

Pakej ini menyediakan pemalam pembangunan untuk Figma Desktop. Ia belum dijalankan dalam fail Figma rasmi. Ujian luar talian menggunakan simulasi API Figma.

## Import ke dalam fail rasmi

1. Ekstrak `NEXUS-SAGA-E13-Figma.zip`. Kekalkan `manifest.json` dan `code.js` dalam folder yang sama.
2. Buka [NEXUS SAGA — NeoFrame UI System](https://www.figma.com/design/2rMUjBlzoOB57f5r7WCuO0) dalam Figma Desktop. Pastikan fail ini milik pasukan **Education**, anda mempunyai akses menyunting dan ID fail ialah `2rMUjBlzoOB57f5r7WCuO0`. Gunakan fail ini sahaja.
3. Dalam menu Figma, pilih **Plugins → Development → Import plugin from manifest…**. Pilih `manifest.json` daripada folder yang diekstrak.
4. Jika logo studio yang diluluskan sudah ada sebagai satu lapisan bernama tepat `E13 / Studio Mark`, pilih lapisan itu sahaja. Pemalam menyalinnya sebagai PNG tanpa mengubah lapisan asal. Jika tiada, kosongkan pilihan. Paparan pembukaan akan menggunakan teks **NEOFRAME STUDIO** sahaja.
5. Salin pautan **fail aktif** melalui **Share → Copy link**. Jalankan **Plugins → Development → NEXUS SAGA · E13 NeoFrame**.
6. Pemalam menyemak nama fail dan ID jika tersedia. Jika Figma menyembunyikan ID, tampal pautan yang baru disalin dan tekan **Sahkan fail**. Dalam keadaan ini, pemalam bergantung pada pautan yang anda berikan dan tidak dapat mengesahkan pasukan secara automatik. Tekan **Batal** jika ragu.
7. Apabila import selesai, tekan **Salin pautan** untuk menyalin pautan ke dua papan dan 30 bingkai berdasarkan ID sebenar yang diberikan oleh Figma. Jika perlu, gunakan **Ctrl+C** atau **⌘C** pada teks yang dipilih. Tekan **Tutup**.

Semua imej dan ikon disertakan dalam `code.js`. Pemalam tidak menghantar data ke pelayan luar. Figma menyimpan perubahan fail melalui penyegerakan biasa.

## Cuba prototaip

Pada halaman **NEXUS SAGA / E13**, pilih bingkai **Splash**, kemudian tekan **Present**. Ketik pembukaan dan skrin pemuatan untuk sampai ke menu utama.

**Pilih Hero → Hana atau Marisa → Main → Seterusnya → Mula perlawanan → Serangan asas → Kemenangan → Menu utama**

Pada HUD, ketik butang serangan besar di kanan bawah untuk melihat kemenangan, peta kecil untuk kekalahan atau **Ⅱ** untuk jeda. Ketik tajuk permainan di menu utama untuk melihat bingkai logo. Prototaip menunjukkan aliran skrin. Pertempuran, carian dan perubahan tetapan sebenar dijalankan dalam permainan Godot.

## Sunting dan semak

- **01 / Foundations** memaparkan warna, tipografi, jarak, gerakan dan kawasan selamat pada kanvas 1280 × 720. Nilai rujukan turut disertakan dalam `tokens.json`.
- **02 / Components** mengandungi 31 komponen. Untuk menambah logo kemudian, buka **Brand / Studio mark**, isikan imej pada **Swap / Approved studio mark** menggunakan mod **Fit** dan sembunyikan lapisan teks. Perubahan itu akan dipaparkan pada Splash.
- **03** merangkumi 30 bingkai dengan 90 interaksi. Pemalam juga memasang 26 gaya setempat. Fon Noto Bold diutamakan dan Inter Bold digunakan jika perlu.
- Menjalankan semula pemalam selepas import akan membuka halaman yang sama dan memaparkan pautan tanpa menggandakan kandungan. Pemalam berhenti jika nama halaman atau gaya E13 sudah digunakan tanpa rekod import. Jika import terhenti, semak perubahan terakhir dan gunakan **Undo** hanya jika perubahan itu milik import ini. Jangan padam kandungan sedia ada.

## Bina semula daripada repositori

Pakej ZIP sedia digunakan tanpa Node.js. Untuk membina daripada kod sumber, jalankan `node design/E13/test.mjs` dari akar repositori menggunakan Node.js 20 atau lebih baharu. Arahan ini membina semula pemalam, kemudian menguji semakan fail, pautan, komponen dan laluan kedua-dua hero. Gunakan `design/E13/dist/manifest.json` untuk import hasil binaan.
