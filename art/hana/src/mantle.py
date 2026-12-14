"""Draped mantle, brass hardware and tiger-lamellar shoulder. Hana faces -Y."""
import math
from math import cos, sin, pi, exp, tau
from random import Random
from mathutils import Vector
from kit import mat, mesh, path, oval, PURPLE, GOLD, BRONZE, INK


def strip(name, fn, nu, nv, material, solid=0, smooth=True, reverse=False, cut=None):
    points = [fn(i/nu, j/nv) for i in range(nu+1) for j in range(nv+1)]
    faces = []
    for i in range(nu):
        for j in range(nv):
            if cut and cut(i, j):
                continue
            k = i*(nv+1) + j
            f = (k, k+nv+1, k+nv+2, k+1)
            faces.append(f[::-1] if reverse else f)
    ob = mesh(name, points, faces, material, smooth=smooth, solid=solid)
    uv = ob.data.uv_layers.new(name='Weave')
    for loop in ob.data.loops:
        i,j = divmod(loop.vertex_index, nv+1)
        uv.data[loop.index].uv = (i/nu, j/nv)
    return ob


def edge(name, fn, color, radius=.07, count=27):
    return path(name, [fn(i/count) for i in range(count+1)], color, radius, resolution=2)


def interp(keys, t):
    index = min(int(t*(len(keys)-1)), len(keys)-2)
    frac = t*(len(keys)-1)-index
    a, b, c, d = [Vector(keys[max(0,min(len(keys)-1,index+i))]) for i in (-1,0,1,2)]
    return b + 0.5*frac*((c-a)+frac*((2*a-5*b+4*c-d)+frac*(3*b-3*c+d-a)))


def torn_panel(masked, layer):
    # Cut on the bias. Strain lines run from a narrow yoke to a much looser hem.
    rng = Random(45+layer)
    N, M = 72, 25
    tatters = []
    for i in range(N+1):
        nick = rng.random() ** 5 * 7 + rng.random()*1.5
        tatters.append(nick if i%2 else -nick*.48)
    if masked:
        widths = [(-.16,.98),(.27,1.0)]
        hems = [[(0,97),(0,91),(0,57),(0,50),(0,37),(0,62)],
                [(0,101),(0,98),(0,75),(0,81),(0,49)]]
    else:
        widths = [(-1,1),(-.42,1)]
        hems = [[(0,72),(0,61),(0,84),(0,101),(0,72),(0,52),(0,40),(0,62)],
                [(0,110),(0,99),(0,87),(0,63),(0,75),(0,55)]]
    holes = [(rng.randrange(3,N-2), rng.randrange(M-4,M)) for _ in range(14)]
    def cut(i,j):
        return (i,j) in holes
    def cloth(u,v):
        l,r = widths[layer]
        h = interp(hems[layer],u).y + tatters[round(u*N)] * v**12
        s = l*(1-u)+r*u
        x0 = 13 + 8*s if masked else 17*s
        x1 = s*(34 if masked else 32)
        x = x0*(1-v) + x1*v + 1.55*sin(6*v+7*u)*v
        z = (139.2 - 5*s*s)*(1-v) + v*h
        depth = 9.5+12*min(1, v*2)+4*v-6.3*abs(s)**2 + layer*2.2
        phase = 24*s+0.8*sin(v*4)+0.6*layer
        y = depth+(1.38+v)*(sin(phase*.62)+.38*cos(phase*1.4)) + 1.4*sin(v*7+s)
        return Vector((x, y, z))
    strip('Mantle • torn fall',cloth,N,M,plum if layer else violet,.12,cut=cut)
    edge('Mantle • weathered hem',lambda u: cloth(u,1),worn,.064,N)
    for sign in (0,1):
        edge('Mantle • selvedge',lambda v: cloth(sign,v),worn,.075)
    for i in range(18):
        u = rng.uniform(.005,.995)
        p = cloth(u,1)
        path('Mantle • loose yarn', [p, p+(0.27*Vector((1,0,-4))),
                                     p+Vector((rng.uniform(-1,1),.3,-rng.uniform(1.4,3.5)))],
             worn,.058,[1,.85,.12])


