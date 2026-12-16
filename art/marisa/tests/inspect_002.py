"""Read-only check. Use a separate Blender process with autoexec disabled."""
from pathlib import Path
import sys, bpy, bmesh, math, hashlib,json, numpy as np
from mathutils.bvhtree import BVHTree
scene=bpy.context.scene
dg=bpy.context.evaluated_depsgraph_get()
out=Path(sys.argv[-1])
assert not out.exists()
records={}
ext=[p for p in bpy.utils.blend_paths(absolute=True) if p]
assert not bpy.data.libraries and not ext and not bpy.data.armatures and not bpy.data.actions
for o in scene.objects:
    if o.type!='MESH': continue
    ev=o.evaluated_get(dg)
    me=ev.to_mesh()
    me.calc_loop_triangles()
    v=np.array([tuple(ev.matrix_world @ x.co) for x in me.vertices])
    assert np.isfinite(v).all() and len(o.material_slots)==1
    row={'verts':len(v),'triangles':len(me.loop_triangles),'base_triangles':sum(len(f.vertices)-2 for f in o.data.polygons),'min':v.min(0).tolist(),'max':v.max(0).tolist()}
    row['area_min_m2']=min(t.area for t in me.loop_triangles)
    row['zero_area']=sum(t.area<=1e-15 for t in me.loop_triangles)
    row['invalid_mat']=sum(f.material_index>=len(o.material_slots) for f in me.polygons)
    row['boundary']=row['nonmanifold']=row['inconsistent']=row['loose']=0
    bm=bmesh.new();bm.from_mesh(me)
    row['loose']=sum(not v.link_faces for v in bm.verts)
    row['boundary']=sum(e.is_boundary for e in bm.edges)
    row['nonmanifold']=sum(not e.is_manifold and not e.is_boundary for e in bm.edges)
    row['inconsistent']=sum(e.is_manifold and not e.is_contiguous for e in bm.edges)
    if o.name.startswith(('BODY','HEAD','Ear')):
        row['volume_m3']=bm.calc_volume(signed=True)
        row['euler']=len(bm.verts)-len(bm.edges)+len(bm.faces)
        T=[tuple(t.vertices) for t in me.loop_triangles]
        tree=BVHTree.FromPolygons(v.tolist(),T,all_triangles=True)
        row['self_pairs_nonadjacent']=sum(i<j and set(T[i]).isdisjoint(T[j]) for i,j in tree.overlap(tree))
        assert row['volume_m3']>0 and row['euler']==2 and row['boundary']==0 and not row['self_pairs_nonadjacent'],(o.name,row)
        print(o.name, row['triangles'], 'triangles, closed, outward, zero nonadjacent self-crossings',flush=True)
    else:
        assert not any(t.normal.y>0 for t in me.loop_triangles),o.name
    bm.free()
    ev.to_mesh_clear()
    records[o.name]=row
    assert not any(row[k] for k in ['zero_area','invalid_mat','inconsistent','loose','nonmanifold']), (o.name,row)
tot={k:sum(r[k] for r in records.values()) for k in ('triangles','base_triangles','nonmanifold','boundary','inconsistent','zero_area','loose')}
zmax=max(r['max'][2] for r in records.values())
zmin=min(r['min'][2] for r in records.values())
head=next(v for k,v in records.items() if k.startswith('HEAD'))
tot['height_m']=zmax-zmin
tot['H_m']=head['max'][2]-head['min'][2]
tot['ratio']=tot['height_m']/tot['H_m']
assert abs(tot['ratio']-6.5)<.01
assert records['Double curl.R']['max'][0]<0<records['Diamond.L']['min'][0]
assert {'Front','Right','Left','Back','ThreeQuarter','Face','Face34','Profile'}=={o.name for o in scene.objects if o.type=='CAMERA'}
report={'blender':bpy.app.version_string,'sha256':hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),'external':ext,'summary':tot,'meshes':records}
print('SUMMARY',len(records),tot,flush=True)
with out.open('x') as f:json.dump(report,f,indent=2,sort_keys=True)
