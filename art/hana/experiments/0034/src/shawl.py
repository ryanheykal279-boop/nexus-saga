"""Hana 003.4 mechanic. Bias drape, broken curled hems and clasp."""
from math import sin, cos, exp
from random import Random
from mathutils import Vector
import bpy
from kit import mesh, mat


def _bend(point):
    """Apply the same rest-space pull to cloth, ink, loose yarn and piping."""
    x,y,z=point
    outside=min(1.,max(0.,(abs(x)-5.)/16.))
    fall=min(1.,max(0.,(138-z)/30))
    if y>0:
        free=min(1.,max(0.,(125-z)/77))
        wave=sin((130-z)*.092+x*.028)
        x+=free*(1.85*wave+2.4)+outside*fall*wave
        y+=free*(4.1+.92*sin(x*.245+z*.065)+2.1*wave)
        z+=free*(1.5*cos(x*.33)+.36*sin(x*.55))
    else:
        tension=min(1.,max(0.,(abs(x-9.)-5.)/17.))
        hollow=exp(-((x+10)/8)**2-((z-124)/9)**2)
        z-=tension*(1.2*sin((x+3)*.13+.5)+2.7*hollow)
        y-=tension*(.08*sin(z*.64-x*.14)+.46*hollow)
    return Vector((x,y,z))


def _patina(o):
    # Give each hammered segment its own slight rake so the bright plane
    # changes across the bevel rather than lighting as a flat yellow ring.
    import math
    center=Vector((9,-17.2,133))
    for p in o.data.vertices:
        x,y,z=p.co-center
        a=math.atan2(z,x)
        rad=(x*x+z*z)**.5
        p.co.y+=(rad-3.45)*(.19*sin(4*a)+.12*cos(3*a))+.065*sin(7*a)
    o.data.update()


def _fray(o, pigments, rng):
    # Add thin tapered fragments at the actual curved boundary rather than
    # displacing the entire solidified fold. Construct from garment grid in cm.
    name=o.name
    points,faces,slots=[],[],[]
    verts=o.data.vertices
    rear=name.startswith('Cowl')
    held=('neck' in name or 'middle' in name)
    def chip(a,b,c,ink):
        if (b-a).cross(c-a).length<.0001:
            return
        j=len(points)
        points.extend((a,b,c))
        faces.append((j,j+1,j+2))
        slots.append(ink)
    for i in range(2,41):
        a,b=(verts[q*11+10].co.copy() for q in (i,i+1))
        up=verts[i*11+9].co-a
        if abs(a.x-9)<4 and a.y<0 or (a-b).length<.29:
            continue
        if rng.random()<.18:
            continue
        over=Vector((0,.05 if rear else -.116,0))
        tug=Vector((-.36 if a.x<0 else .37, .22 if rear else -.16,-1))
        scale=(.59 if held else 1.32)*rng.uniform(.18,1.54)
        if i in (7,18,32):
            scale*=1.63
        u=rng.uniform(.01,.39)
        v=u+rng.uniform(.15,.59)
        tip=a.lerp(b,v)+tug*scale
        start=a.lerp(b,u)
        end=a.lerp(b,v)
        chip(start+up*.12,end+up*.14,tip,0)
        chip(start+over,end+over,tip+.9*over,0)
        chip(start+over*1.2,start.lerp(end,.11)+over*1.2,tip+over,1)
        if rng.random()<.61:
            # A broken ochre glint on the frayed, light-catching selvedge.
            chip(a+over,a.lerp(b,.66)+over+up*.087,b+over,2)
        if rng.random()<.42:
            foot=a.lerp(b,.67)
            chip(foot+over,foot.lerp(b,.23)+over,foot+over+up*rng.uniform(.27,.7),1)
        if i in (10,14,15,19,23,31,36):
            torn=start+up*.7+over*1.32
            chip(torn,end+over*1.29,start+over*1.25,1)
            chip(torn,end+over*1.41,end+over*1.42+up*.095,2)
    ob=mesh('Mantle • frayed bias / '+name,points,faces,pigments,smooth=False)
    ob.data.polygons.foreach_set('material_index',slots)
    for col in list(ob.users_collection):
        col.objects.unlink(ob)
    o.users_collection[0].objects.link(ob)
    ob.visible_shadow=False


def refine():
    rng=Random(63403)
    folds=[]
    for o in sorted(bpy.data.collections['Mantle'].objects,key=lambda obj:obj.name):
        if o.name.startswith('Brooch • chased'):
            _patina(o)
        elif o.name.startswith('Brooch'):
            continue
        elif o.type=='CURVE':
            if o.name.startswith('Fold • piping'):
                o.data.bevel_depth=.048
            for spline in o.data.splines:
                for v in spline.bezier_points:
                    v.co=_bend(v.co)
                    if o.name.startswith('Fold • piping'):
                        v.radius=rng.uniform(.29,1.03)
        elif o.type=='MESH':
            for v in o.data.vertices:
                v.co=_bend(v.co)
            o.data.update()
            if o.name.startswith(('Shawl •','Cowl • trailing')):
                folds.append(o)
    pigments=[mat('Mantle • faded selvedge','482E46'),
              mat('Fold • exposed thread','271924',glow=1),
              mat('Fold • ochre thread','A66B54',glow=1)]
    for fold in folds:
        _fray(fold,pigments,rng)
