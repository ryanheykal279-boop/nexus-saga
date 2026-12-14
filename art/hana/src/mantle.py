"""Draped mantle, brass hardware and tiger-lamellar shoulder. Hana faces -Y."""
from math import cos, sin, pi, exp, tau
from random import Random
from mathutils import Vector
from kit import mat, mesh, path, oval, PURPLE, GOLD, BRONZE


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
        nick = rng.random() ** 5 * 5 + rng.random()*1.3
        tatters.append(nick if i%2 else -nick*.48)
    if masked:
        widths = [(.10,.91),(.02,.81)]
        hems = [[(0,91),(0,83),(0,53),(0,57),(0,39),(0,61)],
                [(0,79),(0,94),(0,90),(0,79),(0,63)]]
    else:
        widths = [(-1,1),(-.07,.94)]
        hems = [[(0,68),(0,86),(0,107),(0,114),(0,87),(0,55),(0,41),(0,60)],
                [(0,71),(0,83),(0,94),(0,88),(0,76),(0,59)]]
    # Adjacent or corner-touching cutouts give the lining a pinched, shared
    # edge. Keep a strip of unbroken cloth between each slit and its neighbours.
    holes = set()
    for _ in range(23):
        col, row = rng.randrange(3,N-2), rng.randrange(M-4,M)
        if all(max(abs(col-i),abs(row-j)) > 1 for i,j in holes):
            holes.add((col,row))
    def cut(i,j):
        return (i,j) in holes
    def cloth(u,v):
        l,r = widths[layer]
        h = interp(hems[layer],u).y + tatters[round(u*N)] * v**2
        s = l*(1-u)+r*u
        x0 = 10 + 10*s if masked else 16*s
        x1 = s*(35 if masked else 31)
        z = (137.5 - 4*s*s)*(1-v) + v*h
        fall = (138-z)/94
        billow = 1-exp(-fall*3.4)
        x = x0*(1-billow) + x1*billow + 1.55*sin(6*fall+5*s)*fall
        # Match the folds in world coordinates so different cut lengths
        # follow each other. Drape hangs close under the collapsed hood.
        depth = 9.3 + 12.7*fall + 4.4*sin(pi*fall) - .0038*x*x + 2.0*layer
        phase = (x - (14 if masked else 0))/(1+.87*fall)*.97 + .47*sin(8*fall)
        y = depth + (1.03+.85*fall)*(sin(phase)+.36*cos(phase*2.1))
        y += .38*cos(phase*.47-6*fall) + .24*sin(phase*2.4+8*fall+layer)
        return Vector((x, y, z))
    strip('Mantle • torn fall',cloth,N,M,plum if layer else violet,.04,cut=cut)
    # Subdivide the sharpest turn so the hem does not double back on itself.
    hem = [cloth(i/N,1) for i in range(N+1)]
    path('Mantle • weathered hem',hem,worn,.071,resolution=2 if not masked and layer==0 else 1)
    for sign in (0,1):
        edge('Mantle • selvedge',lambda v: cloth(sign,v),worn,.075)
    for i in range(18):
        p = rng.choice(hem)
        path('Mantle • loose yarn', [p, p+Vector((.16,0,-.77)),
                                     p+Vector((rng.uniform(-1,1),.3,-rng.uniform(1.4,3.5)))],
             worn,.058,[1,.85,.12])


