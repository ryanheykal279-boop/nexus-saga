"""Static evidence for the legal envelope, plus a marked negative control."""
from pathlib import Path
import sys
import bpy

sys.path.insert(0,str(Path(__file__).resolve().parent))
from build import aim, npr, ROOT
scene=bpy.context.scene
assert Path(bpy.data.filepath).name=='mechanic_0034.blend'
shape=scene.objects['Hana • expression contours'].data.shape_keys.key_blocks
folder=ROOT/'renders'/'expressions'
folder.mkdir(exist_ok=True,parents=True)
aim(scene,'portrait',704)
npr.light(scene,'key')
scene.cycles.samples=8
keys=['Focused','Determined','Calm','Blink','Mouth']
tests={k:{k:1.} for k in keys}
tests['five']={k:(.75 if k=='Mouth' else .25) for k in keys}
tests['unsupported']={'Calm':1.,'Blink':1.}
for name,weights in tests.items():
    dest=folder/(name+'.png')
    if dest.exists():
        continue
    for k in keys:
        shape[k].value=weights.get(k,0.)
    bpy.context.view_layer.update()
    scene.render.filepath=str(dest)
    bpy.ops.render.render(write_still=True)
