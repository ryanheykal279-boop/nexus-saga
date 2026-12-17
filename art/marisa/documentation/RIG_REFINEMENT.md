# Marisa E06 · Panduan rig

Pilih **MARISA_001 • E06** dalam Blender 4.3.2. Fail dibuka pada bingkai 1 dengan semua pelaras bernilai sifar dan tiada Action aktif. Semua arahan di bawah merujuk kepada kiri dan kanan anatomi Marisa. Dia menghadap −Y dan kirinya di +X.

## FK, IK dan jari

35 tulang E05 mengekalkan nama, induk, sambungan serta kedudukan rehat. Root → Pelvis → Spine → Chest menggerakkan badan. Kepala bertaut pada Neck, lengan melalui Clavicle dan kaki pada Pelvis. Sepuluh tulang sekunder E05 untuk rambut, tanduk, loceng dan tabard kekal. Lapik topi mengikut Head. Lihat [peta induk dan pemberat](../review/E06/verify.json).

1. Pilih armature dan buka **Object Properties → Custom Properties**. Gerakkan tulang melalui Pose Mode. FK aktif apabila pelaras IK bernilai 0.
2. Pada sisi L atau R, naikkan pelaras dalam jadual ke 1 untuk IK penuh. Gerakkan sasaran dengan G, kemudian laraskan pole. Pada 0.5, tulang mengambil kedudukan perantaraan.
3. Untuk mengekalkan pose ketika beralih, sejajarkan sasaran dengan pergelangan dan pole dengan satah bengkok terlebih dahulu. Tiada padanan FK/IK automatik. Kembali ke 0 untuk menyunting FK asal.
4. Putarkan Hand dan Foot secara manual untuk orientasi hujung. Sasaran hanya mengawal kedudukan hujung dua tulang. Regangan IK dimatikan.

| Pelaras | Sasaran | Pole | Rantai |
|---|---|---|---|
| IK_Arm_L | IK_Hand_L | Pole_Elbow_L | UpperArm_L → LowerArm_L |
| IK_Arm_R | IK_Hand_R | Pole_Elbow_R | UpperArm_R → LowerArm_R |
| IK_Leg_L | IK_Foot_L | Pole_Knee_L | UpperLeg_L → LowerLeg_L |
| IK_Leg_R | IK_Foot_R | Pole_Knee_R | UpperLeg_R → LowerLeg_R |

Lapan kawalan ini berinduk pada Root dan tidak mengubah bentuk mesh secara langsung. Sudut pole ditentukur pada paksi tulang rehat. Ujian mengalih tangan 90 mm ke luar, 190 mm ke depan dan 130 mm ke atas. Kaki bergerak 15 mm ke luar, 20 mm ke depan dan 25 mm ke atas. Ralat maksimum IK penuh ialah 0.007896 mm. Pada sasaran tetap, anjakan pole siku 74 mm mengalih siku 13.35 mm dan anjakan pole lutut 48 mm mengalih lutut 15.75 mm.

Koleksi **Digits** menambah Index, Middle, Ring, Little dan Thumb bagi setiap Hand. Putarkan satu tulang bagi setiap jari. Pemberat tapak tangan beralih secara beransur di celah jari. Lengkungan ujian 18° menggerakkan bucu sehingga 23.03 mm. Jumlah keseluruhan ialah 53 tulang. Tiada tulang ruas tambahan.

## Mata dan ekspresi

Gunakan Look_X dan Look_Z dari −1 hingga +1. Nilai positif memandang ke kiri Marisa dan ke atas. Pada satu paksi, pusat pupil bergerak sehingga 3.8 mm mendatar atau 1.9 mm menegak. Kedua-dua pupil bergerak serentak. Pengubah Geometry Nodes E06 mengikut lengkung soket 002C pada 12 bahagian mata. Ia mengecilkan gerakan dekat tepi kelopak serta mengehadkan jumlah gerakan pepenjuru. Kelipan, ketawa dan kenyitan mengurangkan anjakan. Kekalkan Eye_L/R pada kedudukan asal semasa menggunakan pelaras ini.

Keadaan asal merangkumi **Neutral** dan 15 pelaras E05. Smile, Laugh, Surprised, Curious, Thinking, Wink_L, Wink_R, Determined, Annoyed, Sad, Blink_L, Blink_R, Jaw_Open, Mouth_Open dan Mouth_Frown kekal pada rig. Neutral bermaksud semua nilai sifar. Kesemua 86 blok bentuk pada 15 mesh sepadan dengan E05 mengikut nama dan hash koordinat. Terdapat 15 asas dan 71 bentuk relatif.

- **Thinking** mengangkat pandangan 0.85 mm sambil mengalihkannya 2.6 mm ke kiri. Kelopak kiri mengecil 46% dan kanan 6% melalui pemacu Blink.
- **Determined** mengecilkan kedua-dua kelopak sebanyak 24% dengan pandangan terus. Corak kening dan mulut asal dikekalkan.
- [Lapan potret perbandingan](../review/E06/face_sheet.png) menunjukkan kedua-dua ekspresi, neutral, separuh kelipan dan empat arah. Perbezaan anjakan dua pupil di bawah 0.001 mm. Ralat relatif maksimum pada tanda pipi dan sisipan mata di bawah 0.00008 mm.

## Memainkan klip

Dalam **Dope Sheet → Action Editor**, pilih Action E06 pada armature dan tetapkan julat pratonton menurut [jadual ujian](ADVANCED_DEFORMATION_TESTS.md). Klip menggunakan FK pada 20 fps. Biarkan empat pelaras IK pada 0 ketika memainkan klip. Fail menyimpan tujuh Action dengan Fake User. Hujung gelung menduplikasi sampel awal. Untuk main balik berulang, gunakan bingkai 1–40 bagi Idle dan 1–20 bagi Walk atau Run. Untuk kembali ke neutral tanpa menyimpan perubahan, buka semula fail asal.
