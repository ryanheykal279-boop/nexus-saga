# E06 · Ujian deformasi lanjutan

[Lembaran pose](../review/E06/poses_sheet.png) · [Tujuh klip](../review/E06/clip_sheet.png) · [Potret](../review/E06/face_sheet.png) · [Ringkasan audit](../review/E06/summary.json)

## Gerakan pendek

Setiap Action menggunakan 20 fps, interpolasi linear antara sampel dan lengkung gerakan yang dibina daripada pose utama. Tempoh diukur antara kunci pertama dan terakhir. Terdapat 176 sela masa selama 8.8 saat dan 183 sampel apabila tujuh bingkai akhir turut diambil kira. Lembaran klip memaparkan enam bingkai setiap Action. Kamera membingkai semula setiap sampel.

| Action | Saat | Bingkai diaudit | Pasangan bersentuhan | Tujuan |
|---|---:|---|---|---|
| E06_Idle | 2.0 | 1–41 | 513–518 | Nafas, kelipan F28, poni dan loceng |
| E06_Walk | 1.0 | 1–21 | 513–515 | Tapak, pertukaran kaki dan panel |
| E06_Run | 1.0 | 1–21 | 513–514 | Hayunan, angkatan tapak dan lutut |
| E06_Attack | 1.0 | 1–21 | 511–516 | Persediaan, jangkauan F11 dan pulih |
| E06_SkillCast1 | 1.5 | 1–31 | 508–516 | Bukaan lengan, pandangan dan tangan |
| E06_Hit | 0.8 | 1–17 | 511–516 | Sentakan F5 dan kembali seimbang |
| E06_Fall | 1.5 | 1–31 | 510–516 | Condong, jatuh terlentang dan reda |

## Bukti pose

| Panel | Fail PNG dalam review/E06 | Pemeriksaan |
|---|---|---|
| 01–02 | idle_neutral, idle_asymmetrical | Rehat asal, berat sebelah pada bahu dan putaran kepala |
| 03–06 | walk_contact, run, attack, skill_cast | Walk F1, Run F4, Attack F11, SkillCast1 F19 |
| 07–10 | dodge, hit_reaction, knockback, death_fall | Condong mengelak, Hit F5, tolakan 24° dan Fall F31 |
| 11 | shoulder_rotation | Selangka kiri 11°, lengan dinaikkan 71° dan diputar ke depan |
| 12 | elbow_max | Had lenturan ujian kanan 130°, kiri 104° |
| 13 | hip_knee_ankle | Paha kiri 58°, lutut 105°, buku lali 36° dan jari kaki 14° |
| 14 | thigh_tabard | Paha kanan dan tabard depan masing-masing 65° |
| 15 | arms_close | Lengan rapat, siku 33° dan 34° |
| 16 | torso_head | Torso 29° dengan leher dan kepala berpusing 34° ke arah bertentangan |
| 17 | expression_extreme | Wink_R 0.8, Smile 0.2 dan Jaw_Open 0.34 bersama putaran, siku dan lutut |
| 18–20 | ik_reach, ik_pole, finger_curl | IK empat anggota, perubahan pole dan lengkungan jari |

## Kaedah dan dapatan

Blender 4.3.2 membuka model dalam proses berasingan dengan autoexec dimatikan. Bagi tiap-tiap [sampel animasi](../review/E06/frames.json) dan [40 ujian statik](../review/E06/poses.json), skrip membina BVH segi tiga dalam ruang dunia selepas modifier. Ia membandingkan semua pasangan objek dengan [asas E05](../review/E05/geometry.json). Ujian kendiri mengecualikan segi tiga yang berkongsi bucu. Semua 236 mesh hadir pada setiap sampel dengan 88,800 bucu dan 172,294 segi tiga. Tiada segi tiga luas sifar, persilangan kendiri atau pasangan objek tambahan dikesan.

Neutral mengekalkan 518 sentuhan. Sebanyak 515 ialah tindanan lapisan rambut, topi dan pakaian dalam kumpulan masing-masing. Tiga yang lain ialah dua sambungan telinga dan pertemuan dua komponen lengkung pipi. Ketika bergerak, sebahagian helai, hiasan dan jahitan berpisah sementara. Daftar mencatat bilangan segi tiga yang bersilang bagi setiap pasangan yang berubah serta nama semua pasangan yang terpisah.

Dalam proses berasingan, Mask dimatikan dalam memori. [28 keadaan badan penuh](../review/E06/cage.json) serta [183 sampel animasi](../review/E06/skin_frames.json) meliputi 118,430 bucu badan. Ujian kendiri di bawah leher menggunakan pemilihan segi tiga berdasarkan ketinggian neutral supaya orientasi jatuh tidak mengubah kawasan pemeriksaan. Tiada persilangan kendiri di kawasan itu dan tiada segi tiga luas sifar. Ujian ini tidak mengukur kedalaman kain terhadap kulit yang sengaja disembunyikan.

## Pembetulan melalui pemberat dan kawalan

- **Mata dan jari.** Had pergerakan di tepi cakera mata dan pada pepenjuru mengelakkan rim tersilang dengan sisipan atau kelopak. Campuran pengaruh berasaskan jarak ke paksi jari menghilangkan lipatan di pangkal jari.
- **Bahu dan dada.** Puff, hiasan bahu dan trim menggunakan peralihan yang sama. Bahagian dalam trim mengikuti dada dan leher berhampiran mantel. Tindanan tambahan dalam 29 keadaan calon V05 hilang selepas pembetulan. Bahagian bawah bodis mengikuti pelvis sehingga melepasi tali pinggang.
- **Lengan dan lutut.** Peralihan siku pada badan dan lengan baju dilebarkan. Pengaruh pelvis yang tersasar ke lengan bawah dibetulkan. Peralihan paha ke betis dilebarkan pada badan serta seluar.
- **Pinggul dan tabard.** Skirt sisi dan tepi emas berkongsi pemberat peralihan dengan seluar. Panel depan dan belakang mengikut paha dalam klip. Panel depan dinaikkan 59° pada ujian lutut ekstrem.
- **Kasut.** Tapak, hujung melengkung, hiasan dan loceng kaki menggunakan campuran Foot dan Toe supaya betis tidak menarik hujung kasut. Batang kasut masih mengikut peralihan asal.
- **Kolar, rambut dan topi.** Kecondongan kepala dilaras semasa tolakan untuk mengelakkan dagu memasuki ruf. Gerakan rambut, tanduk dan loceng dikekalkan kecil. Tiada pembentukan semula geometri.

Lihat [had ujian](KNOWN_ISSUES_E06.md) dan [rekod calon dalaman](../review/E06/STAGES.md).
