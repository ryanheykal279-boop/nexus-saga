"""Run with blender -b --factory-startup --python-exit-code 1 -P correct.py"""
import bpy, hashlib, json, runpy, shutil, sys, tempfile
from mathutils import Vector
from pathlib import Path

root = Path(__file__).resolve().parent
src = root.parent/'mechanic/low.blend'
assert hashlib.sha256(src.read_bytes()).hexdigest() == 'e36baca0c01e312b520c9d6f65e7b7a6834af87fc20a88ceca589f56e09eaca9'
sys.path.insert(0,str(root.parents[2]/'src'))
from audit import inspect, surface

def load(path):
    bpy.ops.wm.open_mainfile(filepath=str(path),use_scripts=False)
    return bpy.context.scene.objects

objects = load(src)
edits = json.loads((root/'offsets.json').read_text())
report = {}
expected = json.loads((root.parents[1]/'0035/quality.json').read_text())['mechanic_low']['self_crossings']
assert edits.keys()==expected.keys()
# Frozen local displacements from triangle separating-axis projections.
# Only the four affected meshes in the pinned Low file are eligible.
for name,changes in edits.items():
    obj = objects[name]
    m = obj.data
    assert m.users == 1 and not m.shape_keys and not obj.modifiers
    before = inspect(obj,bpy.context.evaluated_depsgraph_get())[1]
    assert before['same_island_pairs']==expected[name]
    m.calc_loop_triangles()
    normals = [t.normal.copy() for t in m.loop_triangles]
    distances = []
    for index,delta in changes.items():
        v = m.vertices[int(index)]
        old = obj.matrix_world @ v.co
        v.co += Vector(delta)
        distances.append((obj.matrix_world @ v.co-old).length*10)
    assert max(distances)<.6
    m.update()
    m.calc_loop_triangles()
    assert all(t.normal.dot(n)>0 for t,n in zip(m.loop_triangles,normals))
    bpy.context.view_layer.update()
    after = inspect(obj,bpy.context.evaluated_depsgraph_get())[1]
    assert not after['same_island_pairs'] and not after['tiny_triangles']
    assert all(before[k]==after[k] for k in before if k not in ('same_island_pairs','self_overlap_pairs'))
    report[name] = dict(before=expected[name],after=0,moved=len(changes),max_mm=round(max(distances),6),
                        separate_island_pairs=after['separate_island_pairs'])

out = root/'mechanic/low.blend'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
objects = load(out)
trees = {}
for o in objects:
    if o.type == 'MESH':
        tree,_,internal = surface(o,o.data,True)
        assert internal==0
        trees[o.name]=tree
line = trees.pop('Hana • expression contours')
assert not any(line.overlap(t) for t in trees.values())
with tempfile.TemporaryDirectory() as tmp:
    stage = Path(tmp)
    (stage/'mobile/models').mkdir(parents=True)
    (stage/'mechanic').mkdir()
    copy = stage/'mechanic/low.blend'
    shutil.copyfile(out,copy)
    copy.with_suffix('.json').write_text(json.dumps(dict(sha256=hashlib.sha256(out.read_bytes()).hexdigest(),triangles=9714)))
    shutil.copyfile(root.parents[1]/'0035/export.py',stage/'export.py')
    load(copy)
    runpy.run_path(str(stage/'export.py'))
    glb = stage/'mobile/models/mechanic_low.glb'
    shutil.copyfile(glb,root/glb.name)
(root/'audit.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
