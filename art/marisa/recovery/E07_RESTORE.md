# Marisa E07 · Bukti pemulihan

| Fail | Bait | SHA-256 |
|---|---:|---|
| [ZIP lengkap](Marisa_E07.zip) | 28,689,097 | `76c752af0ed8bcce6004f4a020f7786369ce2123c2180125645d22ec5cef6eeb` |
| [GLB](../godot/E07/prototype/marisa/MARISA_001_E07_godot_v001.glb) | 16,325,324 | `821edaf38cdbea2c4724ff622f745e20534a1ad8b3cb23c0bab3f7b3ec4e84f0` |
| [Sumber Blender E06](../models/MARISA_001_E06_rig_refined_v001.blend) | 22,872,282 | `5976161bbe1f4cd195404f5096702f18d02e69bd5de08ee87511c6d38d692072` |

1. Semak [checksum ZIP](Marisa_E07.zip.sha256) dalam folder muat turun dengan `sha256sum --check Marisa_E07.zip.sha256` dan ekstrak ke direktori kosong. Jangan ekstrak ke atas fail E06 atau klon kerja.
2. Masuk ke `art/marisa` dalam hasil ekstrak. Jalankan `sha256sum --strict --check SHA256SUMS`. Manifes ZIP hanya meliputi 47 fail di dalamnya. [Manifes klon](../SHA256SUMS) meliputi semua fasa Marisa termasuk ZIP E07, rekod status dan bukti ini.
3. Ikuti [panduan Godot](../documentation/GODOT_IMPORT_NOTES.md). ZIP tidak memerlukan cache editor, repo asal atau ZIP E06.

## Keputusan daripada direktori kosong

- CRC, nama fail, 47 checksum dalaman dan SHA-256 luaran sepadan. Kesemua PNG dapat dinyahkod, dokumen teks dibaca, Python dan JSON dihuraikan.
- Godot 4.7.2 mengimport tanpa cache, memainkan MarisaHero_E07 serta MarisaTestArena_E07 dalam proses berasingan. Selepas import, checksum fail masih sepadan. Ujian automatik menghasilkan [JSON](../review/E07/godot_validation.json) yang sama bait demi bait.
- Sepuluh tangkapan dijana semula pada 1280 × 720, 20 fps tetap, Godot Compatibility dengan Mesa llvmpipe. Perbandingan semua saluran piksel bagi setiap pasangan PNG menghasilkan sifar piksel berbeza. V-Sync skrin maya tidak boleh ditukar. Peranti lain boleh memaparkan perbezaan kecil.
- Blender 4.3.2 membuka semula GLB yang diekstrak. Eksport semula sumber E06 daripada arkib menghasilkan binari GLB dan palet JSON yang sama bait demi bait. Tiada perubahan pada fail Blender asal.

[Senarai kawalan](../documentation/ANIMATION_MAPPING.md) · [Had semasa](../documentation/KNOWN_ISSUES_E07.md) · [Laporan](../documentation/PHASE_E07_REPORT.md)
