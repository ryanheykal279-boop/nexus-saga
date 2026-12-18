# E11 • Peta MOBA, bidikan dan binaan Android

[APK debug ARM64](release/E11/NEXUS-SAGA-E11-arm64-debug.apk) · [Kawalan dan pemasangan](RUN_E11.md) · [Sejarah](PROGRESS.md) · [Batasan](KNOWN_ISSUES_E11.md)

**Keputusan** — Prototaip solo boleh dijalankan di Godot desktop dari Pilih Hero hingga keputusan perlawanan. Eksport Android lulus semakan fail dan tandatangan. Tiada telefon atau emulator tersedia untuk ujian pemasangan.

![Pertemuan minion di sungai](review/E11/river.png)

## Perubahan permainan

| Bahagian | Tingkah laku E11 |
|---|---|
| Bidikan | Satu jari mengawal kayu ria, satu lagi memegang skill. Lingkaran jarak, garis, radius dan titik akhir dikira daripada koordinat dunia. Seret melebihi 12 unit paparan untuk membidik, 92 untuk jarak penuh, lepas melebihi 146 untuk batal. Semak mana, cooldown dan lokasi sekali lagi semasa dilepaskan. |
| Marisa | Q meletakkan perangkap pada tanah sah, E bergerak ke titik letupan, F menguji halangan setiap 0.14 unit atau kurang, R menunjukkan kawasan impak dengan kelewatan 0.55 s. AUTO mengutamakan kunci sasaran yang sah. Tiada perangkap pada arah lalai. |
| Peta | 84 × 56 unit dengan dua base, tiga lane, sungai, jungle kedua-dua belah, laluan pintas, 20 dinding dan 12 semak. Kamera ortografik mengikuti hero dari atas dengan zum 14–29 dan saiz minimum 22 semasa membidik. |
| Jungle | Enam kem termasuk Wisp, Elite dan Penjaga Relik. Amaran 3 s sebelum kem muncul. Serangan boleh dielak dalam 0.62 s sebelum HP dan mana berkurang. Monster pulang dan pulih apabila pemain berundur. Masa muncul semula 26 s atau 65 s bagi penjaga. Bonus serangan 35% selama 40 s. |
| Tower | Tiga setiap pasukan, 2,100 HP, jarak 8.4, 155 kerosakan setiap 1.15 s. Minion diutamakan. Amaran, pancaran, bar HP dan penyingkiran halangan selepas musnah. |
| Minion | Setiap lane menerima dua melee, satu ranged dan satu siege bagi setiap pasukan. Wave pertama pada 3 s, seterusnya setiap 19 s. Minion membalas serangan hero, menyerang minion dan struktur. Siege mendapat pengganda 1.65 pada struktur. |
| Spawn dan keputusan | Hero dilindungi dan dikunci 1.6 s, muncul semula 6 s selepas mati. Hana turun bersama lingkaran biru, Marisa dengan berlian ungu dan emas. Apabila HP kristal habis, simulasi berhenti sekali sahaja. Kamera beralih, bergegar dan 20 serpihan berterbangan. Selepas 1.85 s, pilih Main semula atau Pilih hero. |
| HUD | Peta mini, masa, HP dan mana, bar unit, penanda sasaran, cooldown, kiraan wave, Relik, spawn dan amaran bahaya. Butang menggunakan kedudukan relatif kepada skrin. |

## Bukti dan kaedah

| Ujian | Keputusan |
|---|---|
| [E11 daripada sumber](review/E11/check.log) | 67/67. Input sentuh Godot serentak, tetikus, papan kekunci, bidikan, batal, peluru, dash, tower, minion, kem, respawn, keputusan tunggal, ulang main dan kedua-dua hero. |
| [Data APK pada Godot desktop](review/E11/packed.log) | 67/67 yang sama selepas mengekstrak direktori assets sebagai pek berasingan. Pelancaran scene utama dan pertukaran scene lulus tanpa ralat. Ini menguji kandungan eksport sahaja. |
| [Regresi E09](review/E11/legacy.log) | 105/105. Penyesuai ujian memilih semula scene latihan asal dalam proses tersebut. |
| [Peraturan E08](review/E11/rules_E08.json) dan [arena E08](review/E11/arena_E08.json) | 391 semakan peraturan dan 14,607 semakan arena tanpa ralat. Kedua-dua JSON sepadan bait demi bait dengan rekod E09. |
| [Eksport dan tandatangan](release/E11/verification.txt) | Combat 46/46, Arena 21/21. CRC, AndroidManifest.xml, classes.dex, pustaka ARM64 dan project.binary lulus. Tandatangan v2 dan v3 disahkan. |
| [Manifest Android](review/E11/manifest.txt) dan [ADB](review/E11/adb.txt) | Pakej dan entri MAIN serta LAUNCHER ditemui. Tiada peranti tersambung. |
| Integriti sumber | 500 entri Hana dan 41 entri asas lulus semakan SHA-256. Tiada perbezaan daripada E09 dalam art, assets, game, roster atau prototype/marisa. |

