"""003.4 battle tailoring. Three articulated stripes curve towards the collar."""
import bpy
from math import sin, cos, pi, exp
from mathutils import Vector
from kit import oval
from mantle import edge, strip


def shell(u,v,lift=0.):
    # Spline-like sweep from sternum, over deltoid, to the scapula.
    a=(u-.5)*pi*.98
    side=cos(a)
    front=sin(a)
    reach=1-(1.02-v)**1.57
    x=-10.95-2.95*v-(6.98+7.27*reach)*side
    x+=1.63*front*(1-v)
    # The three tips turn inward toward the harness at different heights.
    x+=max(0.,-front)**4*(2.54-1.56*v)
    y=(10.95+.81*v)*front-.57
    z=139.4-11.92*v+side*(2.28-7.94*v*v)
    z+=.48*side*(1-v)+1.93*max(0.,-front)**3*(1-v)
    z+=.82*sin(a*2+.32)+1.1*sin(pi*side)*sin(pi*v)
    z+=1.33*front*(.6-v)
    outward=Vector((-side,front,1.15*(1-v)+.05)).normalized()
    return Vector((x,y,z))+lift*outward


def shoulder():
    col=bpy.data.collections['Mantle']
    for ob in list(col.objects):
        if ob.name.startswith('Pauldron'):
            bpy.data.objects.remove(ob,do_unlink=True)
    before=set(bpy.data.objects)
    metal,lip,thread,iron,leather=[bpy.data.materials[n] for n in (
        'Pauldron • burnished bronze','Brooch • antique brass','Trim • warm gilt',
        'Armor • blued iron','Anchor • leather')]
    def lining(u,v):
        anchor=Vector((-6.45-2*abs(2*u-1),6.3*(2*u-1),138.1-3.1*(2*u-1)**2))
        return shell(u,.04,-.12).lerp(anchor,v)+Vector((0,0,.57*sin(pi*v)))
    strip('Pauldron • inner binding',lining,28,5,iron,.24)
    edge('Pauldron • collar binding',lambda u:lining(u,.69),leather,.106)
    strip('Pauldron • articulated underlay',shell,40,16,iron,.24,reverse=True)
    # Narrow termination at the front of the stack. This metal return
    # connects the three tips like the continuous band in the costume sheet.
    def return_band(u,v):
        t=.003+u*.887
        w=.045+.019*sin(pi*t)
        return shell(.002+v*w,t,.65+.15*sin(pi*v))
    strip('Pauldron • clasp return',return_band,38,5,metal,.29)
    for v in (0.,1.):
        edge('Pauldron • clasp seam',lambda u:return_band(u,v),lip,.059,36)
    for i in range(3):
        def plate(u,v):
            # Ease bronze into a narrow hooked tip. Chamfer both lips rather
            # than stacking a constant-width sheet on the dark backing.
            a=pi*u
            width=.188+.066*sin(a)**.66
            arc=.049*sin(a*4-.2)+.012*cos(6*a+i*.64)
            arc-=.027*exp(-((u-.21)/.113)**2)
            f=.043+.315*i+arc+v*width-.055*(1-v)*sin(a)**4*(1 if not i else 0)
            return shell(u,f,.38+.25*sin(pi*v)**.66)
        strip('Pauldron • tiger stripe %d'%(i+1),plate,44,7,metal,.26,reverse=True)
        for v in (0,1):
            edge('Pauldron • rolled bevel',lambda u:plate(u,v),lip,.077,42)
        edge('Pauldron • lacquer glint',lambda u:plate(u,.14),thread,.034,42)
        p=return_band((.155+.306*i)/.887,.5)
        oval('Pauldron • peened boss',p,(.365,.316,.365),lip,12,6)
        for u in (.922,):
            p=plate(u,.5)
            oval('Pauldron • inset rivet',p,(.395,.33,.395),lip,12,6)
    for ob in set(bpy.data.objects)-before:
        for c in list(ob.users_collection):
            c.objects.unlink(ob)
        col.objects.link(ob)


def refine():
    shoulder()
    for ob in list(bpy.context.scene.objects):
        # Gather just the upper sleeve cap under the armour. Coordinates
        # are evaluated in world space so the wrist and hand never move.
        if ob.name.startswith(('Sleeve • gathered.R','Sleeve • outer seam.R')):
            world=ob.matrix_world
            inv=world.inverted()
            for v in ob.data.vertices:
                p=world@v.co
                t=max(0.,min(1.,(p.z-127.)/9.))
                t=t*t*(3.-2.*t)
                p.x+=t*min(1.65,max(0.,(-p.x-15)*.24))
                p.z-=t*1.13
                v.co=inv@p
            ob.data.update()
        cape=ob.name.startswith(('Mantle • torn fall','Mantle • weathered hem',
                                 'Mantle • selvedge','Mantle • loose yarn'))
        rib=ob.name.startswith(('Tiger rib','Bronze glint','Inlaid shadow'))
        glove=ob.name.startswith(('Glove • piping','Glove • pad','Glove • chevrons'))
        if not (cape or rib or glove):
            continue
        def shape(p):
            x,y,z=p
            if cape:
                free=min(1.,max(0.,(132-z)/84))
                # Relax added ripples only at the two re-entrant tears.
                tip=exp(-((x-28)/9)**4-((z-51)/14)**4)
                notch=exp(-((x-20)/8)**4-((z-81)/13)**4)
                k=.16+.84*(1-tip)*(1-.78*notch)
                x+=free*(4.7+k*2.53*sin((z-40)*.076+x*.03))
                y+=free*(7.2+k*2.2*cos(x*.26+.052*z))
                z+=free*k*(2.08*sin(x*.36)+.9*cos(x*.67))
            elif rib:
                # Vary the slope across the flank. Flatten into the fitting
                # at the right end of the ribs, preserving the clasp.
                z+=1.36*exp(-((x+8.4)/5.8)**2)*min(1.,max(0.,-y/6.))
            elif glove:
                # Draw the inset insignia above the grain of the kid leather.
                y-=.035 if 'chevron' not in ob.name else .075
            return Vector((x,y,z))
        if ob.type=='MESH':
            for vert in ob.data.vertices:
                vert.co=shape(vert.co)
            ob.data.update()
        elif ob.type=='CURVE':
            for spline in ob.data.splines:
                for pt in spline.bezier_points:
                    pt.co=shape(pt.co)
