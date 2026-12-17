# Marisa E08 · Panduan rakaman pemilik

**E08 mengandungi 11 slot kosong.** Tiada suara dirakam, dijana atau dimasukkan. Semua kesan audio dalam folder sfx merupakan nada, derau dan instrumen sintetik. Draf dialog di bawah untuk pertimbangan pemilik.

## Arah persembahan

Gunakan gaya penghibur yang menikmati helah sendiri. Ucapkan dengan jelas dalam Bahasa Melayu Malaysia. Senyuman boleh didengar pada hujung ayat. Untuk perangkap, rendahkan suara seolah-olah berkongsi rahsia. Untuk Ultimate, buka nada seperti pengacara yang mengundang penonton. Ketika HP rendah, kekalkan ketenangan dengan sedikit nafas pendek. Untuk jatuh, biarkan kata terakhir beransur perlahan. Beri ruang kepada hon, dentingan mark dan letupan.

## Senarai acara dan fail yang diperlukan kemudian

Masa ialah sela selepas pencetus. Rakaman belum wujud. Sasaran panjang ialah panduan lakonan.

| ID acara | Pencetus | Sela | Draf dialog | Sasaran | Nama fail |
|---|---|---:|---|---:|---|
| MARISA_IDLE | 10 s tanpa gerak atau serangan, berulang ketika hidup | 0 | Sunyi betul. Siapa nak main? | 1.8 s | idle_01.wav |
| MARISA_ATTACK | Space diterima | 0 | Tangkap! | 0.4 s | attack_01.wav |
| MARISA_TRAP | Q diterima | 0 | Langkah baik-baik. | 0.9 s | trap_01.wav |
| MARISA_DYNAMITE | E diterima | 0 | Kad istimewa! | 0.8 s | dynamite_01.wav |
| MARISA_FEINT | Dash bermula | 0 | Yang mana satu? | 0.9 s | feint_01.wav |
| MARISA_ULTIMATE | Hon bermula | 0 | Mari mulakan karnival! | 1.2 s | ultimate_01.wav |
| MARISA_CAUGHT | Musuh memijak perangkap | 0.10 s | Dah kena! | 0.5 s | caught_01.wav |
| MARISA_HIT | Marisa cedera dan masih hidup | 0 | Eh! | 0.25 s | hit_01.wav |
| MARISA_LOW | HP turun daripada atas 25% kepada 25% atau kurang, masih hidup | 0.20 s | Masih ada satu helah. | 1.3 s | low_01.wav |
| MARISA_FALL | HP mencapai sifar | 0.05 s | Tirai... labuh. | 1.1 s | fall_01.wav |
| MARISA_RESPAWN | Arena dibuka atau G ditekan | 0.10 s | Satu lagi pusingan! | 1.0 s | respawn_01.wav |

## Kontrak teknikal

[voice.json](../godot/E08/prototype/marisa/voice.json) memetakan kunci dalaman kepada ID, sela dalam langkah 60 Hz, teks dan nama fail cadangan. [sound.gd](../godot/E08/prototype/marisa/sound.gd) menyediakan `voice_slots` bertipe AudioStream, pemain suara berasingan serta isyarat `voice_triggered(id, line, frame)`. ID digunakan sebagai kunci. Nama fail hanyalah metadata. Tiada muatan fail yang belum wujud.

Acara berulang jenis sama pada langkah yang sama digabungkan. Jatuh membatalkan giliran tertunda dan G menghentikan semua saluran. Jika pemilik meluluskan rakaman kemudian, gunakan sumber mono WAV 48 kHz bersih dan pautkan rakaman milik pemilik kepada ID sebelum panggilan reset pertama. Pemain tunggal menggantikan baris terdahulu. Campuran suara, keutamaan dan had pengulangan persembahan masih memerlukan ujian selepas rakaman.
