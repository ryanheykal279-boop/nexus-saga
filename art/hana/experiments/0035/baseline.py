"""Read the evaluated Cycles meshes, including curves and ink, without editing."""
import bpy,json,hashlib
from pathlib import Path
from mathutils import Vector
src=Path(bpy.data.filepath)
data=json.loads(src.with_suffix('.json').read_text())
assert data['sha256']==hashlib.sha256(src.read_bytes()).hexdigest()
graph=bpy.context.evaluated_depsgraph_get()
rows=[]
for ob in sorted(bpy.context.scene.objects,key=lambda o:o.name):
    if ob.type not in {'MESH','CURVE'}: continue
    ev=ob.evaluated_get(graph)
    m=ev.to_mesh()
    m.calc_loop_triangles()
    rows.append([ob.name,len(m.loop_triangles),len(m.vertices),ob.type,ob.users_collection[0].name, [x.name for x in m.materials], [x.type for x in ob.modifiers],len(ob.data.vertices) if ob.type=='MESH' else len(ob.data.splines)])
    ev.to_mesh_clear()
assert sum(r[1] for r in rows)==data['triangles_with_ink']
Path(src.stem+'.json').write_text(json.dumps(rows,ensure_ascii=False,indent=1)+'\n')
