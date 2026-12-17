# E07 · Pemulihan dalaman

## V00 · E06 disahkan

Arahan pengasas meluluskan eksport GLB dan prototaip Godot terasing hingga E07, ujian serta penerbitan bersyarat. Tiada kebenaran untuk gameplay, sistem skill sebenar atau VFX akhir. HEAD dan GitHub phase-004-marisa sepadan 59fbc3ae1ea1c24975e221b9ae58c5d2bd1691f1. Semua 284 entri manifes lulus. SHA-256 Blender dan ZIP E06 sepadan dengan mandat. Salinan snapshots/runE07/V00.zip diekstrak dan semua kandungan disahkan sebelum kerja. Blender 4.3.2, Godot 4.7.2, CPU empat bebenang. Kuota tidak dipaparkan. Pembinaan bermula di art/marisa/godot/E07 kerana art/.gdignore mengasingkan bahan sumber daripada projek utama.

## V01 · Eksport dan kamera

Salinan tempatan V01.zip diekstrak dan dibandingkan bait demi bait. GLB dan palet, skrip eksport, projek ujian awal. Semakan visual awal mengesan kanopi pokok melindungi kasut pada sudut tiga suku. Laraskan klip dekat kamera ujian. Tiada perubahan pada arena sumber.

## V02 · Godot dan kawalan

Eksport awal terhenti ketika penyediaan matriks pertukaran paksi. Matriks 4×4 dibetulkan dalam skrip sebelum eksport. Ujian awal mengesan pengurangan keyframe oleh pengoptimum import Godot dan mesh pembantu paparan tulang yang dijana oleh pengimport Blender. Matikan pengoptimum pada AnimationPlayer dan disable_bone_shape ketika membaca semula GLB. Ujian semula mengekalkan 236 mesh serta setiap sampel 173 trek. Salinan tempatan V02 merangkumi skrip, modul Godot dan keputusan pra-render. V00, V01 dan V02 ialah salinan kerja tempatan, bukan kebergantungan projek.

## V03 · Semakan akhir

Sepuluh tangkapan Godot sebenar. Ujian dalam projek mandiri dan projek sementara dengan project.godot, game serta assets asal menghasilkan JSON yang sepadan bait demi bait. Pengesahan arkib akhir berada di luar ZIP dalam recovery/E07_RESTORE.md pada cabang penerbitan.
