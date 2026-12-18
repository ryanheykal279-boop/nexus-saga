# E12 · Kos pemaparan Mirror Feint

**Dengan satu klon, panggilan lukisan turun daripada 985 kepada 769** pada 1280 × 720. Itu menjimatkan 216 panggilan bagi seluruh bingkai (21.9%). Berbanding bingkai yang sama tanpa klon, kos tambahan klon dan kesannya turun daripada 246 kepada 30 panggilan (87.8%). Masa bingkai purata meningkat dalam sampel Cloud ini. Prestasi telefon Android masih belum diukur.

[Tangkapan sebelum](review/E12/mirror/before/clone.png) · [Tangkapan selepas](review/E12/mirror/after/clone.png) · [Log sebelum](review/E12/mirror/before/profile.log) · [Log selepas](review/E12/mirror/after/profile.log) · [Semakan geometri](review/E12/mirror/geometry.log)

## Hasil pada hos Cloud

Setiap pasangan angka menunjukkan **sebelum → selepas**. Bilangan panggilan lukisan kekal sama sepanjang 20 bingkai bagi setiap sampel. Bilangan primitif sepadan antara kedua-dua versi bagi setiap keadaan.

| Keadaan | Panggilan lukisan | Primitif | Purata ms/bingkai | FPS | Memori statik MiB | Memori video MiB |
|---|---:|---:|---:|---:|---:|---:|
| Marisa tanpa klon | 739 → 739 | 262 243 | 245.68 → 251.10 | 4.07 → 3.98 | 58.03 → 57.21 | 63.18 → 67.10 |
| Marisa + satu klon | 985 → 769 | 434 675 | 336.31 → 357.52 | 2.97 → 2.80 | 58.59 → 57.25 | 63.14 → 67.06 |
| Marisa + klon + letupan F, ujian beban | 986 → 770 | 435 467 | 355.73 → 359.97 | 2.81 → 2.78 | 58.63 → 57.29 | 63.17 → 67.09 |
| Letupan sebenar selepas klon tamat | 731 → 731 | 258 615 | 241.05 → 242.07 | 4.15 → 4.13 | 58.86 → 57.51 | 63.31 → 67.23 |

[Rekod asal galeri](review/E12/visual.log) kekal pada 985 panggilan dan 434 687 primitif. Ujian terkawal ini mengukur semula versi asal dan versi baharu dengan pose klon yang sama. Bingkai gelombang minion (718 panggilan) menggunakan lokasi dan kesan yang berbeza.

## Perubahan visual dan kos

[Penyediaan klon](e12/fx/echo_mesh.gd) menggabungkan 217 permukaan yang serasi pada 209 nod menjadi satu permukaan yang menggunakan bahan kaca. Sebanyak 27 nod dengan animasi *blend shape* kekal berasingan. Jumlah permukaan klon turun daripada 245 kepada 29. Bilangan bucu (99 810) dan segi tiga (172 294), rangka, gerakan Idle serta model hero asal dikekalkan. [Ujian geometri](review/E12/mirror/geometry.log) turut merekodkan masa penyediaan pertama 75.625 ms dan penggunaan semula 1.621 ms dalam satu proses tanpa paparan.

Pada saiz permainan, siluet, jejak lompatan, serpihan dan penanda tanah kelihatan utuh. Susunan lapisan lut sinar berubah sedikit. Bahagian dada klon kelihatan lebih cerah. Dalam kawasan 64 × 112 piksel bermula di (464, 304) dari kiri atas, purata beza mutlak bagi saluran RGB ialah 4.70 daripada 255. Air dan tumbuhan terus bergerak mengikut masa shader.

Memori video yang dilaporkan Godot naik kira-kira **3.92 MiB** apabila mesh gabungan disimpan, termasuk semasa klon tersembunyi. Memori statik turun 1.34 MiB dalam sampel satu klon. Kedua-dua bacaan meliputi keseluruhan adegan dan perlu ditafsir secara berasingan. llvmpipe menggunakan CPU dan RAM hos. Bilangan segi tiga serta lapisan kaca masih tinggi. Ujian telefon perlu menyemak masa bingkai, memori, pemanasan peranti dan rupa kaca ketika klon bergerak atau terkena serangan.

## Zarah dan kesan Marisa

Kedua-dua versi memberi hitungan yang sama. [Skrip ujian](tests/e12/mirror_profile.gd) mengira panggilan sebenar kepada [dua kumpulan ImmediateMesh](e12/fx/batch.gd) ketika geometri disediakan. Setiap sprite, segmen reben atau panggilan terus kepada `quad` menghasilkan satu segi empat. Lajur pecahan menggunakan urutan **sprite / reben / quad terus**. Segi empat aktif mempunyai alfa positif dan luas bukan sifar sebelum pemotongan kamera. Enam sprite bintang perangkap dalam tiga baris pertama bersaiz sifar.