def drape(rows, material, name, depth, scallop=0, ridge=1):
    """Interpolate over warp and weft. Depth points away from the body."""
    def cloth(u,v):
        p = interp([interp(row, u) for row in rows],v)
        r = sin(pi*v)
        p.y += depth * r * (1.1+.8*sin(5*u+v)) * ridge
        p.z += .35*sin(11*u + 3*v) * r
        p.z += scallop * v**7 * (.28*sin(65*u)+.6*cos(35*u)+.32*sin(157*u))
        return p
    strip(name,cloth,42,8,material,.17,reverse=depth>0)
    edge('Fold • piping',lambda u: cloth(u,1),worn,.066,42)
    return cloth


def shawl():
    for i in range(3):
        # Nested folds form the collapsed hood. The inner fall is short and plump.
        w = 22-i*3.5
        d = 14.5+i*1.05
        c = 114+i*8.25
        top = [(-w,1,136),(-13,9,140),(-6,10,141),(3,11,140),(14,8,139),(w,2,135)]
        hem = [(-w-3,3,123+i*4),(-17,d-2,120+i*6),(-6,d+3,c+2),
               (3,d+4,c),(16,d,121+i*5),(w+3,5,126+i*4)]
        mid = [tuple((Vector(x)+Vector(y))/2 + Vector((0,1.4,1.9))) for x,y in zip(top,hem)]
        drape([top,mid,hem],(plum,violet,grape)[i],'Cowl • trailing fold',1,.6)
    # Broad wrap at hero right, gathered under the clasp on her left.
    drape([
        [(-18,9,132),(-21,1,139),(-16,-7,139),(-6,-12,135),(4,-12,133),(9,-12,133)],
        [(-22,8,124),(-24,-2,127),(-18,-9,124),(-10,-14,123),(1,-15,128),(9,-14,132)],
        [(-19,7,110),(-22,-4,110),(-17,-11,111),(-9,-15,115),(1,-15,122),(9,-14,131)]
        ],plum,'Shawl • lower',-1,1.2)
    drape([
        [(-17,9,137),(-20,1,140),(-16,-7,140),(-8,-9,137),(1,-12,136),(10,-13,134)],
        [(-21,9,134),(-23,0,135),(-18,-9,132),(-10,-13,130),(1,-15,131),(10,-14,133)],
        [(-24,8,122),(-26,-1,122),(-20,-9,121),(-10,-15,123),(1,-16,128),(10,-15,132)]
        ],violet,'Shawl • middle',-1,.64)
    drape([
        [(-11,9,141),(-14,1,142),(-12,-6,142),(-7,-10,139),(-1,-11,136),(10,-13,134)],
        [(-18,8,139),(-18,0,141),(-14,-8,139),(-8,-12,136),(0,-13,134),(10,-15,133)],
        [(-20,8,132),(-22,-3,133),(-17,-10,132),(-9,-14,130),(0,-15,131),(10,-16,132)]
        ],grape,'Shawl • neck',-1,.25)
    for i in range(3):
        drape([
            [(8,-13,135),(12,-10,138),(16,-7,140),(18,1,140),(14,10,138)],
            [(9,-15,133),(14,-12,131+i*2.2),(19,-10,129+i*4),(23,0,130+i*4),(19,9,132+i*3)],
            [(8,-15,130),(13,-14,124+i*4),(22,-8,118+i*6),(26-i,0,118+i*6),(20,8,120+i*5)]
        ],(plum,violet,grape)[i], 'Shawl • gathered pleat',-1,.74)
    drape([
        [(-19,-8,111),(-12,-13,119),(-5,-16,125),(4,-17,130),(9,-16,132)],
        [(-16,-10,106),(-11,-14,116),(-2,-17,123),(5,-17,129),(9,-16,132)],
        [(-12,-10,102),(-9,-13,111),(1,-16,119),(6,-16,127),(10,-16,131)]
    ],violet,'Shawl • diagonal tail',-1,.82)
    clasp()


