"""Hana — cut, wrap and fasten the field tunic, brigandine and tool webbing.

The same tailoring block is used for both costumes. Angular coordinates run
from the centre front, increasing towards the wearer's left. All lengths in cm.
"""
from math import cos, sin, pi, tau, exp
from mathutils import Vector
from kit import mesh, path, mat, oval, INK, BRONZE, GOLD, LEATHER

# (elevation, half width, front depth, back depth). These are the outer
# dimensions of the underlayer, including room for the full breeches.
BLOCK = [
    (52, 20.5, 11.0, 11.4), (68, 19.5, 11.3, 11.7),
    (78, 18.6, 11.5, 12.6), (87, 17.6, 11.5, 13.1),
    (92, 16.3, 11, 12.5), (98, 13.9, 10, 10.7),
    (103, 12.7, 9.45, 9.9), (109, 13, 10, 9.45),
    (114, 14.25, 10.7, 9.3), (119, 15.65, 12.4, 9.5),
    (122, 16, 13.2, 9.8), (125, 16.25, 12.95, 9.8),
    (130, 16, 11.35, 9.1), (134, 18.4, 9.35, 8.45),
    (136, 18, 8.25, 7.8), (138, 13.5, 7.45, 7.3),
    (140, 6.5, 5.5, 6.2), (146, 7.6, 6.5, 7.3),
]


def mix(x, y, t):
    return x + t * (y-x)


def clamp(x):
    return max(0, min(1, x))


def body(a, z, lift=0):
    for p, q in zip(BLOCK, BLOCK[1:]):
        if z <= q[0]:
            break
    t = clamp((z - p[0]) / (q[0] - p[0]))
    rx, fore, rear = [mix(p[i], q[i], t) for i in (1, 2, 3)]
    # Ease into a squarer profile where the skirts fan over the thighs.
    depth = (fore if cos(a) >= 0 else rear) * (1 + 0.61 * clamp((100-z)/25) * sin(a)**2)
    return Vector(((rx+lift)*sin(a), -(depth+lift)*cos(a), z))


def panel(name, surface, material, nx=22, ny=10, closed=False, thickness=0):
    width = nx if closed else nx+1
    verts = [surface(i/nx, j/ny) for j in range(ny+1) for i in range(width)]
    quads = []
    for j in range(ny):
        for i in range(nx):
            p, q = j*width+i, j*width+(i+1)%width
            quads.append((p, q, q+width, p+width))
    return mesh(name, verts, quads, material, solid=thickness)


def piping(name, fn, material, width, n=10, cyclic=False):
    pts = [fn(i/n) for i in range(n if cyclic else n+1)]
    path(name, pts, material, width, cyclic=cyclic, resolution=1)


def stud(loc, size=.29):
    oval("Peened rivet", loc, (size, size, size), brass, seg=8, rings=4)


def stitch(name, seams, material=None, radius=.052):
    """One mesh of short three-sided stitches, following the cut of the leather."""
    verts, faces = [], []
    for curve, count in seams:
        for i in range(count):
            p, q = (curve((i+k)/count) for k in (.17,.82))
            axis = (q-p).normalized()
            tangent = axis.orthogonal().normalized()
            normal = axis.cross(tangent)
            start = len(verts)
            for end in (p,q):
                for a in (0,tau/3,2*tau/3):
                    verts.append(end + radius*(cos(a)*tangent + sin(a)*normal))
            for k in range(3):
                a, b = start+k, start+(k+1)%3
                faces.append((a,b,b+3,a+3))
    mesh(name,verts,faces,material or seam)


