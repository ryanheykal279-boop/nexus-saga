# Vulcan / Wrath · Phase V01

Branch `phase-007-vulcan` from E10 Mobile UX `63f0b9c8d969f0f91da770b7c412599d5da71419`. Work only under `art/vulcan`. No gameplay import, skeleton, action, skill or APK. Keep prior checkpoints intact.

## C01 · Recovered mesh assembly

The interrupted session left ten Blender source modules and Cycles studies. There was no saved Vulcan .blend, GLB or texture file on disk. The original front, three-quarter, side and back studies are preserved in `checkpoints/studies`. The original scripts remain under `source`. The recovery script used the original study assembly order and saved the result once.

- Opened `checkpoints/VULCAN_V01_C01.blend` in a second Blender 4.3.2 process. SHA-256 `b973205ebacbf82f7c837928b446a59c7dc28dccd26f70b70754caa2e8f53519`.
- Verified torso with core and branched rear heat lines, upper arms, forearms, two five-digit hands, head, hair, legs, cloth and mantle. The collar and shoulder pieces had already been modeled before the interruption.
- Next checkpoint should refine their profile, rib transitions, heat flow and folds. Texture packing, preview export and final renders pending at this checkpoint.
- Resume directly from the latest saved .blend below. Keep the eight original groups and write changes to a new version. Do not run the recovery script over a checkpoint.

## C02 · Sculpt and surface fit

Saved the new `checkpoints/VULCAN_V01_C02.blend`. The C01 mesh remains intact in its own checkpoint. The working copy received fitted core and spine inlays, tapered intercostal plates, branching heat seams, a smoothed abdominal contour, a tighter cowl, interleaved deltoid covers and three additional crown locks with a fine wisp. The hand webs, facial features, sash, torn panels and greaves remain editable. See `validation/C02.json` for the file hash and the second-process topology audit.

Continue from C02 for packed textures, lighting, final renders and GLB. To reproduce only this refinement in an empty output tree, open C01 with Blender and run `source/refine_v01.py -- intermediate.blend`, then open the intermediate and run `source/contour.py`. Neither stage will replace an existing output.

## C03 · Material checkpoint

Saved and reopened `checkpoints/VULCAN_V01_C03.blend`. All 644 character mesh objects have a repeat UV. Four original 512 × 512 grain maps are packed. The validation record in `validation/C03.json` includes the packed image SHA-256 values. The source .blend has no required external file. The material group `V01 • Magma intensity` exposes a shared HEAT control separate from the iris.

Start the finishing pass with C03. Retain the existing neutral pose and keep review-only lights, floor and cameras out of the GLB. See the latest section for subsequent progress.

## C04 · Editable model and preview

Open `models/VULCAN_V01_WRATH.blend` in Blender 4.3.2. This is the saved finishing pass from C03. The throat now has fitted branching seams and closed islands have outward winding. The Studio collection holds a separate sweep, base, camera and lights for review only. The static `models/VULCAN_V01_WRATH.glb` includes eight body regions. It has been reimported into a separate Blender process, with its 173,325 triangles, 26 materials and four images intact. The preview exporter translates legacy Multiply nodes in the disposable export copy because the stock exporter omitted pigment factors on its first pass.

At this checkpoint the final plates were rendering. To continue, inspect `review` first. For each missing plate, run `blender -b models/VULCAN_V01_WRATH.blend --python-exit-code 1 -P source/plates.py -- review front` from this directory, substituting the missing name from `source/plates.py`. Existing plates are protected. Do not rebuild the character. Verify every image, audit reports and recovery archive before requesting founder review.

## C05 · Turnaround

Front, back, left, right and three-quarter renders were inspected at this checkpoint. Both continuous arm shells contact their mantle, plates, torso and hand at rest. `validation/contacts.json` records those eight tests. `validation/triangle_match.json` compares oriented triangle positions and material identities with the reimported GLB at 0.001 mm precision. Both signatures match.

If interrupted here, preserve these five files and finish only missing plates from C04 instructions. The remaining names at this checkpoint were `face_closeup`, `hand_closeup` and `moba_camera`. Proceed to the archive check only after all eight are present.

## C06 · Founder review package

All eight Blender plates have been rendered and examined. Model editing for V01 stops here. For review open `models/VULCAN_V01_WRATH.blend`, not an earlier checkpoint. [Technical report](PHASE_V01_REPORT.md) · [Visual review](VISUAL_COMPARISON.md) · [Known issues](KNOWN_ISSUES_V01.md) · [Recovery procedure](RECOVERY.md).

For interrupted publication only, verify the inner manifest and the external ZIP checksum, extract the archive in an empty directory and reopen both model formats. Check the remote branch and download the exact archive again. Keep V02, rigging, animation, skills and game integration paused pending founder approval.
