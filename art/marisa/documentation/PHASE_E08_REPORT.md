# NEXUS SAGA · Marisa E08

**Prototaip latihan Marisa lulus ujian teknikal Godot 4.7.2.** Buka [project.godot](../godot/E08/project.godot) dan tekan F5. Tekan T dua kali, klik pada dummy tengah dan tekan R. Ketiga-tiga dummy menerima 900 kerosakan magis setiap satu dan dua Deception Mark. Tekan G untuk menetapkan semula arena.

[![Impak Horn of Catastrophe dalam Godot](../review/E08/impact.png)](../review/E08/impact.png)

[Peraturan dan kawalan](MARISA_SKILL_SYSTEM.md) · [Pemetaan VFX dan audio](VFX_AUDIO_MAPPING.md) · [Skrip rakaman pemilik](MARISA_VOICE_FRAMEWORK.md) · [Had ujian](KNOWN_ISSUES_E08.md)

## Skop dan asal

- Branch `phase-004-marisa`. Commit E07 `476cdb30c7f1684fdf29a4df05cdf60653e6040f`.
- GLB E07 kekal 16,325,324 bait dengan SHA-256 `821edaf38cdbea2c4724ff622f745e20534a1ad8b3cb23c0bab3f7b3ec4e84f0`. ZIP sumber E07 `76c752af0ed8bcce6004f4a020f7786369ce2123c2180125645d22ec5cef6eeb`.
- Satu rujukan rasmi digunakan, MARISA_E08_REFERENCE_PACK.png. Tiada imej rujukan disalin ke projek atau arkib.
- Projek latihan berada di `art/marisa/godot/E08`. Buka [MarisaTestArena_E08](../godot/E08/prototype/marisa/MarisaTestArena_E08.tscn) untuk menguji kemahiran bersama [hero](../godot/E08/prototype/marisa/MarisaHero_E08.tscn). GLB, palet, gelanggang dan animasi menggunakan aset E07. Tiada perubahan pada aset E07, Hana, scene utama atau pertarungan global.
- Pasif, empat kemahiran, kawalan dan kerosakan diasingkan kepada latihan Marisa. Dummy mempunyai HP, serangan latihan, samaran dan sasaran umpan. Maksimum lapan dummy. Nombor kerosakan, HP, MP, cooldown, stack dan log ialah alat ujian.

## Bukti

| Ujian | Keputusan |
|---|---|
| [Peraturan](../review/E08/rules.json) | 391 semakan, termasuk 40 kes serangan asas dan kemahiran pada satu atau tiga dummy dengan 0–3 mark. Sifar kegagalan |
| [Integrasi arena](../review/E08/arena.json) | 120 kombinasi daripada lima tindakan, tiga kamera, dua saiz kumpulan dan empat keadaan mark. 14,607 semakan termasuk matriks tulang. Sifar kegagalan |
| Ketepatan | Cooldown satu tick sebelum dan tepat pada tempoh. Mana tidak ditolak dua kali. Ujian sempadan 5.50 dan 5.51 unit, masa stun, airborne, root, slow, mark, perangkap, klon, zon dan pemulihan lulus |
| Animasi | 236 mesh, 53 tulang, 119 sasaran bentuk dan 28 bahan pada hero. Tujuh klip E07 dimainkan. Tiada T-pose atau kerosakan visual kritikal dikenal pasti |
| [Bunyi](../review/E08/audio.json) | 15 SFX sintetik, 15 WAV unik, tiada amplitud terpotong dalam fail. Semua pencetus SFX dikesan dan 11 acara suara disahkan dengan slot kosong |
| [Tangkapan](../review/E08/render.log.txt) | 17 PNG, 1280 × 720, Godot Compatibility menggunakan Mesa llvmpipe. Masa dipacu oleh langkah simulasi tetap. Kamera [MOBA](../review/E08/arena.png), [tiga suku](../review/E08/mark_3.png), [dekat](../review/E08/close_up.png) serta [log](../review/E08/debug.png) |

## Ujian semula

Ekstrak arkib ke folder kosong. Jalankan dari `art/marisa`. Ujian Godot memerlukan enjin 4.7.2. Ujian audio menggunakan Python 3. Skrip sintesis tambahan menggunakan NumPy. Arahan tangkapan terakhir memerlukan paparan grafik.

```bash
sha256sum --check --strict --quiet SHA256SUMS
out=$(mktemp -d)
proj="$PWD/godot/E08"
godot --headless --path "$proj" --import
godot --headless --path "$proj" --script "$PWD/tests/rules_E08.gd" -- "$out/rules.json"
godot --headless --path "$proj" --fixed-fps 60 --script "$PWD/tests/arena_E08.gd" -- "$out/arena.json"
python3 tests/audio_E08.py > "$out/audio.json"
godot --path "$proj" --fixed-fps 60 --script "$PWD/tests/capture_E08.gd" -- "$out"
```

Manifes arkib meliputi hasil E08 sahaja. Lihat [log kerja](../review/E08/STAGES.md). Dalam klon Git, SHA-256 ZIP dan hasil ujian pascapembungkusan berada dalam `recovery/E08_RESTORE.md`. Semak hash commit dari akar klon dengan `git log -1 --format=%H -- art/marisa/godot/E08/project.godot`. Pembangunan dihentikan di E08 untuk semakan pengasas.
