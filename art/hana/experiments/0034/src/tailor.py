"""003.4. Cut and brush the shared outfit in rest-space centimetres."""
from math import sin, cos, exp, floor, ceil
import bpy
from mathutils import Vector
import numpy as np
from paint import store, shape

BRUSH='Hana | Indigo folds, abrasion, ink'
DYES=('Field trousers','Wool ·','Brigandine','Sleeve •','Tanned leather','Leather •',
      'Leather edges','Glove • storm','Glove • reinforcement','Knitted gaiter')


def pattern(masked):
    # Channels are individually editable. Work at 16 texels/cm and bound
    # each brush to its local rectangle instead of stamping a repeated tile.
    canvas=np.zeros((3,2304,1024),dtype=np.float32)
    def mark(channel,opacity,*pts):
        a,b=zip(*pts)
        l=max(0,floor((min(a)+32)*16))
        r=min(1024,ceil((max(a)+32)*16))
        low=max(0,floor(min(b)*16))
        high=min(2304,ceil(max(b)*16))
        if r<=l or high<=low:
            return
        z,x=np.mgrid[low:high,l:r]
        stamp=shape((x+.5)/16-32,(z+.5)/16,list(pts))
        view=canvas[channel,low:high,l:r]
        np.maximum(view,stamp*opacity,out=view)

    def brush(layer,a,b,w,tint=1.,bias=.37):
        x,z=a
        dx,dz=b[0]-x,b[1]-z
        k=w/(dx*dx+dz*dz)**.5
        mark(layer,tint,a,(x+dx*bias-dz*k,z+dz*bias+dx*k),b,
             (x+dx*(bias+.22)+dz*k*.29,z+dz*(bias+.22)-dx*k*.29))

    # Alternating planes of the staggered wrap, then the compression creases
    # above the elastic ankles. Leave quiet space at the outside of the knee.
    for s in (-1,1):
        def point(x,z):
            return (s*x,z+(.78*sin(z*.39)+.44 if s<0 and 30<z<79 else 0))
        for x,z,u,v,w in [
            (14,88,6.8,59,1.65),(5.7,85,3.2,68,.91),(14.9,72,16.5,59,.69),
            (6,69,7.2,54,.74),(17.9,62,6.2,49.3,1.75),(14.5,57,8.2,52,.37),
            (13.6,46.2,5.2,53,1.18),(18.9,49.5,14.9,44.6,.62),
            (6.1,45.8,9.4,41.6,.42),(19.7,46.6,5.7,34.5,1.44),
            (11,40.3,5.1,34.8,.33),(19.2,35.2,10,40.8,1.04),
            (20.7,33.5,15,29.4,1.13),(7.3,33.1,13,29.7,.9),(9.8,31.5,11,29,.42),
            (5.2,98.2,2.3,84,.74),(12.2,96.4,15,79,.85),
            (19,124,26.7,115,1.24),(17.8,118,23,113,.9),(25.6,117,19.1,109,1.51),
            (19.8,111,26,106,.87),(18,105.3,25,107,.34),
            (24.3,102,19.6,97,.52),(21.6,97.4,26.4,93,.81)]:
            if 29<z<69:
                # Alternate slopes with the folds. Avoid a regular cross motif.
                if (z in (46.2,35.2,45.8) and s>0) or (z in (62,40.3,46.6) and s<0):
                    continue
                u=x+.69*(u-x)
                v=z+.69*(v-z)
            brush(0,point(x,z),point(u,v),w*s,.64 if v>45 else .49)
            brush(1,point(x,z+.34),point(.22*x+.78*u,.22*z+.78*v+.39),-.20*w*s,.27)
            if w>.85 and z>64:
                brush(2,point(x,z),point(u,v),.117*s,.65)
        # Broken shine along ankle, instep, toe and upper.
        for i,(x,z,u,v,w) in enumerate([
                (9.3,23.52,16.6,24,.21),(10,22.9,12,23.1,.11),(15,22.5,18,23,.14),
                (17.2,20.4,17.9,15,.35),(10.2,18.7,10.1,16,.18),
                (18,13.5,13,12.1,.26),(9.4,12.75,13,11.4,.31),(16.8,11,18.6,10,.24),
                (12.6,7.5,17.5,6.9,.28),(11,5.09,16.2,5.72,.34),
                (12.28,5.38,14.36,5.78,.19),(16.5,5.5,20,5.3,.25),
                (12.62,3,19.42,3.12,.12)]):
            brush(1,point(x,z),point(u,v),s*w,.76)
            if i%2:
                brush(0,point(x,z-.37),point(u,v-.29),s*w*1.37,.94)
        for j in range(8):
            x=9.5+1.21*j
            brush(1,(s*x,3.67),(s*(x+.67),3.71),.097,.56)
        for j in range(7):
            x=4.5+j*1.49
            brush(1,(s*x,102.76),(s*(x+.86),102.85),.12,.74)
        for j in range(6):
            brush(2,(s*(10.6+j),23.05),(s*(10.5+j),28.7),.147,.8)
    for x,z,u,v,w in [(-12,68,6,99,1.14),(-16,77,8.8,103,1.27),
                      (-10,90,6.7,100,1.37),(-8,107,9,126,1.42),(-7,101,10,117,.81),
                      (13.5,103,3,111,1.1),(6,107,14,119,.7),(9,94,13,90,.42),
                      (-13,116,-6.4,119,.78),(-13.4,121,1,129,1.3),(1,120,13,125,.66)]:
        brush(0,(x,z),(u,v),w,.69)
        brush(1,(x+.31,z),(u+.61,v),-.26*w,.42)
        if z<100:
            brush(2,(x+.02,z+.15),(.33*x+.67*u,.33*z+.67*v),-.094,.56)
    if not masked:
        # Patina on strap and pocket top. Individual nicks on exposed corners.
        for j in range(8):
            x=-20+j*.92
            brush(1,(x,96.37+j*.129),(x+.74,96.43+j*.129),.17,.71)
        for x,z,u,v in [(-19,91,-17,92),(-20,94,-19.6,91),(-18,85,-15,85.6),
                        (-15,94,-14.1,94.3),(-19.8,90,-19,86.4),(-11.7,96,-11,94.5)]:
            brush(1,(x,z),(u,v),.18,.67)
    return store(BRUSH,list(canvas))


