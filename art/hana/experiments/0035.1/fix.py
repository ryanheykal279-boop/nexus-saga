"""Blender 4.3.2, run on ../0035/mechanic/{low,showcase}.blend only."""
import bpy, hashlib, json, sys
from pathlib import Path
from mathutils.bvhtree import BVHTree
from mathutils import Vector

root = Path(__file__).resolve().parent
sys.path.insert(0, str(root.parents[1]/'src'))
from audit import inspect, islands, surface

src = Path(bpy.data.filepath)
tier = src.stem
assert src == root.parent/'0035'/'mechanic'/src.name
assert hashlib.sha256(src.read_bytes()).hexdigest() == json.loads(src.with_suffix('.json').read_text())['sha256']
audit = json.loads((root.parent/'0035'/'quality.json').read_text())['mechanic_'+tier]
objects = bpy.context.scene.objects
graph = bpy.context.evaluated_depsgraph_get()
contour = 'Hana • expression contours'
report = {}


def lift(obj):
    face = objects['Hana • facial sculpt']
    target = surface(face, face.data)[0]
    mesh = obj.data
    hits = surface(obj,mesh)[0].overlap(target)
    assert len(hits)==4
    ids = {i for a,b in hits for i in mesh.loop_triangles[a].vertices}
    base = {i:mesh.vertices[i].co.copy() for i in ids}
    for d in (.001,.002,.005,.01,.02,.03,.05,.08,.1):
        for i in ids:
            mesh.vertices[i].co = base[i] + obj.matrix_world.to_3x3().inverted() @ Vector((0,-d,0))
        mesh.update()
        tree = surface(obj,mesh)[0]
        if not tree.overlap(target):
            assert not any(tree.overlap(surface(o,o.data)[0]) for o in objects if o.type=='MESH' and o!=obj)
            return
    raise ValueError('Contour clearance')


def separate(p, a, b):
    # Smallest translation along a triangle separating axis. Only move
    # vertices that protrude through the shared clearance plane.
    def edges(t):
        return [p[i]-p[j] for i,j in zip(t,t[1:]+t[:1])]
    e,f = edges(a),edges(b)
    axes = [e[0].cross(e[1]), f[0].cross(f[1])] + [u.cross(v) for u in e for v in f]
    best = float('inf')
    for n in axes:
        if n.length < 1e-12:
            continue
        n.normalize()
        for axis in (n,-n):
            hi = max(p[i].dot(axis) for i in a)
            lo = min(p[i].dot(axis) for i in b)
            if hi-lo < best:
                best,normal,plane = hi-lo,axis,(hi+lo)/2
    if best < 0:
        return
    for group,sign in ((a,-1),(b,1)):
        for i in group:
            p[i] += normal * (sign*max(0,.0003+sign*(plane-p[i].dot(normal))))


def repair(obj):
    mesh = obj.data
    mesh.calc_loop_triangles()
    p = [obj.matrix_world @ v.co for v in mesh.vertices]
    tris = [tuple(t.vertices) for t in mesh.loop_triangles]
    component = islands(mesh)
    def pairs():
        tree = BVHTree.FromPolygons(p,tris,all_triangles=True)
        return sorted((a,b) for a,b in tree.overlap(tree) if a<b and
                      component[tris[a][0]]==component[tris[b][0]] and set(tris[a]).isdisjoint(tris[b]))
    hits = pairs()
    assert len(hits)==audit['self_crossings'][obj.name]
    import random
    hem = obj.name == 'Mantle • weathered hem'
    rng = random.Random(5 if hem else 351)
    initial = [q.copy() for q in p]
    for step in range(16):
        if not hits:
            break
        for a,b in hits:
            separate(p,tris[a],tris[b])
        hits = pairs()
    # Try small one-vertex corrections after projection, rejecting new intersections.
    for radius in (.001,.003,.008,.016,.032,.048,.075,.095):
        if not hits:
            break
        for a,b in hits[:]:
            if (a,b) not in hits:
                continue
            candidates = tris[a]+tris[b]
            for trial in range(48):
                i = rng.choice(candidates)
                old = p[i]
                p[i] = old+Vector([rng.uniform(-1,1) for _ in range(3)]).normalized()*radius
                if (p[i]-initial[i]).length > .098:
                    p[i] = old
                    continue
                test = pairs()
                if len(test)<len(hits) and set(test).issubset(hits):
                    hits = test
                    break
                p[i] = old
    for radius in (.002,.005,.012,.022,.04,.065,.09,.12,.16,.21):
        for a,b in hits[:]:
            if (a,b) not in hits:
                continue
            ids = tris[a]+tris[b]
            orig = [p[i] for i in ids]
            for trial in range(40 if hem else 180):
                for i,q in zip(ids,orig):
                    offset = Vector([rng.uniform(-1,1) for _ in range(3)])*radius
                    p[i] = initial[i]+(q+offset-initial[i]).normalized()*min(max(.099,radius),(q+offset-initial[i]).length)
                test = pairs()
                if len(test)<len(hits) and set(test).issubset(hits):
                    hits = test
                    break
            else:
                for i,q in zip(ids,orig):
                    p[i] = q
    # Reduce displacement while retaining clearance. Keep 10% margin
    # on the last accepted step to avoid grazing contact.
    if not hits and len(tris)<600:
        for i,q in enumerate(initial):
            if (p[i]-q).length < .0001:
                continue
            old = p[i]
            for t in (1,.75,.5,.25):
                p[i] = old.lerp(q,t)
                if not pairs():
                    p[i] = old.lerp(q,t*.9)
                    if not pairs():
                        break
                p[i] = old
    if hits:
        print('LEFT',obj.name,hits)
        print([[tuple(round(x,3) for x in p[i]) for i in tris[t]] for t in hits[0]])
    inv = obj.matrix_world.inverted()
    for v,q in zip(mesh.vertices,p):
        if (obj.matrix_world @ v.co - q).length:
            v.co = inv @ q
    mesh.update()


for name in ([contour] if tier=='low' else audit['self_crossings']):
    obj = objects[name]
    assert not obj.modifiers and not obj.data.shape_keys and obj.data.users==1
    before = inspect(obj,graph)[1]
    old = [obj.matrix_world @ v.co for v in obj.data.vertices]
    (lift if tier=='low' else repair)(obj)
    bpy.context.view_layer.update()
    after = inspect(obj,graph)[1]
    delta = [(obj.matrix_world @ v.co-q).length*10 for v,q in zip(obj.data.vertices,old)]
    report[name] = dict(moved=sum(d>0 for d in delta),max_mm=round(max(delta),6),
                        before=before['same_island_pairs'],after=after['same_island_pairs'],
                        separate_change=after['separate_island_pairs']-before['separate_island_pairs'])
    if after['tiny_triangles'] or after['same_island_pairs']:
        print(name,report[name],after['tiny_triangles'])
    assert all(before[k]==after[k] for k in before if k not in ('same_island_pairs','self_overlap_pairs','separate_island_pairs','tiny_triangles'))
    assert not after['tiny_triangles']
print('RESULT',sum(r['moved'] for r in report.values()),max(r['max_mm'] for r in report.values()),sum(r['after'] for r in report.values()))
assert not any(r['after'] for r in report.values())
if tier=='low':
    report[contour].update(face_contacts_before=4,face_contacts_after=0)
out = root/'mechanic'/src.name
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
out.with_suffix('.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n')
