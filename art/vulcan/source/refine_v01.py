"""Refine the recovered C01 data in place in memory, then save to a new filename."""
import bpy,sys
from pathlib import Path
from math import sin,cos,exp,pi,ceil
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from random import Random
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
import forge as f, hair, mantle
D=bpy.data
U=f.SCALE
assert Path(D.filepath).name=='VULCAN_V01_C01.blend'
dst=Path(sys.argv[sys.argv.index('--')+1]).resolve()
if dst.exists(): raise FileExistsError(dst)
r=Random(404)
f.MATS.update({m.name.split(' • ')[1]:m for m in D.materials})
original=set(D.objects)
def group(k):return D.collections[k].objects
def g(t): return exp(-t*t)
def surface(obs):
    vs=[];fs=[]
    for o in obs:
        base=len(vs)
        fs.extend([tuple(i+base for i in p.vertices) for p in o.data.polygons])
        vs.extend([v.co/U for v in o.data.vertices])
    bvh=BVHTree.FromPolygons(vs,fs)
    def height(x,z,sign=-1):
        q=bvh.ray_cast(Vector((x,110*sign,z)),Vector((0,-sign,0)))[0]
        if q is None: raise ValueError((x,z))
        return q.y
    return height

# Retain the overlap of collar and deltoid. Compress the stacked fold height,
# feather the shoulder leaves at their ends and replace a dead-straight rear seam
# with a crossing, wind-swept fold.
for o in group('mantle'):
    for v in o.data.vertices:
        x,y,z=v.co/U
        a=abs(x)
        if o.name.startswith(('Cowl','Stitch','Mantle  /  chevron','Mantle  /  fire lace')):
            w=g((z-653)/38)*max(0,min(1,(67-a)/16))
            z+=w*(-4.6+sin(.115*x+.02*y)*1.4)
            y*=1-.075*w
            if y>0: z+=3.75*sin(x*.066)*w
        if 'outer blades' in o.name or 'splinter' in o.name:
            c=g((a-78)/19)*g((z-596)/21)
            y*=1-.103*c
            z-=2.85*c
        v.co=Vector((x,y,z))*U
    o.data.update()
# Narrow and lengthen the scales approaching the midline. Retain their outer
# anchor points, vary their taper, sculpt muscle boundaries under the plates.
for o in group('torso'):
    if o.name.startswith(('02 ','Intercostal')):
        for v in o.data.vertices:
            x,y,z=v.co/U
            if y>=0:continue
            t=max(0,min(1,(38-abs(x))/20))
            x+=(-1 if x<0 else 1)*t*(1.1+1.3*sin(.19*z))
            y+=t*2.5
            z+=t*(-1.84+1.1*sin(.25*z+abs(x)*.61))
            v.co=Vector((x,y,z))*U
    if o.name.startswith('01 '):
        for v in o.data.vertices:
            x,y,z=v.co/U
            if y>-8 or z>623 or z<502:continue
            t=abs(x)
            shift=0
            for za,w in [(575,7),(558,9),(538,10),(516,10)]:
                u=z-za-.27*(t-9)
                shift+=g((t-10.2)/8.4)*(2.45*g((u+w)/2.2)-2.05*g(u/(w*.74)))
            shift+=1.55*g((t-20.2-.09*(z-554))/2.8)*g((z-550)/36)
            shift+=1.95*g(t/2.9)*g((z-595)/14)
            shift-=1.6*g((t-22)/11)*g((z-597)/10)
            v.co.y+=shift*U
    o.data.update()
# Surface fit the C01 pulse lines. Retain their varying width and each ring
# section intact while shifting the ring onto the sculpted shell.
stone=[o for o in group('torso') if o.name.startswith(('01 ','02 ','03 ','04 ','Sternal'))]
height=surface(stone)
for o in group('torso'):
    if not o.name.startswith('Pulse'): continue
    ring=5
    assert len(o.data.vertices)%ring==0
    for i in range(0,len(o.data.vertices),ring):
        vs=[o.data.vertices[k] for k in range(i,i+ring)]
        cen=sum([v.co/U for v in vs],Vector())/ring
        x,y,z=cen
        sign=1 if y>0 else -1
        offset=height(x,z,sign)+.09*sign-y
        for v in vs:v.co.y+=offset*U
    o.data.update()
# Seat each facet of the star against the chest rather than a flat card.
for o in group('torso'):
    if 'Solar heart' not in o.name: continue
    sign=1 if o.data.vertices[0].co.y>0 else -1
    layer={'lava':.34,'gold':.94,'core':1.32}[o.data.materials[0].name.split(' • ')[1]]
    for v in o.data.vertices:
        x,y,z=v.co/U
        v.co.y=(height(x,z,sign)+sign*(layer+(.75 if v.index==16 else -.25 if v.index==17 else .0)))*U
    o.data.update()
