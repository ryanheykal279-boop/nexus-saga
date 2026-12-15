import bpy, json, hashlib, math
from collections import Counter
from pathlib import Path
p=Path(bpy.data.filepath)
scene=bpy.context.scene
assert p.stem==scene['LOD'] and not bpy.data.libraries
stats=Counter()
sections=Counter()
mats=set()
keys={}
for o in scene.objects:
    assert o.type!='CURVE' and 'origin_mesh' not in o
    if o.type!='MESH': continue
    m=o.data
    assert not o.modifiers
    m.calc_loop_triangles()
    t=len(m.loop_triangles)
    assert t>0 and all(math.isfinite(a) for v in m.vertices for a in v.co),o.name
    stats.update(meshes=1,vertices=len(m.vertices),triangles=t,tiny=sum(f.area<1e-8 for f in m.loop_triangles))
    sections[o.users_collection[0].name]+=t
    mats.update(m.materials[f.material_index].name for f in m.polygons)
    if m.shape_keys:keys[o.name]=[k.name for k in m.shape_keys.key_blocks]
assert bool(keys)==(p.parent.name=='mechanic' and p.stem=='showcase')
result=dict(stats,materials=len(mats),sections=sections,keys=keys,sha256=hashlib.sha256(p.read_bytes()).hexdigest(),source=scene['master_sha256'])
print('RESULT',p.stem,stats,sections)
p.with_suffix('.json').write_text(json.dumps(result,indent=2)+'\n')
