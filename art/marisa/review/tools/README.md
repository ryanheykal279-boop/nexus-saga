# Menghasilkan semula bahan bacaan

Pilihan sahaja. PDF dan HTML siap dibaca tanpa pemasangan. Untuk membina salinan baharu, jalankan dari direktori yang mengandungi art/marisa selepas pemulihan. Gunakan Python 3.12.14, ReportLab 4.4.9 dengan DejaVu Sans/Serif sistem pada Debian dan Pandoc 3.1.11.1. Pilih nama yang belum digunakan di luar manifes.

```bash
python3 art/marisa/review/tools/guide.py panduan-baharu.pdf
python3 art/marisa/review/tools/book.py buku-baharu.html
```

Panduan mengambil indeks CSV dan nota ringkas dalam skrip. Buku disusun daripada dokumen Markdown dan borang maklum balas. Selaraskan nota panduan jika keputusan berubah. PDF boleh berbeza bait kerana metadata masa. Jangan timpa versi yang telah disahkan.
