"""R03. Keep the approved neutral meshes and store reproducible orthographic framing."""
import bpy,sys
from pathlib import Path
s=bpy.context.scene
assert s.get('revision')=='003R / R02'
out=Path(sys.argv[-1]).resolve()
assert not out.exists() and out.suffix=='.blend'
s.name='MARISA_001 • 003R neutral'
s['revision']='003R / clean'
s['note']='Neutral fit • 1H = 0.25 m • -Y front • +X character left • paired mask on body • temporary materials only'
for n in ['Front','ThreeQuarter','ThreeQuarterLeft','Back','Left','Right']:
    c=bpy.data.objects[n]
    assert c.data.type=='ORTHO'
    c.location.z=.866
    c.data.ortho_scale=1.96
s.camera=bpy.data.objects['Front']
s.render.resolution_x=864
s.render.resolution_y=1440
s.render.filepath='//Marisa_003R_preview.png'
s.cycles.samples=64
s.cycles.use_adaptive_sampling=True
s.cycles.adaptive_threshold=.04
s.cycles.seed=37
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            space=area.spaces.active
            space.region_3d.view_perspective='CAMERA'
            space.region_3d.view_camera_zoom=0
            space.region_3d.view_camera_offset=(0,0)
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
