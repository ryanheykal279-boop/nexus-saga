# NEXUS SAGA · Marisa E07

**Prototaip hero boleh dimainkan dalam Godot 4.7.2.** Buka [project.godot](../godot/E07/project.godot) dan tekan F5. Gerakkan Marisa dengan WASD, tahan Shift untuk berlari, kemudian cuba Space dan Q. Tekan 1, 2 atau 3 untuk menukar kamera. [Panduan import dan pemulihan](GODOT_IMPORT_NOTES.md) · [Kawalan dan animasi](ANIMATION_MAPPING.md) · [Had ujian](KNOWN_ISSUES_E07.md)

[![Paparan kamera permainan](../review/E07/top_down_gameplay.png)](../review/E07/top_down_gameplay.png)

## Sumber dan hasil

| Perkara | Rekod |
|---|---|
| Cabang | `phase-004-marisa` |
| Commit E06 | `59fbc3ae1ea1c24975e221b9ae58c5d2bd1691f1` |
| [Blender E06](../models/MARISA_001_E06_rig_refined_v001.blend) | `5976161bbe1f4cd195404f5096702f18d02e69bd5de08ee87511c6d38d692072` |
| SHA-256 ZIP E06 | `3bd6217af1c3f318b73d92e27932228d296bd6235d04f0b2302ce888fea861c9` |
| [GLB E07](../godot/E07/prototype/marisa/MARISA_001_E07_godot_v001.glb) | 16,325,324 bait · `821edaf38cdbea2c4724ff622f745e20534a1ad8b3cb23c0bab3f7b3ec4e84f0` |
| [Hero](../godot/E07/prototype/marisa/MarisaHero_E07.tscn) · [Arena ujian](../godot/E07/prototype/marisa/MarisaTestArena_E07.tscn) | Kamera ortografik, gerakan lapan arah, tujuh klip, kawalan sentuh dan papan kekunci |
| Mesh dan rig | 236 objek, 53 tulang, 172,294 segi tiga selepas Mask. 99,810 bucu GLB selepas pemisahan jahitan UV, normal dan bahan |
| Bentuk muka | 71 sasaran relatif E05/E06 dan 48 sasaran arah pandangan. 119 sasaran pada 27 mesh, termasuk 15 ekspresi utama di samping neutral |
| Bahan | 28 bahan, 245 permukaan, tiada tekstur imej luaran |

## Bukti dalam enjin

Semua tangkapan 1280 × 720 dihasilkan dengan Godot Compatibility dan Mesa llvmpipe. Kamera MOBA menggunakan saiz ortografik 14.1 dan anjakan (5, 14, 12) yang sama seperti arena latihan. Pada jarak ini warna, topi dan bentuk seluar paling mudah dikenal pasti. Butiran pipi dan pupil lebih jelas pada kamera 3.

| Sudut dan tindakan | Butiran |
|---|---|
| [Tiga suku](../review/E07/three_quarter_gameplay.png) · [Dekat](../review/E07/close_up.png) · [Kelipan](../review/E07/blink.png) | Rambut lavender, pupil bujur, lengkung ungu kanan dan wajik magenta kiri. Tanduk dan seluar kiri berpetak dari sudut pemakai |
| [Berjalan](../review/E07/walk.png) · [Berlari](../review/E07/move_run.png) | Langkah, buku lali, tangan, tabard dan bayang |
| [Serangan](../review/E07/basic_attack.png) · [Skill Cast 1](../review/E07/skill_cast.png) | Pose tangan, bahu, arah mata dan gerakan aksesori |
| [Terkena](../review/E07/hit_reaction.png) · [Jatuh](../review/E07/death_fall.png) | Reaksi muka dan kedudukan akhir badan |

## Keputusan teknikal

- [Pemeriksa glTF Khronos](../review/E07/gltf_validation.json) mencatat sifar ralat dan sifar amaran. 490 catatan maklumat ialah dua set UV pada setiap permukaan yang dibaca oleh shader Godot. [Import semula Blender 4.3.2](../review/E07/export.log.txt) mengesahkan tujuh klip dan inventori model.
- [Ujian Godot](../review/E07/godot_validation.json) mengesahkan 173 trek setiap klip. Pada kesemua 183 sampel, beza maksimum kedudukan Root ialah 5.97 × 10⁻⁸ unit, norma beza kuaternion paling hampir ialah 1.92 × 10⁻⁷ dan beza berat bentuk muka ialah 4.77 × 10⁻⁷. Angka dibundarkan ke atas. Tiada T-pose, bahan hilang atau kecacatan visual kritikal dikenal pasti dalam semakan.
- Ujian mengira kedudukan kasut selepas skinning pada sepuluh permukaan. Penembusan relatif terhadap satah pivot di bawah 0.000001 unit pada bingkai sampel. Dalam ujian berasingan, Marisa berlari merentasi lambang tengah dua arah selama 240 bingkai fizik. Aras pivot mengikut lantai dari −0.0020 hingga 0.1229.
- Ujian kawalan meliputi lapan arah, lari, pelepasan input, butang aksi, pilihan kamera dan pemulihan selepas jatuh. Keputusan ujian sama dalam projek terasing dan salinan projek Nexus Saga yang menggunakan aset arena asal.
- Projek utama mengabaikan `art/`. Semua fail E07 berada di bawah `art/marisa/`. Tiada pertukaran scene utama, perubahan Hana, sistem pertarungan, damage, cooldown, VFX akhir atau multiplayer.

## Pemulihan

ZIP E07 merangkumi projek mandiri, Blender E06 sebagai salinan sumber, skrip, laporan, bukti dan manifes dalaman. Dalam klon Git, lihat `recovery/E07_RESTORE.md` dan `recovery/Marisa_E07.zip.sha256` untuk keputusan pascapembungkusan. Dapatkan hash penerbitan dengan `git log -1 --format=%H -- art/marisa/godot/E07/project.godot` dari akar klon. Henti di E07 untuk semakan pengasas.