f.collection('torso')
def vein(side,guid,sign=-1,glow='ember'):
    ps=[];rs=[]
    for i,(a,b) in enumerate(zip(guid,guid[1:])):
        steps=ceil((Vector(a)-Vector(b)).length/1.45)
        for j in range(steps+1):
            if i and j==0: continue
            x,z,w=Vector(a).lerp(Vector(b),j/steps)
            x*=side
            ps.append((x,height(x,z,sign)+.10*sign,z));rs.append(w)
    f.tube('Cinder • branching capillary',ps,rs,glow,n=4)
for side in [-1,1]:
    # Fragmenting costal seams and darkened attachment plates.
    for j,(x,z) in enumerate([(20,508),(19,526),(22,542),(24,561),(29,575),(40,591)]):
        x+=r.uniform(-1.1,1.1)
        trace=[(x-6,z-6,.01),(x-.8,z+.7,.18),(x+3,z+1,.37),(x+7,z+7,.18),(x+12,z+10,.01)]
        vein(side,trace)
        vein(side,[(x+3,z+1,.21),(x+2.1,z+5.5,.13),(x+4,z+9,.01)])
        if j%2:vein(side,[(x+7,z+7,.11),(x+10,z+4.5,.23),(x+16,z+6,.01)])
        # Chisel underside of the rib with irregular transition flakes.
        for k in range(3):
            dx=x+r.uniform(-2,4)+k*2.8
            dz=z+1.9*k+r.uniform(-2.8,1.8)
            px=[(-3.8,-2.9),(-.9,1),(4.2,4.7),(2.,-.45),(-.2,-1.95),(1,0)]
            vs=[(side*(dx+a),height(side*(dx+a),dz+b)-d,dz+b) for (a,b),d in zip(px,[.1,.34,.1,.45,.2,1.15])]
            fs=[(i,(i+1)%5,5) for i in range(5)]
            if side>0:fs=[q[::-1] for q in fs]
            f.mesh('Cinder • lamina',vs,fs,['skin_dark','basalt','obsidian','basalt','scoria'])
    for j in range(5):
        y=519+j*17.5
        x=5+j*1.65
        vein(side,[(x,y+5,.02),(x+6,y-1,.26),(x+9,y-7,.18),(x+15,y-12,.01)],1)
        vein(side,[(x+9,y-7,.155),(x+10,y-4,.12),(x+14,y-2,.02)],1)
    for j in [535,556,575]:
        vein(side,[(0,j-6,.09),(2.5,j-5,.25),(6.1,j-3,.01)])
# Seat swept hooked shoulder vanes over upper-arm insertion and add ember-tipped
# secondary chips so the transition reads from the side and in silhouette.
f.collection('mantle')
for s in (-1,1):
    for i in range(5):
        y=(i-2)*7.4
        q=abs(i-2)
        p=[(42,y*.65,625,1),(60,y,629-q*3,7),(73,y*1.23,620-q*3,7.9),
           (86,y*1.32,607-q*4,7.35),(89,y*1.11,596-q*4,4.3),(94-2*q,y,587-q*5,2.25),(96-q*3,y*1.13,579-q*4,.05)]
        mantle.vane('Mantle  /  serrated overlap',[(s*x,j,z,w) for x,j,z,w in p],(0,s,.18),.74,-1 if i==1 else 0,1)
    for j in range(2):
        p=[(44,-18,628,1),(60,-23,624,3.7),(72,-25,613,5),(82,-21,608,3.3),(97,-18,598,.04)]
        mantle.vane('Mantle  /  shoulder split',[(s*x,y*(-1)**j,z,w) for x,y,z,w in p],(0,0,s*(-1)**j),1.05,1)
# Shape the cinder seam around the elbow, connecting the bicep to the forearm.
f.collection('arms')
for s in (-1,1):
    plates=[o for o in group('arms') if 'molten' not in o.name and 'capillary' not in o.name and o in original]
    height=surface(plates)
    vein(s,[(84,547,.01),(90,541,.18),(91,537,.32),(96,533,.22),(99,525,.04)])
    vein(s,[(91,537,.26),(88,534,.15),(87,529,.03)])
# Three swept locks cover the crown junction, preserving the lifted strand.
f.collection('hair')
h=hair.Hair('Part • silver cascade')
for points,tone,roll in [
 ([(3,-12,733,0),(1,-20,742,3),(-10,-25,742,5.2),(-20,-29,738,3.7),(-32,-26,733,0)],2,.45),
 ([(1,-20,737,0),(-1,-28,739,3),(-9,-33,733,3.8),(-19,-35,729,2.6),(-28,-32,727,0)],3,-.45),
 ([(1,-15,737,0),(8,-23,741,3),(17,-26,735,4.5),(21,-30,725,2),(31,-27,719,0)],2,.54),
 ([(6,-19,739,0),(13,-24,743,1),(23,-25,740,1.4),(31,-18,739,.7),(35,-15,742,0)],3,.3)]:
    h.lock(points,tone,roll,(0,-1,1))
h.finish()
for ob in set(D.objects)-original:
    for v in ob.data.vertices:v.co*=U
    ob.data.update()
bpy.context.scene['Checkpoint']='C02 • adjusted mantle, torso, fissures, upper arms, crown'
bpy.ops.wm.save_as_mainfile(filepath=str(dst),compress=True)
