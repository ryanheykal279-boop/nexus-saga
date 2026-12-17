"""Read-only check. Use a separate Blender process with autoexec disabled."""
from pathlib import Path
import sys, bpy, bmesh, math, hashlib,json, numpy as np
from mathutils.bvhtree import BVHTree
scene=bpy.context.scene
dg=bpy.context.evaluated_depsgraph_get()
out=Path(sys.argv[-1])
assert not out.exists()
records={};trees={};pairs={};gaps={}
ext=[p for p in bpy.utils.blend_paths(absolute=True) if p]
assert not bpy.data.libraries and not ext and not bpy.data.armatures and not bpy.data.actions
for o in scene.objects:
    if o.type!='MESH': continue
    ev=o.evaluated_get(dg)
    me=ev.to_mesh()
    me.calc_loop_triangles()
    v=np.array([tuple(ev.matrix_world @ x.co) for x in me.vertices])
    assert np.isfinite(v).all() and len(o.material_slots)>0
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
    T=[tuple(t.vertices) for t in me.loop_triangles]
    tree=trees[o.name]=BVHTree.FromPolygons(v.tolist(),T,all_triangles=True)
    hits=[(i,j) for i,j in tree.overlap(tree) if i<j and set(T[i]).isdisjoint(T[j])]
    row['self_nonadjacent']=len(hits)
    row['invalid']=int(me.validate(verbose=False,clean_customdata=False))
    if hits:
        print('self',o.name,len(hits),[(i,j,(v[list(T[i])].mean(axis=0)*4).round(4).tolist(),(v[list(T[j])].mean(axis=0)*4).round(4).tolist()) for i,j in hits[:3]])
    if o.name.startswith(('Marisa','Ear','Eye insert')):
        row['volume_m3']=bm.calc_volume(signed=True)
        row['euler']=len(bm.verts)-len(bm.edges)+len(bm.faces)
        print(o.name, row['triangles'],row['euler'],row['volume_m3'],row['boundary'])
    else:
        row['reversed']=sum(t.normal.y>=0 for t in me.loop_triangles)
        if row['reversed']:print('orientation',o.name,row['reversed'])
    if o.name.startswith('Marisa'):
        body=o
        row['face_types']={str(n):sum(len(f.verts)==n for f in bm.faces) for n in (3,4)}
        row['groups']={g.name:sum(any(e.group==g.index for e in x.groups) for x in o.data.vertices if x.co.z>1.33) for g in o.vertex_groups}
        chin=v[(abs(v[:,0])<.001)&(v[:,1]<-.07)&(v[:,2]>1.35),2].min()
        seen=set()
        q=[next(iter(bm.verts))]
        while q:
            x=q.pop()
            if x in seen:continue
            seen.add(x)
            q.extend(e.other_vert(x) for e in x.link_edges)
        row['unconnected']=len(v)-len(seen)
    bm.free()
    ev.to_mesh_clear()
    records[o.name]=row
for i,(a,tr) in enumerate(trees.items()):
    for b,other in list(trees.items())[:i]:
        n=len(tr.overlap(other))
        if n:pairs[a+' | '+b]=n
for g in body.vertex_groups:
    if g.name.startswith('Eye.'):
        eye=trees['Eye insert.'+g.name[4]]
        gaps[g.name]=min(1000*eye.find_nearest(v.co)[3] for v in body.data.vertices if any(e.group==g.index for e in v.groups))
tot={k:sum(r.get(k,0) for r in records.values()) for k in ('verts','triangles','base_triangles','nonmanifold','boundary','inconsistent','zero_area','loose','invalid','invalid_mat','unconnected','reversed','self_nonadjacent')}
tot['height_m']=records[body.name]['max'][2]-records[body.name]['min'][2]
tot['H_m']=records[body.name]['max'][2]-chin
tot['ratio']=tot['height_m']/tot['H_m']
assert records['Double curl.R']['max'][0]<0<records['Diamond.L']['min'][0]
cams={o.name:[list(o.location),list(o.rotation_euler),o.data.ortho_scale] for o in scene.objects if o.type=='CAMERA'}
report={'blender':bpy.app.version_string,'sha256':hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),'external':ext,'summary':tot,'meshes':records,'contacts':pairs,'group_vertex_gap_mm':gaps,'orthographic':cams}
print('SUMMARY',len(records),tot,pairs,gaps,flush=True)
with out.open('x') as f:json.dump(report,f,indent=2,sort_keys=True)
assert not any(tot[k] for k in ['nonmanifold','inconsistent','zero_area','loose','invalid','invalid_mat','unconnected','reversed','self_nonadjacent'])
assert abs(tot['ratio']-6.5)<.001 and min(gaps.values())>.5
assert all(row['volume_m3']>0 and row['euler']==2 and not row['boundary'] for row in records.values() if 'volume_m3' in row)
assert {frozenset(k.split(' | ')) for k in pairs}=={frozenset([body.name,'Ear • helix '+s]) for s in 'RL'}|{frozenset(['Double curl.R','Double curl.R.001'])}
assert all(o.data.type=='ORTHO' for o in scene.objects if o.type=='CAMERA')
assert len(cams)==11 and len(records)==34 and len(gaps)==24
assert all(records[k]['max'][0]<0 for k in records if k.startswith('Double curl'))
assert sum(k.startswith('Double curl') for k in records)==2
assert not bpy.data.shape_keys and not bpy.data.libraries
assert set(scene.objects)==set(bpy.data.objects)
print('PASS 002C')
