# Pemetaan animasi Marisa E07

[MarisaHero_E07](../godot/E07/prototype/marisa/MarisaHero_E07.tscn) menggunakan `Model/AnimationPlayer` dengan AnimationLibrary lalai yang diimport bersama GLB. Setiap Action Blender mempunyai awalan `E06_`. `hero.gd` mengaktifkan Idle semasa scene dimuatkan dan menetapkan tiga klip pertama sebagai gelung. Melalui F5, arena menyediakan kamera, kayu bedik, label dan bar nyawa statik.

| Action asal | Klip Godot | Saat | Sampel | Cara uji |
|---|---|---:|---:|---|
| Idle | Idle | 2.0 | 41 | Lepas input. Kelipan pada 1.35 s |
| Walk | Walk | 1.0 | 21 | WASD atau anak panah. Seret sedikit kayu bedik |
| Run | Run | 1.0 | 21 | Tahan Shift sambil bergerak atau seret melebihi 73% |
| Attack | BasicAttack | 1.0 | 21 | Space atau Serang |
| SkillCast1 | SkillCast1 | 1.5 | 31 | Q atau Skill 1 |
| Hit | HitReaction | 0.8 | 17 | H atau Terkena |
| Fall | DeathFall | 1.5 | 31 | K atau Jatuh. R atau Pulih mengembalikan Marisa ke tempat asal |

Pergerakan mengikut kamera, dibundarkan kepada sela 45° dengan kelajuan malar termasuk arah pepenjuru. Walk dan Run bergerak di tempat dalam GLB. Pengawal memindahkan hero pada 2.65 dan 5.5 unit sesaat. Pertukaran Walk–Run mengekalkan fasa langkah. Peralihan menggunakan campuran 0.09 hingga 0.14 saat. Serangan dan isyarat skill menamatkan gerakan buat sementara, kemudian kembali ke Idle atau bergerak jika input masih ditekan. HitReaction dan DeathFall boleh mencelah. DeathFall mengekalkan pose terakhir hingga Pulih.

## Semakan import

Tempoh keseluruhan 8.8 saat pada 20 Hz. Semua 183 sampel termasuk hujung klip tersimpan. 53 putaran tulang, satu kedudukan Root dan 119 berat bentuk menjadi 173 trek di Godot. Pengoptimum animasi import dimatikan selepas ujian awal mengesan pengurangan sampel. Tiada pengurangan LOD atau pemampatan mesh semasa import.

Klip sumber menggunakan FK. Eksport membaca hasil penilaian rig termasuk constraint yang aktif pada setiap bingkai. Godot memainkan hasil ini terus. Kawalan IK dan pole kekal sebagai tulang. Untuk mengubah penyelesaian IK, gunakan salinan sumber Blender. Neutral ialah kedudukan asas dengan berat sifar. Set utama mengekalkan Smile, Laugh, Surprised, Curious, Thinking, Wink_L, Wink_R, Determined, Annoyed, Sad, Blink_L, Blink_R, Jaw_Open, Mouth_Open dan Mouth_Frown. Gerakan mata menggunakan empat arah pada 12 komponen mata. Berat LookUp pada pupil kiri mencapai 0.625 semasa SkillCast1.

Tekan **1** untuk jarak permainan, **2** untuk tiga suku atau **3** untuk potret. Tetapkan semula dengan R untuk menghadap kamera potret. Butang dan kayu bedik juga menerima tetikus atau sentuhan. Bar nyawa kekal penuh dalam semua pose.
