# Marisa · Penyambungan E08 kepada arena Nexus Saga

Sumber GitHub `phase-004-marisa` pada `539faba71ce4a844de1037b2ee711b7239b08c26`. SHA-256 ZIP E08 ialah `fa89253b3ad0f9e472a07e9e87c5e9e20603b1829ce1137c66999d5a042f408d`. Kesemua 98 fail kandungan lulus semakan sebelum digunakan.

| Fail asal dalam prototype/marisa | SHA-256 dikekalkan |
|---|---|
| MARISA_001_E07_godot_v001.glb | `821edaf38cdbea2c4724ff622f745e20534a1ad8b3cb23c0bab3f7b3ec4e84f0` |
| kit.gd | `26106e045f9c4c560d88fdd79745fdda394c4a129a0cc1018a8cc7a4b2844070` |
| voice.json | `62ee9afc0eb91a02b88ea6b26bf13712b0a7ba4a76db4cf78e1158984989059b` |

Daripada 58 fail sumber, 56 kekal sama bait demi bait. Salinan E09 bagi `hud.gd` menukar tajuk arena. Salinan `effects.gd` memaparkan nama dan nisbah HP sebenar penjaga serta kristal. [Hash asal](review/E09/E08_SOURCE.sha256) membolehkan kedua-dua perbezaan ini dikenal pasti. Mesh, 53 tulang, 119 sasaran bentuk, 28 bahan, shader, 7 klip, 15 kesan bunyi dan 11 slot suara kosong dikekalkan.

## Sambungan khusus Marisa

- `roster/marisa/play.tscn` memuatkan Training asal. Adapter mengambil kamera sedia ada, mengaktifkan HUD E08 dan menggunakan permukaan courtyard untuk ujian tapak kaki. Tiada gelanggang kedua semasa bermain. Scene ujian asal E08 kekal tersedia untuk ujian regresi.
- `match.gd` menggunakan jam latihan, penjaga, kristal, peristiwa kematian, kemenangan dan pemulihan asal. Hanya dalam pusingan Marisa, ia mengambil alih langkah fizik Training dan mematikan HUD input Hana. Satu langkah E08 dijalankan pada setiap tick 60 Hz.
- `targets.gd` menyambungkan HP penjaga serta kristal kepada E08. Nilai kerosakan yang telah dikira dikenakan sekali. Penjaga boleh menerima perangkap, umpan, slow, root, stun dan airborne. Kristal tidak bergerak dan tidak terpelanting. Ia menerima kerosakan dan tanda. Dua daripada lapan ruang sasaran E08 digunakan oleh penjaga dan kristal.
- `bridge.gd` mengurus dummy, kamera, animasi dan VFX melalui kelas arena E08. `overlay.gd` menambah jam, HP pangkalan dan keputusan perlawanan.

Masquerade of Lies, Hidden Trap, Splitting Dynamite, Mirror Feint dan Horn of Catastrophe menggunakan peraturan E08. Semakan langsung mengesahkan serangan asas 90, letupan E 400, klon 300, R 900 bagi setiap dummy tanpa bonus dan pengurangan 150 mana sekali. Dua dummy menerima dua tanda, stun dan airborne. Root daripada klon dan tempoh zon diuji hingga tamat. Tiada fail suara disertakan.

[Marisa](review/E09/marisa_arena.png) · [Serangan](review/E09/marisa_basic.png) · [Perangkap](review/E09/marisa_trap.png) · [Kad](review/E09/marisa_dynamite.png) · [Klon](review/E09/marisa_feint.png) · [Hon](review/E09/marisa_ultimate.png)