def apply_ink(g,name,paint):
    if not name.startswith(DYES):
        return paint
    n=g.node('TexImage','Tailor · UV dry strokes')
    n.image=bpy.data.images[BRUSH]
    uv=g.node('UVMap')
    uv.uv_map='Tailor'
    g.feed(n.inputs[0],uv.outputs[0])
    fold,wear,line=g.split(n.outputs[0])
    _,y,z=g.split(g.geom['Position'])
    facing=g.op('SUBTRACT',1,g.step(y,-2.8,3.6))
    fold=g.op('MULTIPLY',fold,g.op('ADD',.28,g.op('MULTIPLY',facing,.72)))
    wear=g.op('MULTIPLY',wear,facing)
    line=g.op('MULTIPLY',line,facing)
    dark=name.startswith(('Leather','Tanned'))
    paint=g.mix(paint,'1C1320',g.op('MULTIPLY',fold,.59))
    paint=g.mix(paint,'D39E74' if dark else 'B39D9A',g.op('MULTIPLY',wear,.28 if dark else .13))
    return g.mix(paint,'180F1B',g.op('MULTIPLY',line,.67))


def refine(masked):
    pattern(masked)
    for ob in list(bpy.context.scene.objects):
        if ob.type not in ('MESH','CURVE'):
            continue
        section=ob.users_collection[0].name
        if section not in ('Torso','Lower','Arms'):
            continue
        world=ob.matrix_world
        inv=world.inverted()
        def fit(co):
            x,y,z=world@co
            if section=='Torso':
                x*=1-.037*exp(-((z-106)/7.5)**2)
                y*=1-.024*exp(-((z-105)/7.)**2)+.03*exp(-((z-121)/5.2)**2)
            if section=='Arms':
                # Rotate the trodden linen welt slightly with the elbow.
                u=min(1.,max(0.,1-abs(z-106.)/11))
                z+=.22*(abs(x)-22.)*u**2*(3-2*u)
            if section=='Lower':
                # Preserve the crotch weld. Pull in the knee break, allow
                # extra room either side of the ankle gathers and angle toes.
                side=1 if x>0 else -1
                knee=exp(-((z-49)/4.5)**2)
                h=exp(-((z-34)/4.1)**2)
                h*=min(1.,max(0.,(z-26)/3.))
                x+=(x-side*12)*(.082*h-.062*knee)
                y+=y*(.059*h-.04*knee)
                if z<28:
                    a=side*.076*min(1,(28-z)/3.)
                    x-=side*13.3
                    x,y=side*13.3+x*cos(a)-y*sin(a),x*sin(a)+y*cos(a)
            return inv@Vector((x,y,z))
        if ob.type=='CURVE':
            for spline in ob.data.splines:
                for pt in spline.bezier_points:
                    pt.co=fit(pt.co)
            continue
        m=ob.data
        for v in m.vertices:
            v.co=fit(v.co)
        m.update()
        if any(slot.material and slot.material.name.startswith(DYES) for slot in ob.material_slots):
            uv=m.uv_layers.new(name='Tailor')
            for q in m.loops:
                x,y,z=world@m.vertices[q.vertex_index].co
                uv.data[q.index].uv=((x+32)/64,z/144)
        if ob.name.startswith(('Harem trouser','Tunic ·','Lower left wrap','Lower right wrap','Sleeve • charcoal')):
            # Blend the crease normals with their polygon's plane only where
            # a diagonal ridge turns; do not facet the entire limb.
            normals=[None]*len(m.loops)
            for f in m.polygons:
                for i in f.loop_indices:
                    v=m.vertices[m.loops[i].vertex_index]
                    weight=min(.54,.21+abs(1-v.normal.dot(f.normal))*1.4)
                    normals[i]=v.normal.lerp(f.normal,weight).normalized()
            m.normals_split_custom_set(normals)
