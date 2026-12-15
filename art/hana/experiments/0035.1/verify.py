"""Run with blender -b --factory-startup --python-exit-code 1 -P verify.py"""
import bpy, sys, json
from pathlib import Path
from PIL import Image, ImageDraw, ImageChops
root = Path(__file__).resolve().parent
sys.path.insert(0,str(root.parents[1]/'src'))
from audit import surface, inspect

def read(path, changed, check):
    bpy.ops.wm.open_mainfile(filepath=str(path),use_scripts=False)
    graph = bpy.context.evaluated_depsgraph_get()
    masks = [Image.new('1',(512,512)) for _ in range(2)]
    pens = list(map(ImageDraw.Draw,masks))
    state, coords, normals = {}, {}, {}
    for o in bpy.context.scene.objects:
        if o.type!='MESH':
            continue
        m = o.data
        m.calc_loop_triangles()
        pts = [o.matrix_world @ v.co for v in m.vertices]
        tris = [tuple(t.vertices) for t in m.loop_triangles]
        state[o.name] = (tris, [s.name for s in m.materials],
                         [k.name for k in m.shape_keys.key_blocks] if m.shape_keys else [])
        coords[o.name] = pts
        if o.name in changed:
            normals[o.name] = [t.normal.copy() for t in m.loop_triangles]
            if check:
                info = inspect(o,graph)[1]
                assert not info['same_island_pairs'] and not info['tiny_triangles']
        for axis,pen in enumerate(pens):
            uv = [(round(256+2.7*p[axis]),round(498-2.7*p.z)) for p in pts]
            for a,b,c in tris:
                pen.polygon([uv[a],uv[b],uv[c]],fill=1)
    if check and path.stem=='low':
        scene = bpy.context.scene
        line = scene.objects['Hana • expression contours']
        tree = surface(line,line.data)[0]
        assert not any(tree.overlap(surface(o,o.data)[0]) for o in scene.objects if o.type=='MESH' and o!=line)
    return state,coords,normals,masks

for tier in ('low','showcase'):
    rel = Path('mechanic')/(tier+'.blend')
    report = json.loads((root/rel).with_suffix('.json').read_text())
    a,p,n,x = read(root.parent/'0035'/rel,report,False)
    b,q,m,y = read(root/rel,report,True)
    assert a==b
    for name in p:
        assert len(p[name])==len(q[name])
        moves = [(u-v).length*10 for u,v in zip(p[name],q[name])]
        assert sum(d>0 for d in moves)==report.get(name,{}).get('moved',0)
        assert max(moves)<=report.get(name,{}).get('max_mm',0)+.00001
    print([(k,i) for k in n for i,(u,v) in enumerate(zip(n[k],m[k])) if u.dot(v)<0])
    print(tier,'normal changes >90 degrees',sum(u.dot(v)<0 for k in n for u,v in zip(n[k],m[k])))
    print('bounds', [im.getbbox() for im in x], 'changed pixels',
          [sum(ImageChops.difference(i,j).getdata()) for i,j in zip(x,y)])