def undercoat(masked):
    def shell(u, v):
        a = u*tau
        neck = 140 - 5.8*max(cos(a),0)**13
        z = mix(87.5 + sin(3*a), neck, v)
        ease = (0.25 + sin(3*a+.32*z)*0.17 + sin(8*a-.45*z)*0.11)
        pinch = exp(-((z-105)/9)**2) * (0.26*sin(11*a-.5*z)+0.26*sin(.8*z+5*a))
        tail = clamp((104-z)/15)
        gathers = tail * (.26*sin(11*a+.1*z) + .16*sin(18*a-.26*z))
        # Folds radiate from the top of the belt and move toward the armhole.
        pull = (sin(13*a-.53*z) + .46*sin(21*a-.84*z+.4))
        ease += (.1 if masked else .42) * exp(-((z-109)/8)**2)*pull
        return body(a, z, ease+pinch+gathers)
    panel("Tunic · fitted wool", shell, coal if masked else ash, 56, 30, True)
    piping("Turned hem",lambda t:shell(t,0),seam,.079,48,True)
    for sign in (-1,1):
        for offset in [.273,.398]:
            def side_seam(t):
                return shell(.5+sign*(.5-offset-.026*sin(pi*t)),t)
            piping("Flat fell seam",side_seam,inkcloth,.084,20)

    def stand(u, v):
        a = mix(0.04 + .85*v, tau - .04 - .85*v, u)
        z0 = 139 - 5.8*max(cos(a),0)**13
        z = mix(z0, 144.8+1.2*cos(a), v)
        flare = 0.48 + 1.8*v*v + 0.7*max(cos(a),0)
        return body(a, z, flare)
    panel("Stand collar", stand, coal, 28, 6, thickness=.44)
    piping("Collar welt", lambda t:stand(t,1), seam, .13, 26)
    for i in (0,1):
        piping("Collar welt", lambda t:stand(i,t), seam, .105)
        stud(stand(.97*i+.015,.76), .23)
    if masked:
        def gorget(u,v):
            a = u*tau
            z = 133 + v*(12+1.4*sin(2*a))
            return body(a,z, .84 + .36*sin(15*v+2*a))
        panel("Wrapped throat", gorget, inkcloth, 32,12,True)
    else:
        for s in (-1,1):
            def yoke(u,v):
                a = s*mix(1.39, .01, v) + .22*(u-.5)
                z = mix(99,134.2,v)+s*1.7*(u-.5)
                return body(a,z,1.16-.57*v+.18*sin(pi*u))
            panel("Bias-cut lapel",yoke,coal,3,18,thickness=.59)
            piping("Lapel seam",lambda t:yoke(.1,t),seam,.065,18)


def skirts(masked):
    # (leading and trailing edge angles at hem, hem elevations, angles
    # at waist, overlap priority, cloth). The two sides have different cuts.
    def cut(name, a, b, z1, z2, left, right, layer, fabric, top=102):
        def flap(u,v):
            fall = 1-v
            az = mix(mix(a,b,u), mix(left,right,u), v**.84)
            z = mix(mix(z1,z2,u), top, v)
            az += fall*.045*sin(5*u+v*4)
            crease = .57*sin(11*u+3*v+a)+.36*sin(21*u-3*v)
            # Two distinct pressed pleats, each narrowing toward the belt.
            for channel in (.16+.28*v,.84-.19*v):
                d = (u-channel)/(.056+.036*fall)
                crease += .74*exp(-d*d)-.62*exp(-((d-.96)/.76)**2)
            lift = .45+layer + (fall**.8)*(1.1+crease+.35*sin(5*u+2*v))
            if top > 105:
                lift = .45+layer + (fall**.8)*(.82+.55*crease)
                lift *= 1 - clamp((v-.52)/.48)
            else:
                lift += .18*sin(7*v+u*3)
                # Skirts turn inward below the hips, following the narrower thigh.
                lift -= clamp((88-z)/15) * (.45+.85*sin(az)**2)
                # Tuck the cloth into the waist facing, including its rolled edge.
                lift *= 1-.69*clamp((z-(88 if masked else 96))/(13 if masked else 6))
            return body(az,z,lift)
        panel(name,flap,fabric,20,12,thickness=.16)
        piping("Pressed edge",lambda t:flap(t,0), inkcloth,.104,20)
        piping("Folded hem",lambda t:flap(0,t), inkcloth,.095,12)
        piping("Panel edge",lambda t:flap(1,t),inkcloth,.099,12)
        stitch("Topstitch", [(lambda t:flap(t,.036),26)])
        if top > 105:
            for x in (.044,.956):
                stud(flap(x,.068),.31)

    cut("Lower left wrap",-.99,-.15,61,75,-.98,.41,.15,coal)
    cut("Lower right wrap",.28,1.1,65,76,-.06,1.26,.24,ash)
    cut("Tunic · crossing bias", -1.068,-.02,69,83,-1.1,.42,.8,ash)
    cut("Tunic · inner pleat", .08,.4,69,79,-.24,.36,1.41,coal)
    if masked:
        cut("Reinforced skirt", -.03,2.46,86,90,-.18,2.48,1.27,coal,111)
        cut("Reinforced skirt", -2.58,.29,90,100,-2.41,.36,1.34,ash,107)
    else:
        cut("Wrap · top fold", -.94,.12,80,91,-.81,.29,1.12,ash)


