"""Diagnostic only: switch off the inherited mask in memory, excluding garments from this self-test."""
from pathlib import Path
import bpy,sys,json,numpy as np
from mathutils.bvhtree import BVHTree
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src/E06'))
from motion import apply,BODY,POSES,CLIPS
body=bpy.data.objects[BODY]
mask,=[m for m in body.modifiers if m.type=='MASK']
mask.show_viewport=False
report={}
def array(seq,k,n,dtype):
    a=np.empty(len(seq)*n,dtype=dtype)
    seq.foreach_get(k,a)
    return a.reshape(-1,n)
names=sys.argv[sys.argv.index('--')+1:-1]
if names==['frames']:names=['Neutral']+[f'{k}/{i}' for k,v in CLIPS.items() for i in range(1,v+2)]
for name in names or list(POSES.values())+['IK_mix','Run/14','Run/15','Run/5','Hit/9','Attack/7','Fall/15','SkillCast1/10']:
    apply(name)
    e=body.evaluated_get(bpy.context.evaluated_depsgraph_get())
    m=e.data
    p=array(m.vertices,'co',3,np.float32)
    transform=np.asarray(e.matrix_world)
    p=p@transform[:3,:3].T+transform[:3,3]
    assert len(p)==len(body.data.vertices) and np.isfinite(p).all()
    m.calc_loop_triangles()
    t=array(m.loop_triangles,'vertices',3,np.int32)
    # Limit the BVH to limb and torso triangles. The exposed head is already audited.
    if name=='Neutral':base=p.copy()
    t=t[(base[t,2].min(1)<1.334)]
    b=BVHTree.FromPolygons(p.tolist(),t.tolist(),all_triangles=True)
    hits=[i for i,j in b.overlap(b) if i<j and set(t[i]).isdisjoint(t[j])]
    def motion(mask):
        return round(float(np.max(np.linalg.norm((p-base)[mask],axis=1)))*1000,4)
    report[name]={'vertices':len(p),'body_self_pairs_below_neck':len(hits),
                  'zero':int((array(m.loop_triangles,'area',1,np.float32)<1e-15).sum()),
                  'foot_max_motion_mm':motion(base[:,2]<.1),'knee_max_motion_mm':motion(abs(base[:,2]-.438)<.02),
                  'examples_mm':[np.round(1000*p[t[i]].mean(axis=0),2).tolist() for i in hits[:2]]}
    print(name,report[name],flush=True)
mask.show_viewport=True
if sys.argv[-2]=='frames':report.pop('Neutral')
assert all(not (v['body_self_pairs_below_neck'] or v['zero']) for v in report.values())
with Path(sys.argv[-1]).open('x') as f:json.dump(report,f,indent=2,sort_keys=True)
