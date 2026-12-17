# Marisa E08 · Padanan VFX dan SFX

[Simulasi](../godot/E08/prototype/marisa/kit.gd) menentukan masa impak. [Arena](../godot/E08/prototype/marisa/arena.gd) memadankan animasi dan objek. [Rune](../godot/E08/prototype/marisa/rune.gdshader) dilukis pada satah 3D di bawah watak. [Kesan skrin](../godot/E08/prototype/marisa/effects.gd) menayangkan kedudukan dunia ke kamera aktif. Masa dalam saat relatif kepada input atau peristiwa yang dinyatakan.

| Acara | Klip dan visual | WAV dan masa |
|---|---|---|
| [Serangan](../review/E08/basic.png) | BasicAttack, kad tunggal emas, kilatan 0.40 | basic pada 0 |
| [Pasang Q](../review/E08/trap_hidden.png) | SkillCast1, pratanda, mahkota pada 0.30, bulatan putus-putus | trap_cast pada 0 |
| [Pijak Q](../review/E08/trap_active.png) | Duri magenta, lingkaran ungu, topeng dan bintang | trap, stun, slow dan mark serentak dengan sentuhan |
| [Lontar E](../review/E08/cards.png) | SkillCast1, tiga kad dan petunjuk jejari | card_cast pada 0 |
| [Letupan E](../review/E08/burst.png) | Gelombang ungu magenta, kilauan dan nombor damage | dynamite pada 0.60 |
| [Dash](../review/E08/dash.png) | Run, jejak lavender, [klon](../review/E08/mirror.png) berjalur | dash pada 0 |
| [Klon meletup](../review/E08/clone_root.png) | Cincin pecah, rantai emas jika root | clone_burst ketika HP klon sifar atau 4.00, slow apabila kena |
| [Hon R](../review/E08/horn.png) | SkillCast1, hon emas dan gelombang bunyi ke sasaran | horn pada 0 |
| [Impak R](../review/E08/impact.png) | Kad, letupan bintang, sasaran terangkat, bintang stun | impact pada 0.90, stun dan slow apabila kena |
| [Carnival Zone](../review/E08/carnival.png) | Corak bintang berputar, sempadan emas dan kad bergerak selama 4 s | zone pada 0.90 selama 4 s |
| Pasif | Satu, dua atau tiga topeng dan bar masa. Anak panah biru menandakan slow | mark ketika stack diberi, slow apabila kesan kelajuan dicetuskan |
| H / cedera | HitReaction jika tiada gerakan wajib, nombor merah | hit apabila HP turun tanpa jatuh |
| K / jatuh | DeathFall, pose terakhir kekal hingga G | death apabila HP sifar |

WAV mono 24 kHz, PCM 16-bit. [Skrip sintesis](../src/E08/cues.py) menghasilkan 15 bunyi berbeza tanpa sampel manusia. [Analisis audio](../review/E08/audio.json) menyenaraikan tempoh, puncak amplitud, RMS dan SHA-256. Setiap kesan mempunyai saluran sendiri. Kesan sejenis pada tick yang sama dimainkan sekali walaupun melibatkan beberapa musuh. Peristiwa berikutnya boleh memulakan semula saluran tersebut.

Paparan latihan mengekalkan palet ungu, magenta, lavender dan emas. Sela masa dibaca daripada simulasi, bukan daripada kadar lukisan skrin. Hon ialah elemen visual sementara. Tiada model Fat Clown, suara atau sumber komersial tambahan.