def harness():
    # Shoulder baldric runs over the rib cage on the bias and crosses the back.
    def band(u,v):
        a = mix(-1.66,1.14,u)
        z = 113.2 + u*22.5 + 3.4*sin(pi*u) + (v-.5)*6.6
        return body(a,z,1.02+.23*sin(v*pi)+.38*clamp((z-129)/4))
    panel("Diagonal leather baldric", band, suede, 32,6,thickness=.65)
    for side in (0,1):
        piping("Bound edge",lambda t:band(t,side),inkcloth,.125,26)
        piping("Bronze piping",lambda t:band(t,.04+.92*side), brass,.06,28)
        stitch("Baldric stitching",[(lambda t:band(t,.104+.792*side),52)])
    for t in (.18,.78,.9):
        stud(band(t,.16),.24)
        stud(band(t,.84),.24)
    def dorsal(u,v):
        a = mix(1.14, tau-1.66, u)
        return body(a,135.7 - 22.5*u + (v-.5)*6.6, 1.1)
    panel("Baldric · back",dorsal,suede,24,3,thickness=.18)
    for edge in (0,1):
        piping("Harness welt",lambda t:dorsal(t,edge),seam,.1,18)

    for index in range(3):
        # Nested bronze ribs, narrowing into a riveted point on the right.
        def rib(u,v):
            a = mix(-3.36, .49-.11*index, u) - .47*clamp(1-3*u)**2
            sweep = max(0,(u-.54)/.46)
            z = 115.9 - index*4.23 + 1.38*sin(u*pi) - 8.36*sweep**1.96
            z -= 2.9*max(0,(.5-u)*2)
            w = 2.35 + .5*sin(pi*u) - 1.19*sweep**2
            # The front sweeps over the reinforced flaps. At the spine the
            # ribs sit directly against the back instead of standing proud.
            depth = .88 + clamp((109-z)/8)*2.02*clamp((u-.15)/.35) + .34*sin(v*pi)
            depth += .27*exp(-((u-.455)/.14)**2)
            depth -= .74*clamp((.12-u)/.12)
            return body(a,z+w*(v-.5),depth)
        # Lined bronze plates. The inner wall sits inside the tunic at the back.
        panel("Tiger rib %d" % (index+1),rib,copper,36,4,thickness=.29)
        piping("Bronze glint",lambda t:rib(t,.93),brass,.086,36)
        piping("Inlaid shadow",lambda t:rib(t,.04),deep,.14,36)
        for u in (.056,.53,.949):
            stud(rib(u,.5),.22)
    # Small diagonal locking strip caps the three ribs.
    def clasp(u,v):
        return body(.166 + .16*u + .286*v, 98.3 + 10.6*v + .91*u,
                    3.66-2.24*v**1.4+.11*sin(pi*u))
    panel("Tiger rib clasp",clasp,suede,3,9,thickness=.64)
    piping("Clasp edge",lambda t:clasp(1,t),brass,.08,10)
    for v in [.095,.86]:
        stud(clasp(.5,v))


def frame(a,z,depth,tilt=0):
    center = body(a,z,depth)
    right = Vector((cos(a),sin(a),0))
    front = Vector((sin(a),-cos(a),0))
    up = Vector((0,0,1))
    def local(x,y,h):
        return center + right*(x*cos(tilt)+h*sin(tilt)) + front*y + up*(h*cos(tilt)-x*sin(tilt))
    return local


def roundrect(fn,x0,h0,w,h,r,y):
    coords=[]
    for i in range(4):
        angle = (i+.5)*pi/2
        cx = x0 + (w/2-r)*(1 if cos(angle)>0 else -1)
        cz = h0 + (h/2-r)*(1 if sin(angle)>0 else -1)
        for k in range(4):
            t = (i+k/3)*pi/2
            coords.append(fn(cx+r*cos(t),y,cz+r*sin(t)))
    return coords


def pad(name,fn,material,w,h,r,y1,y2,x=0,z=0):
    verts, faces = [],[]
    for j,(y,m) in enumerate([(y1,.94),(mix(y1,y2,.16),1),(mix(y1,y2,.85),1),(y2,.94)]):
        verts.extend(roundrect(fn,x,z,w*m,h*m,r,y))
        if j:
            for k in range(16):
                p = (j-1)*16+k
                q = (j-1)*16 + (k+1)%16
                faces.append((p,q,q+16,p+16))
    faces.extend([tuple(reversed(range(16))),tuple(range(48,64))])
    obj = mesh(name,verts,faces,material)
    for poly in obj.data.polygons[-2:]:
        poly.use_smooth=False


