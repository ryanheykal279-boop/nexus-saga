# E07 · Had dan isu yang tinggal

| Kawasan | Pemerhatian dan kesan |
|---|---|
| Bahan | glTF menyimpan warna PBR asas. Shader Godot menghampiri pencahayaan, pantulan dan kilauan prosedur D04. Bayang dan emas boleh kelihatan berbeza daripada Cycles. Pemeriksa glTF melaporkan dua set UV yang tidak digunakan oleh PBR bagi setiap 245 permukaan. Kedua-duanya diperlukan dalam scene Godot. |
| Kamera | Topi dan corak kontras mudah dibezakan pada jarak permainan. Pada 1280 × 720 tanda pipi dan pupil terlalu kecil untuk semakan tepat dari atas. Gunakan paparan dekat. Klip dekat kamera tiga suku dan potret menyingkirkan kanopi di hadapan kamera, yang boleh memotong unsur latar berhampiran sempadan. |
| Tapak dan lantai | Walk dan Run ialah ujian di tempat dengan anjakan melalui pengawal. Tiada kunci tapak IK masa nyata. Gelinciran mendatar dan jurang kecil pada tepi lambang timbul boleh berlaku apabila dua kaki berada di aras berbeza. Bayang dan lingkaran menggunakan satu satah pada pivot termasuk semasa jatuh. |
| Deformasi | Godot menggunakan skinning linear. Pemampatan corak dalaman lutut pada fleksi tinggi dan lipatan tabard asal E06 masih boleh kelihatan. Pandangan pepenjuru mata menggunakan gabungan empat bentuk. Tiada simulasi kain. Tiada kecacatan kritikal dikesan pada sampel dan tangkapan ujian. Semua kemungkinan campuran dan sudut kamera belum diperiksa. |
| Kos paparan | 236 mesh dan 172,294 segi tiga dikekalkan. Belum ada ujian kadar bingkai peranti mudah alih, LOD atau pengoptimuman akhir. Skrin maya Mesa melaporkan V-Sync tidak boleh ditukar semasa tangkapan. Tiada ralat shader atau import dalam ujian akhir. |
| Prototaip | HP kekal penuh. Attack, SkillCast1, HitReaction dan DeathFall hanya mencetuskan animasi. Tiada aturan kerosakan, pemasa cooldown, musuh, VFX akhir, APK atau sambungan rangkaian. Gerakan dibataskan kepada kawasan ujian. Sentuhan diuji secara simulasi. |

Semak [laporan E07](PHASE_E07_REPORT.md). Sebarang kerja susulan memerlukan mandat pengasas.
