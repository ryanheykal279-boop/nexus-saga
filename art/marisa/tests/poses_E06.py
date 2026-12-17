"""Per-pose triangle BVHs, excluding faces sharing vertices for self-contact."""
import bpy,sys,json,hashlib
from pathlib import Path
from mathutils.bvhtree import BVHTree
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src/E06'))
from motion import apply,STATIC,BODY,RIG,LABELS,CLIPS

def data(seq,attr,width,dtype=np.float32):
    a=np.empty(width*len(seq),dtype=dtype)
    seq.foreach_get(attr,a)
    return a.reshape(-1,width)
def inspect(dg,ob):
    ev=ob.evaluated_get(dg)
    m=ev.data
    m.calc_loop_triangles()
    A=np.array(ev.matrix_world)
    p=data(m.vertices,'co',3)@A[:3,:3].T+A[:3,3]
    t=data(m.loop_triangles,'vertices',3,np.int32)
    areas=data(m.loop_triangles,'area',1)
    assert len(p) and np.isfinite(p).all() and len(t)
    tree=BVHTree.FromPolygons(p.tolist(),t.tolist(),all_triangles=True)
    self_hit=[i for i,j in tree.overlap(tree) if i<j and set(t[i]).isdisjoint(t[j])]
    return tree,p.min(0),p.max(0),len(t),p.mean(0),len(self_hit),int((areas<1e-15).sum()),[np.round(1000*p[t[i]].mean(0),3).tolist() for i in self_hit[:4]]
def check(name,old):
    rig=apply(name)
    dg=bpy.context.evaluated_depsgraph_get()
    objects=sorted((o for o in bpy.context.scene.objects if o.type=='MESH'),key=lambda o:o.name)
    db={o.name:inspect(dg,o) for o in objects}
    pairs={}
    names=list(db)
    mins=np.array([v[1] for v in db.values()])
    maxs=np.array([v[2] for v in db.values()])
    can=(mins[:,None,:]<=maxs[None,:,:]).all(axis=2)
    for i,j in zip(*np.where(np.triu(can&can.T,1))):
        x,y=names[i],names[j]
        c=len(db[x][0].overlap(db[y][0]))
        if c:pairs[x+' | '+y]=c
    delta={k:v for k,v in pairs.items() if k not in old}
    selfpairs={k:[v[5],v[7]] for k,v in db.items() if v[5]}
    zero={k:v[6] for k,v in db.items() if v[6]}
    tris=sum(v[3] for v in db.values())
    assert tris==172294 and len(db)==236
    assert sum(len(o.evaluated_get(dg).data.vertices) for o in objects)==88800
    reg={}
    for n,v in db.items():
        if n.startswith(('Iris.','Pupil.','Diamond.','Double curl.','Catchlight.','Eye insert.','Hair','Hat bell','Wrist guard','Sole.','Puff.','Fringe • centre','Tabard •')):
            reg[n]=np.round(v[4]*1000,5).tolist()
    print(name,'new',len(delta),list(delta.items())[:12],'lost',len(old.keys()-pairs.keys()),'self',str(selfpairs)[:340],'zero',zero,flush=True)
    changes={k:v for k,v in pairs.items() if k in old and v!=old[k]}
    return dict(changed_tri_pair_counts=changes,triangles=tris,zero=zero,self_pairs=selfpairs,contacts=len(pairs),new=delta,
                lost=sorted(old.keys()-pairs.keys()),centre_mm=reg,controls=STATIC.get(name,{}))
folder,*names=sys.argv[sys.argv.index('--')+1:]
dest=Path(folder)
assert not dest.exists()
old=json.loads(Path('review/E05/geometry.json').read_text())['contacts']
if names and names[0]=='frames':
    names=[f'{k}/{i}' for k,v in CLIPS.items() if k in names for i in range(1,v+2)]
    assert names
report={n:check(n,old) for n in names or STATIC}
apply('Neutral')
with dest.open('x') as f:json.dump(report,f,indent=2,sort_keys=True,ensure_ascii=False)
