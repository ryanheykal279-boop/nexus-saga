# Nexus Saga E12 · APK Android ARM64

**[Muat turun APK debug akhir](release/E12/NEXUS-SAGA-E12-arm64-debug.apk)** · [SHA-256](release/E12/SHA256SUMS) · [Pemasangan dan kawalan](RUN_E12.md)

APK akhir mengandungi pengoptimuman [Mirror Feint](MIRROR_FEINT_E12.md). Tandatangan dan integriti arkib sah. Kesemua 21 semakan ringkas terhadap data APK lulus dalam Godot desktop. **Pemasangan dan pelancaran pada Android belum diuji.**

## Kenal pasti binaan akhir

| Perkara | Nilai |
|---|---|
| Fail | `NEXUS-SAGA-E12-arm64-debug.apk` |
| Saiz | 41 475 168 bait (39.55 MiB) |
| SHA-256 fail | `1c582ff4a6ffdf15c63b36ea4465b821647c3ed1a4ed12c645b6d2f6fff7d819` |
| ID pakej | `com.neoframestudio.nexussaga` |
| Versi | `0.12.0-debug` dengan kod `112` |
| Keperluan | Android 7.0 (API 24) atau lebih baharu, `arm64-v8a`, OpenGL ES 3.0 |
| Sasaran | API 36, paparan landskap, pelancar **Nexus Saga** |
| Eksport | Godot 4.7.2 stable, templat debug Android, OpenJDK 21, Android SDK Build Tools 36.0.0 |

Kedua-dua binaan E12 mempunyai nama fail, manifest dan sijil debug yang sama. Gunakan SHA-256 **fail** untuk membezakannya. Binaan pertama berukuran 41 470 921 bait dengan SHA-256 `77d325e56fb17a344e240ec01d2d7958c3361d953ac16e2c0d8c02513cefdab5`. Binaan akhir bertambah 4 247 bait. Perbandingan entri ZIP mengesahkan skrip baharu `echo_mesh.gdc` bersama pautannya dan perubahan pada `effects.gdc`. Tiada entri dibuang.

## Bukti semakan

| Semakan | Keputusan |
|---|---|
| [Eksport dan tandatangan](release/E12/verification.txt) | Ujian wajib Combat 46/46 dan Arena 21/21 lulus. `apksigner verify --verbose` mengesahkan satu penandatangan dengan skim v2 dan v3. |
| [Manifest](review/E12/manifest.txt) | `aapt dump badging` dan `aapt dump xmltree` mengesahkan versi, ABI tunggal, mod debug serta tindakan MAIN dan kategori LAUNCHER. |
| [Arkib dan aset](review/E12/packed.log) | CRC lulus tanpa entri pendua. Manifest, DEX, enjin ARM64 dan data projek tersedia. Model dan tekstur asal Hana sepadan bait demi bait. Pautan adegan, skrip, UI, model dan bunyi Marisa sah. Tiada fail ujian atau bahan tandatangan peribadi dikesan. |
| [Ujian ringkas data APK](review/E12/packed.log) | 21/21 lulus tanpa ralat atau amaran Godot. Semakan meliputi pemilihan hero, pergerakan, pembatalan bidikan, Q/E/F/R Marisa, kemusnahan teras, kemenangan, ulang main dan pemuatan Hana. |

[Skrip semakan](tools/verify_e12.py) menggunakan `--smoke` untuk menjalankan [ujian akhir](tests/e12/final_smoke.gd) dengan `--main-pack` daripada data APK yang diekstrak. Klon memaparkan 29 permukaan berbanding 245 pada Marisa. Kedua-duanya mengekalkan 99 810 bucu dan 516 882 indeks. Bilangan ini menerangkan geometri model. Prestasi telefon masih belum diukur.

[Log data APK pertama](review/E12/packed_before_batch.log) merekodkan 108 semakan pertempuran, 69 semakan adegan dan 12 semakan penggantian aset yang lulus sebelum perubahan klon. Set 189 semakan itu tidak diulang pada APK akhir.

## Pasang untuk ujian dalaman

1. Semak SHA-256 APK dan pastikan telefon menyokong ARM64. Buka fail melalui aplikasi Fail dan benarkan pemasangan daripada aplikasi tersebut jika diminta. Matikan semula kebenaran selepas pemasangan.
2. Buka **Nexus Saga**, pilih **Marisa**, kemudian ketik **Main sebagai Marisa**. Selepas ketibaan, cuba **Cermin** dan perhatikan bayangan di titik asal. Kembali ke menu dan cuba **Hana**.
3. Untuk pemasangan USB, ikut [arahan ADB](RUN_E12.md#pasang-pada-android). Jika tandatangan binaan lama berlainan, lindungi data aplikasi sebelum mempertimbangkan nyahpasang.

[ADB](review/E12/adb.txt) tidak menyenaraikan peranti dan emulator tiada dalam persekitaran Cloud. [Senarai ujian telefon](KNOWN_ISSUES_E12.md) meliputi pemasangan, bunyi, input serentak, kesesuaian skrin, suhu dan kestabilan perlawanan panjang.
