"""Blender -b D03R.blend --python-exit-code 1 -P hair_hat.py -- new.blend"""
import bpy,bmesh,hashlib,sys,math
from pathlib import Path
from mathutils import Vector
from math import sin,cos,pi,exp
out=Path(sys.argv[-1]).resolve()
assert not out.exists() and out.suffix=='.blend'
assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()=='92c65f10f8ffa472957bade764ca4ac34af32b90e5a9a8da4337af165db4aa34'
S=bpy.context.scene
def finish_pole(o,w,reverse=False):
    # Close only the tiny crown circle, preserving the lower edge for fitting.
    mesh=o.data
    b=bmesh.new()
    b.from_mesh(mesh)
    ring=list(b.verts)[-w:]
    centre=b.verts.new(sum((p.co for p in ring),Vector())/w)
    uv=b.loops.layers.uv.active
    for i,p in enumerate(ring):
        f=b.faces.new([p,ring[(i+1)%w],centre][::-1 if reverse else 1])
        f.smooth=True
        for l in f.loops:
            l[uv].uv=((i+(.5 if l.vert==centre else 0 if l.vert==p else 1))/w,1 if l.vert!=centre else 1.004)
    b.to_mesh(mesh)
    b.free()
    mesh.update()
def cubic(t):
    t=max(0,min(t,1))
    return t*t*(3-2*t)
def polish(o):
    # Smooth along the flow of a lock without collapsing its lenticular section.
    vs=o.data.vertices
    assert len(vs)==152
    for _ in range(2):
        src=[v.co.copy() for v in vs]
        for i in range(10,140):
            vs[i].co=src[i]*.58+.21*(src[i-10]+src[i+10])
    for j in range(15):
        t=j/14
        row=vs[j*10:(j+1)*10]
        mid=sum((v.co for v in row),Vector())*.4
        sign=1 if mid.x>0 else -1
        shift=Vector()
        if o.name.startswith('Nape'):
            # Separate the long and short cascades at the nape.
            i=int(o.name.partition('.')[2] or '0')
            rad=Vector((mid.x,mid.y-.045,0)).normalized()
            tang=Vector((rad.y,-rad.x,0))
            shift=rad*(.068*cubic((t-.39)/.48) if i>=12 else .016*cubic((t-.37)/.42))
            shift+=tang*(.052*sin((i+.4)*1.17)*t*t)
            shift.z=.030*cos(i*1.67)*t*t+.034*max(0,rad.y)*t*t
            if i<12:
                shift.y-=.087*max(0,rad.y)*t**3
                shift.x+=sign*.042*t**3
        if o.name.startswith('Flyaway'):
            shift.x=sign*(.047*t*t-.006*sin(t*pi))
            shift.z=.018*t*t
            shift.y-=.062*t**3
        if o.name.startswith('Temple •'):
            shift.x=.038*sign*t*t
            shift.z=.032*t**3
        if o.name.startswith('Fringe • arch'):
            shift.x=sign*.055*t**3
            shift.z=.037*t**4
        if o.name.startswith('Fringe • centre'):
            shift.z=.023*t**3
            shift.x=.014*t**3
        if o.name.startswith('Temple cascade'):
            shift.y=-.016*t*t
            if mid.y<-.23:
                shift.x=-sign*.023*t**3
                shift.z=.03*t**3
        if o.name.startswith('Flick'):
            shift.x=sign*.062*t**3
            shift.z=.04*t**3
        for v in row:
            d=v.co*4-mid
            v.co=(mid+shift+d*(1-.15*cubic((t-.59)/.37)))*.25
    for i,j in [(150,0),(151,14)]:
        vs[i].co=sum((v.co for v in vs[j*10:(j+1)*10]),Vector())*.1
    o.data.update()
for o in S.objects:
    if o.type!='MESH':continue
    n=o.name
    if n.startswith(('Nape feather','Temple','Fringe','Flyaway','Flick')):
        polish(o)
    if n=='Opaque underlayer':
        finish_pole(o,48)
    if n in ('Head pad','Quilted lining'):
        finish_pole(o,72,n=='Quilted lining')
    if n.startswith('Circlet') or n in ('Head pad','Quilted lining'):
        for v in o.data.vertices:
            x,y,z=v.co*4
            # The lower gold edge follows the brow instead of a straight cut.
            v.co.z+=.25*(.056*exp(-(x/.39)**2)*cubic((-y-.07)/.39)*cubic((6.61-z)/.25))
        o.data.update()
    if n.startswith('Circlet'):
        m=o.modifiers.new('Turned band edge','SOLIDIFY')
        m.thickness=.00115 if 'underfelt' not in n else .0016
        m.offset=-1
    if n.startswith(('Horn','Hook','Hat ','Bell cap')):
        # Slightly wider overhang. Entire terminal assembly follows each horn.
        for v in o.data.vertices:
            x,y,z=v.co*4
            side=1 if x>0 else -1
            u=cubic((abs(x)-.435)/.36)
            v.co.x+=.25*side*.069*u
            v.co.z-=.25*.048*u
        o.data.update()
S['revision']='003R / R01'
S['baseline']='6dcf4e9828f03a6a50d95cbe3a92dfdeedde3888'
# Existing preview suns only. A broad unoccluded fill lifts the bangs against the eyes.
fill=bpy.data.objects['Studio • fill'].data
fill.use_shadow=False
fill.energy=1.16
bpy.data.objects['Studio • fill'].rotation_euler=Vector((-.25,1,.08)).to_track_quat('-Z','Y').to_euler()
bpy.data.objects['Studio • key'].data.angle=.72
S.world.color=(.128,.109,.165)
S.camera=bpy.data.objects['Front']
S.camera.data.ortho_scale=1.96
S.camera.location.z=.866
S.render.resolution_x=720
S.render.resolution_y=1200
S.render.resolution_percentage=100
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