| Keadaan | cut | glow | Aktif cut + glow | Jumlah dihantar | Penanda tanah |
|---|---:|---:|---:|---:|---:|
| Tanpa klon | 38 / 80 / 48 | 9 / 16 / 0 | 160 + 25 = 185 | 191 | 2 |
| Satu klon | 43 / 80 / 48 | 9 / 16 / 0 | 165 + 25 = 190 | 196 | 3 |
| Klon + letupan ujian | 58 / 94 / 62 | 24 / 30 / 0 | 208 + 54 = 262 | 268 | 4 |
| Letupan sebenar | 15 / 14 / 14 | 15 / 14 / 0 | 43 + 29 = 72 | 72 | 1 |

Klon menambah lima serpihan. Letupan menambah 72 segi empat aktif. Semua sampel merekodkan sifar pemancar `GPUParticles` dan `CPUParticles` yang aktif (2D dan 3D). Hitungan di atas hanya meliputi kelompok `cut` dan `glow` dalam [kesan kemahiran](e12/effects.gd), termasuk kemahiran lain yang masih kelihatan.

## Kaedah dan pengulangan

1. [Skrip galeri](tests/e12/capture.gd) menyediakan adegan Marisa bersama HUD hingga 11 langkah selepas pelepasan F (11/60 saat). Kamera ortografik bersaiz 14, kedudukan hero, unit dan kesan latar sama untuk tiga keadaan pertama. Pose Idle klon ditetapkan pada masa sifar. Untuk keadaan pertama sahaja, skrip mengetepikan klon dan kesan khusus klon.
2. [Permainan](e12/arsenal.gd) memadam klon sebelum meletupkannya. Untuk mengukur pertindihan, skrip ujian menambah kesan F berjejari 3 m pada separuh tempoh 0.36 saat tanpa menyebabkan kerosakan. Kemudian skrip membuang kesan ujian dan membiarkan simulasi berjalan. Klon tamat selepas 4 saat dengan 124 HP. Skrip mengukur letupan sebenar 10 langkah kemudian dengan kamera dikembalikan ke posisi asal. Keadaan dunia sudah berubah dalam baris terakhir.
3. Setiap keadaan melalui lima bingkai pemanasan. Skrip mengukur 20 selang `RenderingServer.frame_post_draw` dengan `Time.get_ticks_usec()`. FPS ialah 20 dibahagi jumlah saat sebenar. Simulasi dijeda semasa pengukuran. Penyediaan geometri kesan dan penyimpanan PNG berlaku di luar sela masa itu. Log mengandungi tempoh setiap bingkai, panggilan lukisan, primitif serta bacaan akhir `MEMORY_STATIC` dan `RENDER_VIDEO_MEM_USED` dalam bait.
4. Godot 4.7.2, Linux, Xvfb, OpenGL Compatibility, Mesa 25.0.7 llvmpipe, tiga utas. Godot melaporkan `vsync=0` dan `max_fps=0`. Pemacu memberi amaran bahawa penukaran mod V-Sync tidak disokong. Tiada kadar bingkai tetap digunakan. Sampel tunggal bagi setiap keadaan terdedah kepada turun naik beban hos dan tidak merangkumi seluruh kos simulasi perlawanan.

Jalankan dari akar projek yang telah diimport. Gunakan paparan Xvfb yang kosong dan direktori keluaran baharu. Untuk mengulang ukuran sebelum pengoptimuman, gunakan salinan projek berasingan dengan fail `e12/effects.gd` daripada komit `bc2bbb0e9b4f2848da169664ddfe314700e34b08`. Log menyertakan SHA-256 fail tersebut bagi kedua-dua versi.

```sh
export DISPLAY=:150 LIBGL_ALWAYS_SOFTWARE=1 LP_NUM_THREADS=3
xvfb=$(command -v Xvfb || printf '%s' /tmp/x35/usr/bin/Xvfb)
"$xvfb" "$DISPLAY" -screen 0 1280x720x24 -nolisten tcp &
xvfb_pid=$!
trap 'kill "$xvfb_pid"' EXIT
sleep 1
out=$(mktemp -d)
godot --resolution 1280x720 --audio-driver Dummy --disable-vsync --max-fps 0 \
  --script tests/e12/mirror_profile.gd -- "$out" > "$out/profile.log" 2>&1
cat "$out/profile.log"
echo "$out/clone.png"
```
