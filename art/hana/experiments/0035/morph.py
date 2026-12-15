"""Compare key coordinates and test single control contacts on the lighter face."""
import sys,json,hashlib,bpy
from pathlib import Path
import numpy as np
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root.parents[1]/'src'))
from audit import surface,morph_checks
name='Hana • expression contours'
def digest():
    sums={}
    for b in bpy.context.scene.objects[name].data.shape_keys.key_blocks:
        v=np.empty(len(b.data)*3,dtype='<f4')
        b.data.foreach_get('co',v)
        sums[b.name]=hashlib.sha256(v.tobytes()).hexdigest()
    return sums
before=digest()
bpy.ops.wm.open_mainfile(filepath=str(root/'mechanic/showcase.blend'),use_scripts=False)
assert before==digest()
g=bpy.context.evaluated_depsgraph_get()
trees={}
for o in bpy.context.scene.objects:
    if o.type=='MESH':trees[o.name]=surface(o,o.data)[0]
states=morph_checks(bpy.context.scene.objects[name],trees,g)
bad={k:v for k,v in states.items() if v['self_overlap_pairs'] or v['other_contacts'] or v['tiny_triangles']}
print('Failures',len(bad),list(bad.items())[:2])
(root/'mechanic/controls.json').write_text(json.dumps(dict(equal_sha256=before,states=len(states),failures=bad),indent=2)+'\n')