def drape(rows, material, name, depth, scallop=0, ridge=1):
    """Interpolate over warp and weft. Depth points away from the body."""
    def cloth(u,v):
        p = interp([interp(row, u) for row in rows],v)
        r = sin(pi*v)
        # Fade micro-folds near the compressed anchors, where the gap
        # between upper and lower edge falls below the pleat depth.
        if name in ('Shawl • lower','Shawl • middle','Shawl • neck','Shawl • diagonal tail'):
            r *= min(1,(1-u)*1.95)**1.7
        if name.startswith('Battle'):
            r *= min(1,(1-u)*6)
        # Ridged fold with graduated offset from its underside. An
        # off-centre peak gives the shawl a turned, folded edge.
        bunch = .34*sin(17*u+3*v) + .15*cos(30*u-4*v)
        p.y += depth * r * ((1.4+.65*sin(5*u+v)) * ridge + bunch)
        p.y += depth * (.51*sin(2*pi*v+.59*u)+.35*sin(3*pi*v-u)) * r
        p.z += .42*sin(pi*2*v+4*u) * r
        p.z += .35*sin(11*u + 3*v) * r
        p.z += scallop * v**7 * (.28*sin(65*u)+.6*cos(35*u)+.32*sin(157*u))
        # Ease the wrap around the curved outer sleeve, with a little extra
        # loft for the top fold. Taper smoothly above the shoulder.
        if depth < 0 and abs(p.x) > 11 and abs(p.y) < 9 and name != 'Shawl • diagonal tail':
            axis = 26 - .36*(p.z-111)
            allowance = 7.35 + .48*v
            if p.z > 135:
                crown = (2.21 if p.x>0 else 1.05)*exp(-((abs(p.x)-17.0)/6.6)**2-(p.y/6.6)**2)
                p.z += crown * min(1,(p.z-135)/3)
            norm2 = ((p.z-134)/7.0)**2 if p.z > 134 else 0
            extent = max(0,1 - (p.y/allowance)**2 - norm2)**.5
            clearance = axis + extent*allowance
            weight = min(1,extent*4)*min(1,(abs(p.x)-11)/4)
            p.x += (1 if p.x>0 else -1) * weight * max(0,clearance-abs(p.x))
        if name.startswith('Shawl') and p.y < -7:
            # Narrow darts radiate from the ring. The progressively broader
            # troughs lose tension as the cloth wraps the arm.
            reach = abs(p.x-9)
            freq = (p.z-133)*38/(reach+7)
            pull = min(1,(-p.y-7)/4)*min(1,reach/9)
            p.y += .64*pull*(sin(freq+.5)-.31*cos(freq*1.7)) * (.52+.48*r)
            p.z += .17*pull*cos(freq+.1)*r
            if name == 'Shawl • neck':
                p.y -= 1.75*min(1,reach/9)*exp(-((p.x+18)/6)**2)*sin(pi*v*.58)
        if name == 'Shawl • neck':
            p.z += .82*exp(-((p.x+17)/6)**2)
            p.x -= 1.04*exp(-((p.x+19)/4)**2-(p.y/6)**2)
        return p
    # Ease tension at the pinched armpit and clasp. Relax along the weft
    # and preserve the dart endpoints. The hem binding follows the same grid.
    pts = [[cloth(i/42,j/10) for j in range(11)] for i in range(43)]
    zones = {
        'Shawl • lower': [(16,1,3,2), (37,8,3,2)],
        'Shawl • middle': [(10,1,4,3), (37,8,3,2)],
        'Battle mantle • gathered pleat': [(10,9,3,2)],
    }
    for _ in range(3):
        prior = [row[:] for row in pts]
        for a,b,s,t in zones.get(name, []):
            for i in range(a-s,a+s+1):
                for j in range(max(0,b-t),min(10,b+t)+1):
                    avg = (prior[i-1][j]+prior[i+1][j])*.5
                    amount = .77*exp(-((i-a)/s)**2-((j-b)/t)**2)
                    pts[i][j] = prior[i][j].lerp(avg,amount)
    if name == 'Shawl • middle':
        prior = [row[:] for row in pts]
        for i in range(1,42):
            for j in range(1,10):
                avg = (prior[i][j-1]+prior[i][j+1])*.5
                amount = .8*max(exp(-((i-a)/s)**2-((j-b)/t)**2) for a,b,s,t in zones[name])
                pts[i][j] = prior[i][j].lerp(avg,amount)

    def tailored(u,v):
        return pts[round(42*u)][round(10*v)]
    strip(name,tailored,42,10,material,.058,reverse=depth>0)
    path('Fold • piping',[row[-1] for row in pts],worn,.081,resolution=1)


