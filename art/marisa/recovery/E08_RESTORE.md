# Pemulihan E08 · Marisa

[ZIP lengkap](Marisa_E08.zip) · [Checksum luaran](Marisa_E08.zip.sha256) · [Laporan](../documentation/PHASE_E08_REPORT.md)

| Fail | Bait | SHA-256 |
|---|---:|---|
| Marisa_E08.zip | 11,234,213 | `fa89253b3ad0f9e472a07e9e87c5e9e20603b1829ce1137c66999d5a042f408d` |
| MARISA_001_E07_godot_v001.glb | 16,325,324 | `821edaf38cdbea2c4724ff622f745e20534a1ad8b3cb23c0bab3f7b3ec4e84f0` |

1. Muat turun ZIP dan fail .sha256. Jalankan `sha256sum --check Marisa_E08.zip.sha256` dari lokasi muat turun. Ekstrak ke direktori kosong.
2. Dalam `art/marisa` yang diekstrak, jalankan `sha256sum --strict --check SHA256SUMS`. Arkib mengandungi 98 fail dan manifes sendiri. Arkib ini boleh dijalankan tanpa ZIP E07, Blender atau cache editor.
3. Gunakan Godot 4.7.2 Compatibility untuk membuka `art/marisa/godot/E08/project.godot`. Tunggu import selesai. Tekan F5 untuk arena. Rujuk [panduan](../documentation/MARISA_SKILL_SYSTEM.md).

## Semakan sebenar daripada ZIP

CRC, senarai fail dan semua hash dalaman sepadan. Semua PNG berjaya dinyahkod, JSON dan Python dihuraikan. Godot membuka arena serta hero dalam proses berasingan tanpa cache terdahulu. Hasil peraturan, ujian arena dan semakan audio sama bait demi bait dengan JSON asal. Semua 98 checksum masih lulus selepas import.

Kesemua 17 tangkapan Godot dijana semula daripada ekstrak pada Mesa llvmpipe dalam skrin maya. Sifar piksel berbeza bagi setiap pasangan imej. Hasil pada perkakasan grafik lain boleh berbeza. Tiada rakaman suara diperlukan.

[Manifes repositori](../SHA256SUMS) turut meliputi fail fasa terdahulu, ZIP, rekod semasa dan bukti ini.
