# Audit sumber NeoFrame E13

## Fail rasmi

- [NEXUS SAGA — NeoFrame UI System](https://www.figma.com/design/2rMUjBlzoOB57f5r7WCuO0) menggunakan kunci yang diberikan oleh founder, `2rMUjBlzoOB57f5r7WCuO0`.
- Founder melaporkan pelan Education aktif. Sesi Cloud tidak menyediakan penyambung Figma atau alat penyambungan semula. Semakan baharu selepas pengesahan founder menerima HTTP 403 daripada proksi semasa CONNECT untuk www.figma.com dan api.figma.com. Permintaan tidak sampai ke pengesahan identiti Figma. Keahlian pasukan, nama pada pelayan dan akses suntingan belum disahkan.
- **Tiada penulisan ke canvas.** Tiada fail Figma lain dicipta. Tiada page, frame, ID nod atau tangkapan Figma untuk dilaporkan. Spesifikasi, token dan pengimport di sini ialah hasil tempatan. Sebarang ID semasa ujian simulasi hanya milik ujian tersebut.
- Tiada SVG rasmi studio atau eksport loading dalam direktori lampiran, perkongsian dan repositori semasa semakan. `assets/nexus.svg` ialah ikon permainan. Splash menggunakan nama NEOFRAME STUDIO dalam tipografi sementara. Art loading Godot boleh diganti apabila sumber rasmi dapat dibandingkan.

## Asas yang disahkan sebelum suntingan

Working tree E12 bersih. HEAD setempat dan remote `phase-012-premium-moba-visual-upgrade` sepadan pada `6f866ac0436cc118de12908e6f19d5ab4bdf21ad`. Cabang E13 belum wujud di GitHub. Godot 4.7.2 menggunakan GL Compatibility, saiz asas 1280 × 720, mod expand, dan Android ARM64 `com.neoframestudio.nexussaga` versi 112.

Menu asal `e12/select.tscn` memaparkan dua SubViewport. E13 menggunakan satu pratonton aktif serta potret daripada render aset Godot yang sama. Kekalkan model Hana melalui `roster/hana/display.gd`, model Marisa melalui `prototype/marisa/MarisaHero_E08.tscn`, data pertempuran, arena, VFX dan sumber kawalan E12. `prototype/marisa/voice.json` menyenaraikan slot tanpa rakaman. Kekalkan bunyi tanpa pertuturan. Skrip dan reka bentuk baharu diasingkan daripada aset terdahulu.
