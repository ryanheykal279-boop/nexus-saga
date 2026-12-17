# E05 · Struktur rig Marisa

Buka [model v001](../models/MARISA_001_E05_rig_v001.blend) dalam Blender 4.3.2. Pilih armature **MARISA_001 • E05**, kemudian gunakan Pose Mode. Semua tulang bermula dalam pose rehat D04. Gunakan R untuk putaran setempat atau G pada Root untuk mengalih keseluruhan watak. Untuk pulih, pilih semua tulang dalam Pose Mode dan gunakan Alt+R, Alt+G dan Alt+S. Tetapkan semula semua kawalan ekspresi pada objek kepada 0. Simpan perubahan percubaan ke versi berasingan.

| Hadapan | Sisi |
|---|---|
| ![Tulang dari hadapan](../review/E05/rig_front.png) | ![Tulang dari sisi](../review/E05/rig_side.png) |

## Hierarki FK

Terdapat **35 tulang**. Akhiran L ialah kiri Marisa (+X) dan R ialah kanan (−X). Hadapan watak menghala ke −Y dan Z ke atas. Tulang kawalan tambahan mempunyai warna tersendiri dalam paparan teknikal.

| Rantaian | Bilangan | Kegunaan |
|---|---:|---|
| Root → Pelvis → Spine → Chest → Neck → Head | 6 | Pergerakan keseluruhan, badan, leher dan kepala |
| Chest → Clavicle → UpperArm → LowerArm → Hand, L/R | 8 | Dua tulang selangka membolehkan bahu naik dan turun secara berasingan daripada lengan |
| Pelvis → UpperLeg → LowerLeg → Foot → Toe, L/R | 8 | Pinggul, lutut, buku lali dan bahagian hadapan kasut |
| Head → Jaw, Eye_L dan Eye_R | 3 | Dagu dan penjajaran mata |
| Head → HairFront, HairSide_L, HairSide_R, HairBack | 4 | Poni, helaian tepi dan lapisan belakang |
| Head → Horn → Bell, L/R | 4 | Lenturan tanduk dan ayunan loceng secara manual |
| Pelvis → TabardFront dan TabardBack | 2 | Panel pakaian di hadapan dan belakang |

Koleksi tulang Body, Face dan Secondary boleh diasingkan. Dalam render teknikal, sian mewakili badan, merah jambu untuk wajah dan emas untuk kawalan sekunder. Titik dan bentuk tulang dalam render dijana sementara daripada koordinat kepala serta ekor tulang Blender yang dinilai. Garis putus-putus menunjukkan hubungan induk yang tidak bersambung. Sebahagian tulang terlindung oleh unjuran tulang lain dalam pandangan ortografik. Tiada geometri rajah disimpan pada model.

## Pemberat dan ruang koordinat

- **203 objek** menerima modifier Armature dengan Preserve Volume. Setiap bucu mempunyai jumlah pemberat tulang 1 dalam toleransi 0.00001, maksimum empat tulang per bucu. Kumpulan terdahulu seperti Wardrobe.visible kekal berasingan daripada jumlah ini. **33 objek** lagi mengikut tulang kepala atau mata secara tegar. [Jadual ikatan dan hierarki setiap objek](../review/E05/verify.json).
- **Anatomi** mengekalkan topeng pakaian D04. Urutan modifier ialah Mask, E05 • rest space, kemudian FK skin. Objek badan menggunakan Head sebagai induk dan nod geometri menukarkan rangkaian bucu kepada ruang tempatan yang diperlukan sebelum skinning. Susunan ini membolehkan topeng shader D04 berasaskan koordinat objek mengikut putaran kepala sambil mengelakkan putaran berganda pada badan. Kekalkan urutan tersebut. Kumpulan geometri tambahan ini tidak mengubah sembilan kumpulan shader.
- **Bahu dan lengan** berkongsi putaran dada, selangka dan lengan atas pada hiasan bahu. Puff serta lengan bawah mengikuti medan pemberat mengikut kedudukan. Hujung ruf pergelangan menerima sebahagian gerak tangan. Tidak perlu tulang khusus pada puff atau manset untuk ujian ini. Tangan bergerak sebagai satu unit.
- **Pinggul** menggunakan peralihan beransur pada kedua-dua sisi. Jalur tengah pangkal paha mengikut pelvis sehingga kedua-dua kaki berpisah. Panel sisi dan jambatan seluar menggunakan lengkung yang sama berhampiran tali pinggang. Semasa mengangkat paha, kawal TabardFront secara berasingan supaya panel melepasi lutut.
- **Kepala** menggerakkan penutup, cincin emas, mata dan tanda pipi. Akar rambut kekal di kepala. Bahagian hujung menerima pergerakan tambahan. Loceng dan belahan emas ikut tulang yang sama. Tiada simulasi fizik atau sistem IK.

## Cara audit

Lihat [kod rig](../src/E05/rig.py) untuk titik sendi dalam mm dan [poses.py](../src/E05/poses.py) untuk putaran dalam darjah relatif kepada paksi rig pada keadaan rehat. Nilai di situ ditukar kepada ruang tempatan setiap tulang. Memasukkan nombor sama terus ke medan Euler setempat boleh menghasilkan pose berbeza. [Ujian deformasi](DEFORMATION_TESTS.md) menentukan julat yang benar-benar disemak.