def webbing():
    def belt(u,v):
        a = tau*u
        return body(a, 101 + .46*sin(a) + (v-.5)*4.7, 2.03+.15*sin(v*pi))
    panel("Utility belt",belt,leather,56,4,True,1.67)
    for side in (.08,.92):
        piping("Belt seam",lambda t:belt(t,side),deep,.072,44,True)
        stitch("Belt topstitch",[(lambda t:belt(t,.14+.72*(side>.5)),94)])
    for anchor in [-2.45,-1.5,-.67,.65,1.63,2.48]:
        def loop(u,v):
            a = anchor+.14*(u-.5)
            return body(a, 101+.46*sin(a)+(v-.5)*5.8, 2.44-.67*abs(2*v-1)**4)
        panel("Belt loop",loop,deep,4,8,thickness=.33)
        stud(loop(.5,.85),.24)
    for a in [-.48,-.33,.33,.48,.83]:
        oval("Belt hole",body(a,101+.46*sin(a),2.13),(.24,.24,.24), INK, seg=8,rings=4)
    buckle = frame(-.05,101,2.46)
    path("Buckle",roundrect(buckle,0,0,6,4.8,.65,.45),brass,.34,cyclic=True,resolution=1)
    path("Buckle pin",[buckle(2.94,.5,0),buckle(.3,.56,0),buckle(-1.4,.26,0)],brass,.19)
    pad("Belt tongue",buckle,leather,3.2,4.3,.35,-.6,.1,1.44)
    def mount(u,v):
        return body(-.89+.22*u+.02*v, 94+8*v, 2.54-.23*v)
    panel("Pouch · belt mount",mount,leather,4,8,thickness=.37)
    stud(mount(.5,.69))
    pocket = frame(-.87,90.25,2.33,-.16)
    pad("Utility pouch",pocket,deep,9.6,13.9,1.16,-1.6,3.5)
    pad("Bellows gusset",pocket,leather,9.3,13.55,.96,1.1,3.9)
    path("Saddle seam",roundrect(pocket,0,0,8.3,12.4,.92,3.94),seam,.072,cyclic=True,resolution=1)
    pad("Pouch lid",pocket,leather,9.82,5.42,.96,2.45,4.54,z=4.13)
    pad("Catch",pocket,deep,2.15,6.4,.5,3.86,5,z=.7)
    lid = roundrect(pocket,0,4.13,8.69,4.46,.68,4.56)
    path("Lid edge",lid,deep,.085,cyclic=True,resolution=1)
    stitch("Flap stitching",[(lambda t,z=z:pocket(7.64*(t-.5),4.59,z),12) for z in (2.22,6.01)],
           radius=.066)
    stitch("Gusset stitching",[(lambda t,x=x:pocket(x,3.98,-5.65+6.8*t),12) for x in (-3.78,3.78)])
    path("Pouch buckle",roundrect(pocket,0,.65,2.88,2.99,.27,5.21),brass,.2,cyclic=True,resolution=1)
    path("Pouch pin",[pocket(0,5.19,2.14),pocket(0,5.3,.46)],brass,.135,resolution=1)
    for x in [-3.8,3.8]:
        stud(pocket(x,4.66,2.42),.25)
    stud(pocket(0,5.15,-1.44),.22)
    hanger = frame(.75,96.3,2.48,-.09)
    pad("Tool ring loop",hanger,leather,2.7,6.3,.58,-2.1,.63,z=2.64)
    stud(hanger(0,.75,3.72),.3)
    piping("Tool ring",lambda t:hanger(2.13*cos(t*tau),.32,2.13*sin(t*tau)-1.38),steel,.46,18,True)
    def lanyard(u,v):
        a = .79 + .14*sin(pi*v) + .15*(u-.5) + .37*(1-v)
        return body(a, 76.5 + v*18.2 + u*2, 2.38+.35*sin(pi*v))
    panel("Hanging lanyard",lanyard,leather,3,12,thickness=.27)
    piping("Lanyard edging",lambda t:lanyard(.08,t),seam,.08)
    stud(lanyard(.5,.14),.26)


def build(masked):
    global ash,coal,inkcloth,brass,copper,suede,leather,deep,seam,steel
    ash = mat("Wool · ash", "51474F",rough=.87)
    coal = mat("Wool · coal", "3C3640",rough=.88)
    inkcloth = mat("Wool · inset","29232E")
    brass = mat("Gilded brass",GOLD,.65,.32)
    copper = mat("Burnished tiger bronze",BRONZE,.58,.36)
    suede = mat("Brigandine · graphite suede","53434A",.1,.67)
    leather = mat("Tanned leather",LEATHER,.08,.58)
    deep = mat("Leather edges","35242A",.05,.66)
    seam = mat("Saddle seam","966E5A")
    steel = mat("Aged metal · tool ring","BEAC93",.69,.38)
    undercoat(masked)
    skirts(masked)
    if masked:
        harness()
    else:
        webbing()
