"""Measure evaluated study in head units. Cross-object tests identify contacts, not correctness."""
from mathutils.bvhtree import BVHTree
from pathlib import Path
import bpy,sys,numpy as np,json,itertools
dg=bpy.context.evaluated_depsgraph_get()
trees={};points={};faces={};selfs={}
for o in bpy.context.scene.objects:
    if o.type!='MESH': continue
    ev=o.evaluated_get(dg);me=ev.to_mesh();me.calc_loop_triangles()
    key=o.name.split(' • ')[0] if o.name.startswith(('HEAD','BODY')) else o.name
    v=np.array([tuple(ev.matrix_world @ p.co) for p in me.vertices])
    f=[tuple(t.vertices) for t in me.loop_triangles]
    tree=BVHTree.FromPolygons(v.tolist(),f,all_triangles=True)
    trees[key]=tree
    points[key]=v
    faces[key]=np.array(f)
    if not key.startswith(('BODY','HEAD','Ear')):
        n=sum(a<b and set(f[a]).isdisjoint(f[b]) for a,b in tree.overlap(tree))
        if n:selfs[key]=n
    ev.to_mesh_clear()
contacts=[]
for a,b in itertools.combinations(trees,2):
    n=len(trees[a].overlap(trees[b]))
    if n:contacts.append([a,b,n])
def width(name,z,cap):
    vv=points[name]*4
    f=faces[name]
    a=vv[f.ravel()];b=vv[np.roll(f,1,axis=1).ravel()]
    m=(a[:,2]<z)&(b[:,2]>=z);ab=b[m]-a[m]
    pts=a[m]+ab*((z-a[m,2])/ab[:,2])[:,None]
    return round(float(np.ptp(pts[np.abs(pts[:,0])<cap,0])),5)
cuts=[('head',6.035,1),('neck',5.43,1),('shoulders inc deltoids',5.08,1),('waist excluding arms',4.18,.64),('hips excluding arms',3.42,.78),('knees total span',1.75,1),('ankles total span',.42,1)]
widths=[[n,z,width('HEAD' if n=='head' else 'BODY',z,c)] for n,z,c in cuts]
data=dict(widths_H=widths,contacts=contacts,marker_self_pairs=selfs)
print(data)
with Path(sys.argv[-1]).open('x') as f:json.dump(data,f,indent=2)