def shawl():
    for i in range(3):
        # Nested folds form the collapsed hood. The inner fall is short and plump.
        w = 22-i*2.3
        d = 17.9+i*1.4
        c = 108+i*8.25
        top = [(-w,1,136),(-13,7,140),(-6,8,141),(0,8,140),(6,8,141),(13,7,139),(w,2,135)]
        hem = [(-w-3,4,126+i*4),(-16,d-3,120+i*6),(-7,d+1,c+5),
               (.4+i,d+2,c),(7,d+1,c+3),(16,d-3,121+i*5),(w+3,4,126+i*4)]
        mid = [tuple((Vector(x)+Vector(y))/2 + Vector((0,3.5+i,0))) for x,y in zip(top,hem)]
        drape([top,mid,hem],(plum,violet,grape)[i],'Cowl • trailing fold',1,.6)
    # Broad wrap at hero right, gathered under the clasp on her left.
    drape([
        [(-18,9,132),(-21,1,136),(-16,-7,134),(-6,-12,135),(4,-12,133),(9,-12,133)],
        [(-22,8,124),(-25,-2,127),(-18,-9,124),(-10,-14,123),(1,-15,128),(9,-14,132)],
        [(-27,7,117),(-29,-4,115),(-19,-11,116),(-9,-15,118),(1,-15,124),(9,-14,131)]
        ],plum,'Shawl • lower',-1,1.2)
    drape([
        [(-17,9,137),(-20,1,138),(-16,-7,136),(-8,-9,137),(1,-12,136),(10,-13,134)],
        [(-21,9,134),(-23,0,135),(-18,-9,132),(-10,-13,130),(1,-15,131),(10,-14,133)],
        [(-24,8,125),(-27,-1,124),(-21,-11,124),(-10,-16,125),(1,-16,129),(10,-15,132)]
        ],violet,'Shawl • middle',-1,.64)
    drape([
        [(-11,9,141),(-14,1,141),(-12,-6,142),(-7,-10,139),(-1,-11,136),(10,-13,134)],
        [(-18,8,139),(-18,0,141),(-14,-8,139.5),(-8,-12,136),(0,-13,134),(10,-15,133)],
        [(-22,8,134),(-24,-3,134),(-19,-11,132),(-9,-15,130),(0,-16,131),(10,-16,132)]
        ],grape,'Shawl • neck',-1,.25)
    for i in range(3):
        drape([
            [(7,-12,135),(8,-9,138),(10,-6,140),(10,1,141),(11,10,138)],
            [(9,-14-.62*i,133),(14,-11-.72*i,131+i*2.2),(19,-9-.76*i,129+i*4),(25-i,0,130+i*4),(19,9,132+i*3)],
            [(8,-15-.7*i,130+i),(13,-14-.7*i,124+i*4),(22,-10-.7*i,118+i*6),(29-i*2,0,118+i*6),(22,8,120+i*5)]
        ],(plum,violet,grape)[i], 'Shawl • gathered pleat',-1,.74)
    drape([
        [(-26,-8.5,117),(-14,-14,119),(-5,-16.5,125),(4,-17,130),(9,-16,133)],
        [(-23,-9,114),(-12,-13,116),(-2,-15.5,123),(5,-17,129),(9,-16,131.5)],
        [(-20,-6,110),(-10,-11,113),(1,-14.8,119),(6,-15,127),(10,-16,131)]
    ],violet,'Shawl • diagonal tail',-1,.82)
    clasp()


def clasp():
    center = Vector((9,-17.2,133))
    def face(a,r,offset):
        return center + Vector((r*cos(a),offset+.19*r*cos(a)+.21*r*sin(a),r*sin(a)-.56*max(0,r-4.6)**2))
    # Closed, chamfered sections with recessed dark channels between them.
    profile = [(.79,-.57),(.58,-.76),(-.55,-.76),(-.79,-.56),
               (-.79,.51),(-.56,.76),(.55,.76),(.79,.54)]
    for i in range(12):
        verts, polys = [], []
        for j,(u,k) in enumerate([(0,.89),(.085,1),(.5,1),(.915,1),(1,.89)]):
            a = tau*(i+.94*u)/12
            verts.extend(face(a,3.45+r*k,d*k) for r,d in profile)
            if j:
                for n in range(8):
                    x = (j-1)*8 + n
                    y = (j-1)*8 + (n+1)%8
                    polys.append((x,y,y+8,x+8))
        polys.extend([tuple(reversed(range(8))),tuple(range(32,40))])
        ob = mesh('Brooch • chased bronze',verts,[f[::-1] for f in polys],[brass,glint,blackened],smooth=False)
        for poly in ob.data.polygons:
            if poly.index >= 32:
                poly.material_index = 2
            elif poly.index%8 in (0,2):
                poly.material_index = 1
    for j in [0,1]:
        def loop(u,v):
            return face((.47+j*.74)+(u-.5)*.45,2.22+4.7*v,
                        -.95 + 6.24*v**3 + 1.98*(1-v)**18 + j*v**4)
        strip('Brooch • leather loop',loop,4,10,leather,.22)
        oval('Brooch • pin',loop(.5,.54)-Vector((0,.27,0)),(.39,.27,.39),glint,10,6)


