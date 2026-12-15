# Hana · Makmal Godot 4.7.2

Buka project.godot dalam direktori ini atau jalankan `godot --path mobile` dari direktori 0035. Projek utama mengabaikan direktori art. Tiada pengawal permainan atau sambungan ke arena.

Tab menukar kostum. Kekunci 1–4 memilih Showcase, High, Medium dan Low. V menukar badan, potret dan pandangan atas. L memantulkan arah lampu. C menukar 1, 5 dan 10 salinan statik. Kumpulan sentiasa menggunakan pandangan atas. Ujian menggunakan GLTFDocument dan fail mentah melalui sistem fail desktop. Direktori models diabaikan oleh pengimport editor untuk mengelakkan LOD automatik. Pengendalian fail ini belum diuji dalam pakej Android.

Jalankan dengan tetingkap sebenar atau paparan maya yang mempunyai OpenGL. Sediakan direktori hasil kosong sebelum menyimpan tangkapan.

```bash
godot --path mobile --audio-driver Dummy -- --check
godot --path mobile --audio-driver Dummy -- --proof "$PWD/shots"
godot --path mobile --audio-driver Dummy -- --bench "$PWD/frames.csv"
```

Setiap GLB memuatkan satu permukaan dua sisi dan palet sRGB 16 × 32. UV pertama memilih pigmen dan keluarga shader. UV kedua ialah unjuran muka atau fabrik dalam pose rehat. export.py menapis data linear terbenam daripada master LOD. face.png menyimpan jarak bertanda bagi 32°, 64° dan 92° serta topeng hidung, dahi dan pipi dalam dua kawasan 320 × 384. cloth.png menyimpan lipatan, lelasan dan dakwat bagi setiap kostum pada dua kawasan 256 × 384. Ini baking semula topeng, bukan baking GI atau semua bahan Cycles. Gunakan fail PNG bersama shader agar pemetaan ini berfungsi.

Shader Compatibility menggunakan tiga tona, garis berdasarkan sudut pandangan, sorotan rambut, pantulan logam dan warna visor tanpa cahaya luar. Tiada bloom HDR, bayang dinamik persekitaran atau simulasi pergerakan rambut. Peta dan shader bergantung pada pose neutral dan skala meter. Penampil GLB umum hanya menunjukkan bahan palet asas. Kod ini tidak melaksanakan LOD automatik atau animasi.
