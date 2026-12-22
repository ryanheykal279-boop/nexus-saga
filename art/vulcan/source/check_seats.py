"""Direct surface contact and component tests for the V01 static pose."""
import bpy,bmesh,sys,json
from mathutils.bvhtree import BVHTree
from pathlib import Path
dest=Path(sys.argv[sys.argv.index('--')+1])
D=bpy.data
def one(label,side):
    matches=[o for o in bpy.context.scene.objects if o.name.startswith(label)
             and sum(v.co.x for v in o.data.vertices)*side>0]
    assert len(matches)==1,[o.name for o in matches]
    return matches[0]
def tree(objects):
    co=[];fs=[]
    for o in objects:
        off=len(co)
        co.extend(o.matrix_world@v.co for v in o.data.vertices)
        fs.extend(tuple(i+off for i in p.vertices) for p in o.data.polygons)
    return BVHTree.FromPolygons(co,fs)
def shell_summary(o):
    bm=bmesh.new()
    bm.from_mesh(o.data)
    total=0
    unseen=set(bm.verts)
    while unseen:
        total+=1
        to_check=[unseen.pop()]
        while to_check:
            p=to_check.pop()
            for e in p.link_edges:
                q=e.other_vert(p)
                if q in unseen:
                    unseen.remove(q)
                    to_check.append(q)
    bad=sum(not e.is_manifold for e in bm.edges)
    bm.free()
    return {'object':o.name,'connected_shells':total,'non_manifold_edges':bad}
result={}
mantle=tree(D.collections['mantle'].objects)
torso=tree([o for o in D.collections['torso'].objects if o.name.startswith('01 ')])
for side in [-1,1]:
    solid_arm=one('Arm | deltoid to carpus',side)
    hand=one('Anatomy • Hand',side)
    arm=tree([solid_arm])
    armor=tree([one('Arm | tectonic plates',side)])
    api={'hand':shell_summary(hand),'arm':shell_summary(solid_arm)}
    for k in ('hand','arm'):
        assert api[k]['connected_shells']==1 and not api[k]['non_manifold_edges']
    api['seats']={'arm_to_hand':bool(arm.overlap(tree([hand]))),
                  'arm_to_mantle':bool(arm.overlap(mantle)),
                  'arm_to_torso':bool(arm.overlap(torso)),
                  'arm_to_plates':bool(arm.overlap(armor))}
    assert all(api['seats'].values()),api
    result['L' if side==1 else 'R']=api
print(result)
with dest.open('x') as out:json.dump(result,out,ensure_ascii=False,indent=2)