Dalam ujian laluan, minion sebelum ini tersekat pada tower sendiri. Titik laluan di kedua-dua sisi menara membetulkan keadaan ini. Ujian meliputi enam formasi yang melalui tower sendiri. Laluan Marisa dari spawn hingga kemenangan menggunakan gerakan, serangan dan skill sah mengambil 34.70 s dalam simulasi. Ujian lain mengenakan kerosakan terus pada kedua-dua base ketika wave, dash dan peluru aktif untuk menyemak pengakhiran tunggal.

Eksport percubaan pertama tertinggal fail mentah Hana dalam direktori yang diabaikan oleh pengimport Godot. Plugin eksport kini membungkus dua PNG dan tiga GLB pada laluan asal. Preset memasukkan lod.cfg. Pemeriksa membandingkan semua enam fail dengan sumber dan menyemak scene import Marisa.

## Aset dan rakaman

- Versi asal E09 ialah `7975707201998b735447cb27e3ae8e5eabeae171`. Semakan branch Marisa mendapati E08 pada `539faba71ce4a844de1037b2ee711b7239b08c26` bertarikh 17 Disember 2026 menggunakan GLB E07. Daripada 58 fail Marisa, hanya penyesuaian E09 dalam effects.gd dan hud.gd berbeza. Semakan E10 `63f0b9c` pada 18 Disember tidak menemui model atau audio Marisa yang lebih baharu dalam prototype/marisa.
- SHA-256 model Marisa kekal `821edaf38cdbea2c4724ff622f745e20534a1ad8b3cb23c0bab3f7b3ec4e84f0`. Hana menggunakan display.gd dan shader asal tanpa pengubahsuaian. Tiada model dibina semula.
- 11 slot suara Marisa kosong. **Audio sementara** menggunakan mark untuk spawn Marisa, zone untuk Hana dan horn untuk kemenangan. Tiada suara dijana. Isikan spawn_voice dan win_voice dalam scene hero apabila rakaman sah tersedia.
- [Spawn Hana](review/E11/hana_spawn.png) · [Spawn Marisa](review/E11/marisa_spawn.png) · [Jungle](review/E11/hana.png) · [Bidikan](review/E11/marisa.png) · [Pecahan kristal](review/E11/marisa_break.png) · [Keputusan](review/E11/marisa_victory.png)
- [960×540](review/E11/marisa_960x540.png) · [1280×720](review/E11/river.png) · [1600×720](review/E11/hana_1600x720.png). Tangkapan Godot desktop menggunakan Mesa llvmpipe dan Xvfb. Skrip capture.gd mengawal posisi, unit, masa dan kerosakan kristal untuk memeriksa paparan secara berulang. Tiada penjanaan imej. [Log grafik](review/E11/draw.log).

## Senarai aset baharu

| Laluan | Kandungan |
|---|---|
| e11/select.tscn, hana.tscn, marisa.tscn | Pilihan hero dan dua scene perlawanan. |
| e11/prop.tscn, prop.gd, sculpt.gd, visuals.gd | Geometri sementara base, tower, minion, monster dan serpihan. Pasang PackedScene berakar Node3D dalam Actors.replacements, contohnya tower_0 atau siege_1. Akhiran 0 untuk Azure, 1 untuk Crimson dan 2 untuk neutral. |
| e11/map.gd, field.gd, ground.gdshader, camera.gd | Permukaan, laluan, hiasan, koordinat halangan dan kamera. |
| e11/hud.gd, input.gd, targeting.gd, arsenal.gd | Ikon, penanda, kawalan sentuh, bidikan dan kesan skill. |
| e11/select.gd, match.gd, battle.gd, rules.gd, rules.tres | Aliran scene, simulasi dan masa konfigurasi wave, jungle dan spawn. |
| addons/e11_raw, tests/e11, tools/verify_e11.py | Eksport fail Hana, semakan permainan dan semakan kandungan APK. |
| review/E11 dan release/E11 | Tangkapan sebenar, keputusan ujian, APK dan hash. [Manifest projek](SHA256SUMS) menyenaraikan fail E11 bersama set semakan E09 yang dikemas kini. |

## Binaan Android

Godot 4.7.2 stable, OpenJDK 21, Android Build Tools 36.0.0. Eksport debug tempatan ARM64 sahaja, API minimum 24, sasaran 36. ID `com.neoframestudio.nexussaga`, versi `0.11.0-debug`, kod 111. Saiz 40,954,924 bait. SHA-256 bagi APK

```text
e33ff4294788854dcc3b1367ec502b8bc164919764150e2f365f8132f1eea59d
```

Tiada GitHub Actions, Git LFS atau perkhidmatan berbayar digunakan. Semua kerja disimpan pada branch E11. [Ujian peranti dan isu imbangan](KNOWN_ISSUES_E11.md) masih terbuka.
