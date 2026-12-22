"""Check the actual mesh by triangle position and assigned material in the two files."""
import bpy, sys, json, hashlib, numpy as np
from pathlib import Path
from collections import Counter
D=bpy.data
src=Path(D.filepath)
preview=src.with_suffix('.glb')
dst=Path(sys.argv[sys.argv.index('--')+1])
def triangles():
    # Canonicalize winding-preserving cyclic permutations of each triangle.
    records=[]
    objects=sorted(o.name for o in bpy.context.scene.objects if o.type=='MESH' and
                   not any(c.name.startswith('Studio') for c in o.users_collection))
    palette=sorted({m.name for name in objects for m in D.objects[name].data.materials})
    for name in objects:
        ob=D.objects[name];me=ob.data
        mat_indices=np.array([palette.index(m.name) for m in me.materials])
        me.calc_loop_triangles()
        t=np.empty(len(me.loop_triangles)*3,dtype=np.int32)
        me.loop_triangles.foreach_get('vertices',t)
        p=np.empty(len(me.vertices)*3,dtype=np.float32)
        me.vertices.foreach_get('co',p)
        assert np.allclose(np.array(ob.matrix_world),np.eye(4))
        coordinates=p.reshape(-1,3)[t].reshape(-1,3,3)
        ids=np.empty(len(me.loop_triangles),dtype=np.int32)
        me.loop_triangles.foreach_get('material_index',ids)
        rec=np.column_stack((mat_indices[ids],np.rint(coordinates.reshape(-1,9)*1.e6))).astype('<i4')
        records.append(rec)
    a=np.concatenate(records)
    tris=a[:,1:].reshape(-1,3,3)
    first=np.lexsort((tris[:,:,2],tris[:,:,1],tris[:,:,0]))[:,0]
    a[:,1:]=tris[np.arange(len(a))[:,None],(first[:,None]+np.arange(3))%3].reshape(-1,9)
    a=a[np.lexsort(a.T[::-1])]
    return {'ordered_triangles_sha256':hashlib.sha256(a.tobytes()).hexdigest(),
            'triangles':len(a),'materials':dict(Counter(palette[j] for j in a[:,0]))}

heat=D.node_groups['V01 • Magma intensity']
assert heat.nodes['HEAT'].outputs[0].default_value==1.0
links={}
for m in D.materials:
    if not m.name.startswith('V01 • '): continue
    nt=m.node_tree
    e=nt.nodes['Principled BSDF'].inputs['Emission Strength']
    if e.is_linked:
        mul=e.links[0].from_node
        assert mul.operation=='MULTIPLY' and mul.inputs[0].links[0].from_node.node_tree==heat
        links[m.name]=mul.inputs[1].default_value
assert sorted(x.split(' • ')[1] for x in links)==['core','ember','gold','lava']
info={'heat_multiplier':links,'rounding_unit_m':1.e-6,'source':triangles()}
bpy.ops.wm.read_factory_settings(use_empty=True)
assert 'FINISHED' in bpy.ops.import_scene.gltf(filepath=str(preview))
bpy.context.view_layer.update()
info['preview']=triangles()
info['same_triangles_and_material_assignments']=info['preview']==info['source']
print(info)
with dst.open('x') as out:json.dump(info,out,indent=2,ensure_ascii=False)
assert info['same_triangles_and_material_assignments']
