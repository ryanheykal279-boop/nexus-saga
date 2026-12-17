"""Blender 4.3.2, evaluated neutral pose. -- output.json. Nothing is saved in the scene."""
from pathlib import Path
import bpy, bmesh, hashlib, sys, json
import numpy as np
from collections import Counter
from mathutils.bvhtree import BVHTree

out = Path(sys.argv[-1])
assert not out.exists()
dg = bpy.context.evaluated_depsgraph_get()
scene = bpy.context.scene
def digest(b):
    return hashlib.sha256(b).hexdigest()
def array(items, attr, width, dtype=np.float32):
    a = np.empty(len(items)*width, dtype=dtype)
    items.foreach_get(attr, a)
    return a.reshape(-1, width)
def tree(p,t):
    return BVHTree.FromPolygons(p.tolist(), t.tolist(), all_triangles=True)

db, stats, checks, contacts, self_hits, landmarks = {}, {}, {}, {}, {}, {}
cages = {}
for o in scene.objects:
    if o.type != 'MESH':
        continue
    n = o.name
    fam = o.users_collection[0].name[:2]
    ev = o.evaluated_get(dg)
    m = ev.to_mesh()
    m.calc_loop_triangles()
    A = np.array(ev.matrix_world)
    p = array(m.vertices,'co',3) @ A[:3,:3].T + A[:3,3]
    t = array(m.loop_triangles,'vertices',3,np.int32)
    tr = tree(p,t)
    db[n] = (tr,p,t,fam)
    if fam < '10':
        orig = o.data
        cages[n] = digest(array(orig.vertices,'co',3).tobytes()+array(orig.loops,'vertex_index',1,np.int32).tobytes()+A.tobytes())
    if fam=='04':
        landmarks[n] = np.round(p.mean(0),7).tolist()
    b = bmesh.new()
    b.from_mesh(m)
    edges = [e for e in b.edges if e.is_boundary]
    degree = Counter(v for e in edges for v in e.verts)
    pending = set(degree)
    loops = []
    while pending:
        stack = [pending.pop()]
        cnt = 0
        while stack:
            v = stack.pop()
            cnt += 1
            for e in v.link_edges:
                u = e.other_vert(v)
                if e.is_boundary and u in pending:
                    stack.append(u)
                    pending.remove(u)
        loops.append(cnt)
    if n.startswith('Marisa'):
        # Connectivity on the unmasked cage is checked separately below.
        landmarks['mask_rims'] = sorted(loops)
    row = dict(group=fam,vertices=len(p),triangles=len(t),boundary=len(edges),loops=sorted(loops),
               broken=sum(d!=2 for d in degree.values()),loose=sum(not v.link_faces for v in b.verts),
               zero=sum(f.area<1e-15 for f in m.loop_triangles),
               bad=sum(not (e.is_manifold or e.is_boundary) for e in b.edges),
               winding=sum(e.is_manifold and not e.is_contiguous for e in b.edges),
               inverted=int(not edges and b.calc_volume(signed=True)<=0))
    b.free()
    hits = sum(i<j and set(t[i]).isdisjoint(t[j]) for i,j in tr.overlap(tr))
    if hits:
        self_hits[n] = hits
    if n in ('Head pad','Horn • check L','Puff.R','Puff.L','Hip skirt.R','Trousers.L'):
        # Quad directions, not the two closing fans on the horn.
        faces = [f for f in m.polygons if len(f.vertices)==4]
        uv = array(m.uv_layers.active.data,'uv',2)
        coords = uv[[f.loop_indices[:] for f in faces]]
        u,v = coords[:,1]-coords[:,0], coords[:,3]-coords[:,0]
        sign = np.sign(u[:,0]*v[:,1]-u[:,1]*v[:,0])
        idx = np.array([f.vertices[:] for f in faces])
        a,b1,c,d = p[idx].transpose(1,0,2)
        dx,dy = b1-a,d-a
        norm = np.linalg.norm
        cos = abs((dx*dy).sum(1)/(norm(dx,axis=1)*norm(dy,axis=1)))
        mat = array(m.polygons,'material_index',1,np.int32)
        checks[n] = dict(face_map=digest(mat.tobytes()+uv.tobytes()),quads=len(faces),
                         orientation=int(sign[0]),flips=int((sign!=sign[0]).sum()),uv_zero=int((sign==0).sum()),
                         x_range=np.round([p[:,0].min(),p[:,0].max()],5).tolist(),
                         p95_skew_deg=round(float(np.degrees(np.arcsin(np.clip(np.percentile(cos,95),0,1)))),2))
    row['invalid'] = int(not np.isfinite(p).all() or m.validate(clean_customdata=False))
    stats[n] = row
    ev.to_mesh_clear()

names = sorted(db)
for i,n in enumerate(names):
    for k in names[:i]:
        count = len(db[n][0].overlap(db[k][0]))
        if count:
            contacts[k+' | '+n] = count

def combine(groups):
    points,faces = [],[]
    offset = 0
    for tr,p,t,g in db.values():
        if g in groups:
            points.append(p)
            faces.append(t+offset)
            offset += len(p)
    ps = np.vstack(points)
    return tree(ps,np.vstack(faces)),ps
def distance(a,b):
    tr,p = combine(a)
    tr2,q = combine(b)
    return round(1000*min(min(tr.find_nearest(tuple(x))[3] for x in q),min(tr2.find_nearest(tuple(x))[3] for x in p)),5)
clearances = {k:distance(a,b) for k,a,b in [('hair_skin','10','01'),('hair_hat','10','11'),('hair_cloth','10','20'),('garment_exposed_skin','20','01')]}
body = next(o for o in scene.objects if o.name.startswith('Marisa') and o.type=='MESH')
bm = bmesh.new()
bm.from_mesh(body.data)
todo = set(bm.verts)
components = []
while todo:
    stack = [todo.pop()]
    low, high, num = 10., -10., 0
    while stack:
        v = stack.pop()
        low, high, num = min(low,v.co.z), max(high,v.co.z), num+1
        for e in v.link_edges:
            w = e.other_vert(v)
            if w in todo:
                todo.remove(w)
                stack.append(w)
    components.append([num,low,high])
bm.free()
totals = {k:sum(r[k] for r in stats.values()) for k in list(row) if k not in ('group','loops')}
layers = {pair:num for pair,num in contacts.items() if (lambda a,b:a==b and a>='10')(*(db[n][3] for n in pair.split(' | ')))}
print('TOTAL',len(stats),totals,'layers',len(layers),'all',len(contacts),'self',self_hits,'gap_mm',clearances)
print('Other overlaps',[(k,v) for k,v in contacts.items() if k not in layers][:20])
report = dict(version=bpy.app.version_string,sha256=digest(Path(bpy.data.filepath).read_bytes()),external=sorted(bpy.utils.blend_paths(absolute=True)),
              totals=totals,objects=stats,contacts=contacts,layer_count=len(layers),self_pairs=self_hits,
              checker=checks,landmarks=landmarks,base_cages=cages,vertex_surface_mm=clearances,body_components=components,
              armatures=len(bpy.data.armatures),keys=len(bpy.data.shape_keys),actions=len(bpy.data.actions))
with out.open('x') as f:
    json.dump(report,f,indent=2,sort_keys=True)