def clasp():
    center = Vector((9,-17.5,133))
    def face(a,r,offset):
        return center + Vector((r*cos(a),offset+.19*r*cos(a),r*sin(a)))
    for i in range(12):
        def segment(u,v):
            a = tau*(i+.98*u)/12
            b = tau*v
            return face(a,3.45+.81*cos(b),-.72*sin(b))
        strip('Brooch • chased bronze',segment,5,10,brass if i%3 else glint)
    for j in [0,1]:
        def loop(u,v):
            return face((0.49+j*.67)+(u-.5)*.46, 2.3+3.9*v, -1.1+.65*(v-.3)**2)
        strip('Brooch • leather loop',loop,5,4,leather,.22)
        oval('Brooch • pin',loop(.5,.82)-Vector((0,.3,0)),(.25,.16,.25),glint,10,6)


def battle_cape():
    for i in range(3):
        drape([
            [(9,-9,139),(14,-7,141),(16,0,141),(14,10,138),(9,11,136)],
            [(12,-10,135),(18,-8,133+i*2.6),(23,0,132+i*3),(20,9,133+i*3),(13,12,135)],
            [(13,-10,133),(22,-8,122+i*5),(26,0,120+i*6),(19,10,121+i*5.3),(11,14,126+i*5)]
        ],(plum,violet,grape)[i], 'Battle mantle • gathered pleat',-1,.9)
    for j in [0,1]:
        def strap(u,v):
            return Vector((10.5+3*j+2.7*u+1.4*v,-10.9+v*3+j*.42,135.5+5*v-u*1.2))
        strip('Mantle • leather tab',strap,3,4,leather,.3)
        oval('Mantle • bronze rivet',strap(.5,.25)-Vector((0,.28,0)),(.45,.25,.45),glint,12,8)


def pauldron():
    # Lamellae sweep from the chest over the outer deltoid towards the back.
    def shell(u,v,lift=0):
        a = (u-.5)*pi*1.43
        t = v * 1.31 + .12
        w = 12.7 + 1.4*sin(t)
        x = -13.7 - (w+lift)*sin(t) * cos(a*.89) - v*2.6
        y = (9.4+lift+1.0*v) * sin(a)
        z = 128.5 + (14.8+lift)*cos(t) - 6.5*(1-cos(a*.89))*(.38+v*.1) - 5.4*v*cos(a)
        return Vector((x,y,z))
    strip('Pauldron • articulated underlay',shell,40,16,blackened,.44,reverse=True)
    for i in range(3):
        def plate(u,v):
            a = pi*u
            gap = .144 + .108*sin(a)**.62
            flow = -.038*cos(4*a)+.035*sin(5*a)
            offset = .025+i*.342 + flow + .025*i*cos(2*a)
            return shell(u,offset+v*gap, .31 + .63*sin(pi*v)**.72)
        strip('Pauldron • tiger stripe %d'%(i+1),plate,44,7,copper,.27,reverse=True)
        for v in [0,1]:
            edge('Pauldron • rolled bevel',lambda u: plate(u,v),brass,.109,38)
        edge('Pauldron • lacquer glint',lambda u:plate(u,.21),glint,.046,38)
        for u in [.105,.895]:
            oval('Pauldron • inset rivet',plate(u,.52),(.49,.49,.49),brass,12,6)


def build(masked):
    global plum,violet,grape,brass,copper,glint,worn,leather,blackened
    plum = mat('Mantle • deep plum','402A49')
    violet = mat('Mantle • aged violet',PURPLE)
    grape = mat('Mantle • damson','5D4364')
    worn = mat('Hem • worn binding','967072')
    brass = mat('Brooch • antique brass','C08B56',.71,.38)
    copper = mat('Pauldron • burnished bronze',BRONZE,.68,.38)
    glint = mat('Trim • warm gilt',GOLD,.58,.32)
    leather = mat('Anchor • leather','442F37')
    blackened = mat('Armor • blued iron','302738',.28,.45)
    for layer in range(2):
        torn_panel(masked,layer)
    if masked:
        battle_cape()
        pauldron()
    else:
        shawl()
