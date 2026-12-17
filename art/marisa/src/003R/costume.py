"""Apply only to a reopened R01 file. Target must be a new .blend."""
import bpy,sys
from math import sin,cos,pi,exp
from mathutils import Vector
from pathlib import Path
out=Path(sys.argv[-1]).resolve()
assert not out.exists() and out.suffix=='.blend'
S=bpy.context.scene
assert S['revision']=='003R / R01'

def ease(x):
    a=min(max(x,0),1)
    return a*a*(3-2*a)
def rolled(o,depth):
    m=o.modifiers.new('Rolled trim','SOLIDIFY')
    m.thickness=depth*.25
    m.offset=-1
def cuff_fit(mesh,cx,cy,rx,ry,lo,hi):
    for v in mesh.vertices:
        a=v.index%32*pi/16
        t=v.index//32/5
        r=1-.012*(2*t-1)**4
        v.co=Vector((cx+rx*r*sin(a),cy-ry*r*cos(a),lo+(hi-lo)*t))*.25
def pant(o,s):
    # Thigh seam stays on its own side. Ease into the band before widening.
    verts=o.data.vertices
    source=[v.co.copy()*4 for v in verts]
    # Original rows per checker repeat alternate between two and three.
    # Distribute the colour transitions by height, independent of row count.
    splits=[0,3,5,8,11,13,16,19,21,24,27,29,32]
    h=[.508,.713,.953,1.245,1.55,1.86,2.16,2.46,2.76,3.06,3.35,3.65,3.938]
    heights=[source[i*40].z for i in range(33)]
    for j in range(33):
        k=next(k for k in range(12) if j<=splits[k+1])
        z=h[k]+(h[k+1]-h[k])*(j-splits[k])/(splits[k+1]-splits[k])
        q=next((i for i in range(32) if z<=heights[i+1]),31)
        t=(z-heights[q])/(heights[q+1]-heights[q])
        for i in range(40):
            x,y,_=source[40*q+i].lerp(source[40*(q+1)+i],t)
            x*=s
            k1=ease((.781-z)/.202)
            x-=.17*(x-.32)*k1
            y-=.21*(y-.05)*k1
            x+=.076*exp(-((z-1.21)/.55)**2)*ease((x-.19)/.57)
            x-=.029*exp(-((z-2.6)/.6)**2)*ease((x-.11)/.63)
            if x<.13:
                x=.008+.122*exp((x-.13)/.122)
            if z>3.65:
                x-=.031*ease((z-3.65)/.28)*ease((x-.23)/.28)
                y-=.105*(y-.012)*ease((z-3.65)/.23)
            verts[40*j+i].co=Vector((s*x,y,z))*.25

for o in S.objects:
    if o.name.startswith('Circlet •') and 'piping' in o.name:
        o.modifiers['Turned band edge'].thickness=.0021
    if o.type!='MESH' or not o.users_collection[0].name.startswith('20'):continue
    n=o.name
    mesh=o.data
    s=1 if sum(v.co.x for v in mesh.vertices)>0 else -1
    if n.startswith('Trousers'):
        pant(o,s)
    if n=='Throat fillet':
        cuff_fit(mesh,0,.042,.294,.278,5.301,5.355)
        rolled(o,.006)
    if n.startswith('Ankle welt'):
        cuff_fit(mesh,.321*s,.053,.209,.205,.439,.47)
        rolled(o,.006)
    if n.startswith('Gather'):
        cuff_fit(mesh,.321*s,.053,.205,.202,.444,.609)
        rolled(o,.006)
    if n.startswith('Puff welt'):
        cuff_fit(mesh,.75*s,.031,.216,.242,4.495,4.526)
        rolled(o,.005)
    if n.startswith('Puff band'):
        cuff_fit(mesh,.75*s,.031,.213,.236,4.501,4.61)
        rolled(o,.005)
    if n.startswith('Cuff piping'):
        h=3.423 if mesh.vertices[0].co.z*4<3.48 else 3.547
        cuff_fit(mesh,1.013*s,-.02,.176,.186,h-.011,h+.011)
        rolled(o,.005)
    if n.startswith(('Belt gold','Boot piping')):
        rolled(o,.005)
    if n.startswith('Boot piping'):
        cuff_fit(mesh,.321*s,.05,.162,.173,.343,.371)
        o.modifiers['Rolled trim'].thickness=.0032
    if n=='Belt gold':
        cuff_fit(mesh,0,.017,.617,.431,3.866,3.915)
    if n.startswith('Wrist guard'):
        cuff_fit(mesh,1.013*s,-.02,.172,.182,3.411,3.559)
        rolled(o,.005)
    for v in mesh.vertices:
        x,y,z=v.co*4
        if n=='Fan pleats':
            # Draw the bottom into the neck opening, no cream fabric below yoke.
            i=v.index//96
            a=(v.index%96)*pi/48
            dz=[5.284,5.303,5.325,5.351,5.387,5.427,5.451,5.464][i]
            rx=[.232,.25,.268,.292,.303,.312,.322,.332][i]
            r=1+(.012+.102*ease((dz-5.34)/.12))*cos(16*a+.18*sin(i*pi/7))
            x,y,z=rx*r*sin(a),.042-(rx-.018)*r*cos(a),dz
        elif n=='Collar inset':
            x*=.966
            y=.042+.966*(y-.042)
            z+=.006
        elif n.startswith('Sleeve inset'):
            z+=.026
            x=1.023*s+(x-1.023*s)*.965
            y=-.03+(y+.03)*.965
        elif n.startswith('Bishop sleeve'):
            t=ease((3.646-z)/.112)
            x-=.26*t*(x-1.01*s)
            y-=.27*t*(y+.017)
            z-=.035*ease((z-4.44)/.13)
        elif n.startswith('Wrist ruffle'):
            t=ease((z-3.326)/.082)
            x-=.09*t*(x-1.013*s)
            y-=.09*t*(y+.02)
        elif n.startswith('Puff.'):
            t=ease((4.696-z)/.117)
            x-=.26*t*(x-.747*s)
            y-=.27*t*(y-.031)
            x+=s*.037*ease((.71-abs(x))/.33)*ease((5.18-z)/.27)
        elif n=='Fitted corsage':
            k=ease((4.153-z)/.197)
            x*=1-.047*k
            y-=.061*(y-.008)*k
        elif n.startswith(('Hip skirt','Skirt border')):
            k=ease((z-3.71)/.17)
            x*=1-.046*k
            y-=.054*(y-.019)*k
        elif n.startswith('Placket'):
            z-=.037*ease((4.28-z)/.14)
            if n=='Placket.001':
                dz=.254*ease((z-4.56)/.24)
                y-=.048*(dz/.254)**1.45
                z+=dz
        elif n.startswith('Sole lily'):
            z+=.012
        elif n.startswith(('Curled shoe','Shoe ','Toe scroll')):
            # Lift the bell and the turned toe in a shared continuous field.
            z+=.034*ease((-y-.482)/.172)
            x+=s*.039*ease((-y-.519)/.15)
        elif n.startswith('Tabard') or n.startswith('Bias braid'):
            # Bend closer to hip, slight outward kick at the hem.
            y-=.032*(1 if y>0 else -1)*ease((3.88-z)/.6)*(1-.64*ease((2.99-z)/.31))
        elif n.startswith(('Petal shoulder','Gilt ridge','Shoulder finial')):
            z+=.016*ease((abs(x)-.46)/.41)
        v.co=Vector((x,y,z))*.25
    mesh.update()
S['revision']='003R / R02'
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
