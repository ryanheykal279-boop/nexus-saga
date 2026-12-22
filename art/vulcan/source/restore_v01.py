"""Persist the recovered section meshes using the exact previous study assembly."""
import sys
from pathlib import Path
import bpy
from importlib import import_module
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
import forge as f
path=f.ROOT/'checkpoints/VULCAN_V01_C01.blend'
if path.exists():
    raise FileExistsError('C01 is protected. Use its existing file.')
# Assembly order from original front and side studies, with the cowl enabled.
f.init()
for k in 'torso arms legs cloth hands face hair mantle'.split():
    c=f.collection(k)
    import_module(k).build()
    assert c.objects
    print(k, len(c.objects),sum(len(o.data.vertices) for o in c.objects),sum(len(p.vertices)-2 for o in c.objects for p in o.data.polygons))
f.finish()
f.rig_studio()
f.frame(0,0,380,808,0,0,720,1200)
s=bpy.context.scene
s['Checkpoint']='C01 • original eight mesh groups from the interrupted Blender studies'
s['Base']='63f0b9c8d969f0f91da770b7c412599d5da71419'
bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True)
