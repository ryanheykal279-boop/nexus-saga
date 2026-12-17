"""Probe the 20 seams kept under review. Visibility at crossing samples, not a posed test."""
import bpy,csv,sys
from pathlib import Path
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from mathutils.geometry import intersect_ray_tri

s=bpy.context.scene
dg=bpy.context.evaluated_depsgraph_get()
cache={}
def geometry(name):
    if name not in cache:
        o=s.objects[name].evaluated_get(dg)
        m=o.to_mesh()
        m.calc_loop_triangles()
        p=[o.matrix_world@v.co for v in m.vertices]
        t=[tuple(f.vertices) for f in m.loop_triangles]
        cache[name]=(BVHTree.FromPolygons(p,t,all_triangles=True),[[p[k] for k in f] for f in t])
        o.to_mesh_clear()
    return cache[name]

def crossing(t,u):
    hits=[]
    for a,b in ((t,u),(u,t)):
        for i in range(3):
            edge=a[(i+1)%3]-a[i]
            x=intersect_ray_tri(b[0],b[1],b[2],edge,a[i],True)
            if x is not None and (x-a[i]).length<=edge.length+1e-7:
                hits.append(x)
    if hits:return sum(hits,Vector())/len(hits)
dirs={n:s.objects[n].matrix_world.to_quaternion()@Vector((0,0,-1)) for n in ('Front','ThreeQuarter','ThreeQuarterLeft','Right','Left','Back')}
with Path('review/003R/contacts.csv').open() as f:
    pairs=[(r['object_a'],r['object_b']) for r in csv.DictReader(f) if r['class']=='semak']
with Path(sys.argv[-1]).open('x',newline='') as f:
    writer=csv.writer(f,lineterminator='\n')
    writer.writerow(['a','b','overlap','samples',*dirs])
    for a,b in pairs:
        t,p=geometry(a)
        u,q=geometry(b)
        cross=t.overlap(u)
        pts=[v for i,j in cross if (v:=crossing(p[i],q[j])) is not None]
        visible=[]
        for d in dirs.values():
            count=0
            for v in pts:
                hit,loc,*_=s.ray_cast(dg,v-3*d,d,distance=3.001)
                count+=int(hit and (loc-v).length<=.00025)
            visible.append(count)
        writer.writerow([a,b,len(cross),len(pts),*visible])