def battle_cape():
    for i in range(3):
        drape([
            [(8,-8,138),(10,-6,139),(12,0,140),(12,8,138),(9,11,136)],
            [(12,-10,135),(18,-8-.63*i,133+i*2.6),(25-i,0,132+i*3),(20,10,133+i*3),(13,12,135)],
            [(13,-10-.72*i,133),(23,-9-.65*i,122+i*5),(29-2*i,0,120+i*6),(22,11,121+i*5.3),(11,14,126+i*4.5)]
        ],(plum,violet,grape)[i], 'Battle mantle • gathered pleat',-1,.9)
    # The shoulder fastening gathers the upper edges of the torn cloth.
    def anchor(u,v):
        return (9+4*u+3*v, 13.7-.4*u-v*2, 131.9+1.1*u+5.4*v)
    strip('Mantle • rear tab',anchor,3,4,leather,.28,reverse=True)
    oval('Mantle • rear rivet',Vector(anchor(.5,.4))+Vector((0,.3,0)),(.7,.36,.7),brass,10,6)
    for j in [0,1]:
        def strap(u,v):
            return Vector((10.5+3*j+2.7*u+1.4*v,-13.8+v*5.8+j*.19,133.7+5.5*v-u*1.2))
        strip('Mantle • leather tab',strap,3,4,leather,.3)
        oval('Mantle • bronze rivet',strap(.5,.25)-Vector((0,.28,0)),(.45,.25,.45),glint,12,8)


def pauldron():
    # Lamellae sweep from the chest over the outer deltoid towards the back.
    def shell(u,v,lift=0):
        a = (u-.5)*pi*.97
        t = v * 1.31 + .12
        w = 12.7 + 1.4*sin(t)
        x = -13.7 - (w+lift)*sin(t) * cos(a*.93) - v*2.6
        y = (9.4+lift+1.0*v) * sin(a)
        z = 127.8 + (14.8+lift)*cos(t) - 6.5*(1-cos(a*.93))*(.38+v*.1) - 9.4*v*cos(a)
        z += 2.6*cos(a)*sin(pi*min(v*1.46,1)) + 1.25*sin(2*a)
        x -= 1.02*exp(-4*a*a)*sin(pi*v)
        z += 1.06*sin(3*a+.2)*sin(pi*v)
        # Sweep the neck return down into the shoulder instead of leaving
        # the upper lamella standing on a vertical cut at its inside edge.
        reach = max(0,1-v/.54)**2
        x += 2.3*reach
        z -= (1.43+.26*cos(a))*reach
        y *= 1-.15*reach
        return Vector((x,y,z))
    def padding(u, v):
        base = shell(u,.073,-.03)
        rear = sin((u-.5)*pi*.97)
        tab = Vector((-6.23-1.2*abs(rear),5.8*rear,139.65-4.3*rear**2))
        return base.lerp(tab,v) + Vector((0,0, .32*sin(pi*v)))
    strip('Pauldron • inner binding',padding,28,5,blackened,.27)
    edge('Pauldron • collar binding',lambda u:padding(u,.62),leather,.11)
    strip('Pauldron • articulated underlay',shell,40,16,blackened,.24,reverse=True)
    for i in range(3):
        def plate(u,v):
            a = pi*u
            gap = .144 + .121*sin(a)**.62
            flow = -.041*cos(4*a)+.048*sin(5*a)+.037*sin(2*a)
            offset = .060+i*.311 + flow + .017*i*cos(2*a)
            return shell(u,offset+v*gap, .46 + .32*sin(pi*v)**.72)
        strip('Pauldron • tiger stripe %d'%(i+1),plate,44,7,copper,.27,reverse=True)
        for v in [0,1]:
            edge('Pauldron • rolled bevel',lambda u: plate(u,v),brass,.109,38)
        edge('Pauldron • lacquer glint',lambda u:plate(u,.21),glint,.046,38)
        for u in [.18,.82]:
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
    # The shawl anchors against the standing collar beneath the leather
    # tabs. A common backing bridges the inner fold to the tunic.
    drape([
        [(6,-8,135),(7,-2,140),(8,3,141),(9,7,140),(9,10,138)],
        [(8,-10,136),(11,-6,139),(13,1,141),(14,8,140),(13,11,137)],
        [(9,-12,133),(12,-10,135),(18,-2,140),(19,7,137),(16,11,134)]
    ],violet,'Mantle • clasp backing',-1,.08,.35)
    if masked:
        battle_cape()
        pauldron()
    else:
        shawl()
