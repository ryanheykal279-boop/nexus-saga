"""Hana, mechanic. Curved lock volumes and broken, tapered highlights.

Coordinates in cm. Strokes are arranged relative to the forehead part and
the nape. The open ends and asymmetric flyaways are intentional.
"""
from math import atan2, cos, sin, pi, tau, sqrt
from mathutils import Vector
import kit


CROWN = Vector((0, 0.8, 158))
KNOT = Vector((0, 10, 151.6))
NAVY = "17121F"
INK = "100C17"
BASE = "271D31"
MID = "32253D"
LIGHT = "45324F"
GLOSS = "664A70"
GLINT = "8A688C"


def spline(points, t):
    """Endpoint-preserving Catmull-Rom for a position and lock width."""
    u = t * (len(points) - 1)
    i = min(int(u), len(points) - 2)
    u -= i
    a, b = points[max(i - 1, 0)], points[i]
    c, d = points[i + 1], points[min(i + 2, len(points) - 1)]
    return b + 0.5 * u * (c - a + u * (2*a - 5*b + 4*c - d + u * (3*(b-c) + d-a)))


class Surface:
    def __init__(self):
        self.points = []
        self.faces = []
        self.colors = []

    def grid(self, rows, color, close=False, caps=False):
        start = len(self.points)
        n = len(rows[0])
        for row in rows:
            self.points.extend(row)
        for i in range(len(rows)-1):
            for j in range(n if close else n-1):
                a = start + i*n + j
                b = start + i*n + (j+1) % n
                self.faces.append((a, b, b+n, a+n))
                self.colors.append(color)
        if caps:
            end = len(self.points)
            self.faces.extend((tuple(reversed(range(start,start+n))), tuple(range(end-n,end))))
            self.colors.extend((color, color))


def lock(surface, path, color=BASE, thickness=0.43, light=0, *,
         center=CROWN, normal=None, steps=20, sides=8, stripe=True):
    """Create a loft. Keep its broad side facing outwards even at a bend."""
    data = [Vector(p) for p in path]
    points = [spline(data,i/steps) for i in range(steps+1)]
    cross = []
    for i, point in enumerate(points):
        tangent = (points[min(i+1,steps)].xyz - points[max(0,i-1)].xyz).normalized()
        facing = Vector(normal) if normal else point.xyz-center
        side = tangent.cross(facing).normalized()
        if i and side.dot(cross[-1][1]) < 0:
            side.negate()
        up = side.cross(tangent)
        width = max(point.w, 0.009)
        cross.append((point.xyz, side*width, up*width*thickness))

    def sample(section, angle):
        p, side, up = section
        return p + side*sin(angle) + up*cos(angle)

    rows = [[sample(r, tau*j/sides) for j in range(sides)] for r in cross]
    surface.grid(rows,color,close=True,caps=True)
    if not stripe:
        return

    def mark(start, finish, offset, width, pigment, skew):
        # Sample the actual faceted section so glints sit on the surface.
        lo = max(0,round(start*steps))
        hi = min(steps,round(finish*steps))
        band = []
        for i in range(lo,hi+1):
            t = (i-lo) / (hi-lo)
            half = width*(0.012+sin(t*pi)**0.8)
            section = []
            for a in (-half,half):
                idx = (offset + a + skew*(t-0.5)) * sides / tau
                j = int(idx // 1)
                v = rows[i][j%sides].lerp(rows[i][(j+1)%sides],idx-j)
                section.append(v+(v-cross[i][0]).normalized()*0.014)
            band.append(section)
        surface.grid(band,pigment)
    mark(0.10,0.93,-0.72,0.05,INK,0.17)
    mark(0.08,0.80,0.39,0.075,LIGHT,0.21)
    if light:
        mark(light-0.14,light+0.14,-0.19,0.18,GLOSS,0.19)
        mark(light-0.06,light+0.06,0.13,0.08,GLINT,0.06)


def cap(surface):
    # Irregular temple line clears the ear rim and descends to the nape.
    rows = []
    edges = [(0,162.1),(.38,162.4),(.70,161),(.98,159.6),
             (1.18,156.8),(1.40,158.1),(1.61,157.7),(1.8,153),
             (1.98,150.7),(2.38,148.3),(pi+0.01,147.3)]
    for i in range(18):
        row = []
        for j in range(56):
            a = tau*j/56
            b = min(a,tau-a)
            for (u,z0),(v,z1) in zip(edges,edges[1:]):
                if b < v:
                    z = z0 + (z1-z0)*(b-u)/(v-u)
                    break
            angle = atan2(z-158,sqrt(max(0,11.2**2-(z-158)**2)))
            t = angle + (pi/2-0.001-angle)*i/17
            # The forehead and temples are fuller than a simple ellipsoid.
            depth = 10.06*cos(a) + .50*max(cos(a),0)**.5
            row.append(Vector((8.68*sin(a)*cos(t),0.8-depth*cos(t),158+11.2*sin(t))))
        rows.append(row)
    surface.grid(rows,NAVY,close=True)


def swept(surface):
    """Splayed meridians sweep from the hairline to the tie."""
    for s in [-1,1]:
        for j in range(7):
            path = []
            for i in range(12):
                v = i/11
                a = -1.49+v*2.98
                tilt = 0.432
                b = s*(0.125+0.258*j + 0.12*sin(7*v+0.67*j) + .08*cos(v*8+j))
                b += 0.108*sin(5.67*v-0.47*j)
                scale = sin(pi*v)
                x = 8.7*cos(a)*sin(b) + 0.8*(1-v)**2
                y = 0.8 + 10.22*(sin(a)*cos(tilt)+cos(b)*cos(a)*sin(tilt))
                z = 158 + (11.23+0.36*sin(j+v*7.5+s))*(cos(b)*cos(a)*cos(tilt)-sin(a)*sin(tilt))
                w = (1.62+0.34*sin(1.4*j+0.5*s))*scale**0.78
                path.append((x,y,z,w+0.11))
            lock(surface,path,[BASE,MID,BASE,NAVY,MID,BASE,MID][j],
                 thickness=.38,light=.35+0.05*sin(2.4*j+s),steps=26)
        # Overlapping diagonal ribbons catch the light across the crown.
        for j in range(3):
            pts = []
            for i in range(10):
                v = i/9
                a = 0.03 + v*1.5
                b = s*(0.26+0.76*v+0.51*j - 0.22*sin(v*4.3+j))
                u = sin(pi*v)
                x = (8.98+0.37*u)*cos(a)*sin(b)
                z = 158+11.82*(cos(b)*cos(a)*cos(.43)-sin(a)*sin(.43))
                y = .8+10.9*(sin(a)*cos(.43)+cos(b)*cos(a)*sin(.43))
                pts.append((x,y,z,.05+(0.68+.34*sin(j+s))*u))
            lock(surface,pts,MID if j == 1 else BASE,.46,.4,steps=15)
        for j in range(4):
            # Nape strands converge under the tie, behind the ear.
            x = j*0.33
            lock(surface,[(s*7.65,0,158+x,0.1),(s*8.16,2.5,156.9-x,0.95),
                  (s*7.42,5,155-x*2.7,1.22),(s*5.35,7.23,153-x*3.7,1.04),
                  (s*2.8,9.4,153-x*3.2,0.27)], MID if j%2 else BASE, light=.46, steps=14)


def fringe(surface):
    # Asymmetric forehead sweeps. Widths are half the lock span.
    locks = [
        ([(1,-6,164,.16),(-.6,-8.3,165.5,1),(-3.7,-8.5,163.9,1.75),
          (-6.4,-7.4,160.6,1.75),(-9.3,-6.4,156.8,1.1),(-12.7,-5.3,154.4,.27),
          (-14.6,-4.8,152.3,.01)], MID,.36),
        ([(1,-7.2,163.6,.19),(-1.1,-8.55,165.1,.92),(-3.24,-9.14,163.8,1.21),
          (-5.41,-9.7,160.1,.9),(-8.1,-9.03,156.3,.76),(-10.7,-8.45,153.37,.39),
          (-11.5,-8.15,150.2,.015)], LIGHT,.33),
        ([(.9,-7.4,162.6,.13),(-.9,-8.9,164,.67),(-2.9,-9.48,162.7,.86),
          (-4.8,-9.4,159.96,.55),(-6.56,-8.7,158.3,.1),(-7.83,-8.1,156.4,.012)], MID,.38),
        ([(-1.73,-5.63,166.58,.08),(-5,-6.85,165.5,1.03),(-7.25,-5.9,163.2,1.43),
          (-8.8,-4.2,159.2,1.07),(-10.43,-4,157.25,.32),(-12.7,-4.7,155.34,.01)], BASE,.34),
        ([(-5.2,-5,161.9,.03),(-7.6,-5.65,158.8,.9),(-8.1,-5.35,156.27,.62),
          (-7.52,-5.95,153.84,.4),(-6.99,-6.3,151.94,.2),(-7.3,-6.7,150,.008)], BASE,.26),
        ([(.3,-6.83,163.6,.12),(1.84,-8.2,165,1.18),(4.35,-8.33,163.85,1.62),
          (6.52,-7.12,160.3,1.45),(8.01,-4.83,157.64,.95),(8.61,-3.93,155.33,.33),
          (8.24,-4.22,152.9,.01)], BASE,.3),
        ([(.84,-7.9,162.67,.05),(2.3,-8.8,164.46,.56),(4.3,-8.87,163.22,1.15),
          (5.61,-8.89,160.77,.88),(6.75,-8.01,158.3,.53),(7.27,-7.49,156.47,.13),
          (7.9,-7.06,154.02,.01)], MID,.37),
        ([(2.27,-5.4,165.9,.06),(4.98,-6.52,165.8,1.13),(7.21,-5.97,163.84,1.63),
          (8.45,-4.68,161.1,1.42),(9.3,-2.51,159.59,.71),(9.49,.7,158.4,.15),
          (9.21,2.54,157.57,.01)], MID,.37),
        ([(6.4,-6.31,161.2,.19),(8.1,-5.8,158.62,.68),(9.24,-4.34,156.12,.58),
          (9.84,-4.67,154.32,.26),(9.03,-5.44,152.46,.03),(9.12,-5.72,150.5,.01)], BASE,.23),
    ]
    for pts,pigment,shine in locks:
        lock(surface,pts,pigment,.43,shine,normal=(0,-1,.3),steps=23,sides=10)
    # Finer sections over the brow continue the sweep of the long left bang.
    for points in [
        [(-0.6,-8.55,164.45,.035),(-2.6,-9.61,162.28,.52),(-3.9,-9.13,159.16,.31),
         (-5.89,-8.84,156.89,.17),(-6.45,-8.28,155.09,.01)],
        [(-1.8,-7.93,163.5,.06),(-3.17,-9.36,161.37,.36),(-3.12,-9.17,159.65,.21),
         (-2.95,-8.96,158.68,.05),(-3.19,-8.83,157.53,.01)],
        [(3.45,-8.09,162.82,.12),(4.83,-8.68,160.64,.32),(5.18,-8.55,158.06,.19),
         (5.98,-7.67,155.73,.018)],
        [(6.38,-6.21,159.74,.13),(7.24,-6.67,157.47,.39),(7.06,-6.63,155.37,.32),
         (6.23,-6.69,154.18,.16),(5.9,-6.8,152.96,.01)],
        [(-7.45,-5.81,157.9,.04),(-7.25,-6.58,155.72,.45),(-6.36,-6.93,153.59,.23),
         (-5.65,-6.28,152.09,.008)],
        [(-4.05,-6.81,161.02,.07),(-6.63,-7.9,158.18,.68),(-8.47,-8.71,155.43,.52),
         (-10.33,-8.14,151.78,.47),(-10.2,-7.38,148.64,.21),(-9.43,-7.42,147.03,.014)]
    ]:
        lock(surface,points,BASE,.59,.29,normal=(0,-1,.2),steps=15,sides=6)
    # Small vertical roots break up a symmetrical or combed part.
    for s in (-1,1):
        lock(surface,[(1,-8.7,162.3,.015),(1+s*.4,-8.8,164.3,.25),
                      (1+s*1.9,-7.3,166.9,.61),(1+s*4.19,-4.92,167.4,.81),
                      (1+s*6.21,-.94,165.3,.37),(1+s*5.82,2.8,163.2,.08)],
             BASE,.59,.35,steps=18)


def low_bun(surface):
    # Radial loops roll away from the core and fold back into the nape.
    for j in range(13):
        a = tau*j/13
        pts = []
        for i in range(10):
            t = i/9
            u = -1.45 + t*2.96
            v = a + 0.49*sin(u) - 0.22*cos(u*3+0.28*j)
            rho = .46+cos(u)+.07*sin(a*5.3+u)
            x = 3.3*cos(v)*rho
            z = 2.78*sin(v)*rho
            point = (x, 11+3.65*sin(u)+0.24*sin(2*a), 151.4+z)
            pts.append((*point, .12+1.49*sin(pi*t)**.64))
        lock(surface,pts,[BASE,MID,BASE,NAVY][j%4],.62,.69+0.028*sin(j),center=KNOT,steps=18)
    for j in range(5):
        pts = []
        for i in range(11):
            t = i/10
            a = 0.89*pi*t + j*tau/5 + 0.23*sin(j)
            r = .13+3.9*t
            pts.append((r*cos(a),14.49-t*1.54,151.4+r*sin(a),0.07+1.28*sin(t*pi)))
        lock(surface,pts,BASE if j%2 else MID,.66,.42,center=KNOT,steps=16)
    # Two loose loops folded diagonally across the knot.
    for j, side in enumerate((-1,1)):
        points = [(side*3.52,10.31,154.64,.13),(side*1.4,13.95,154.71,1.1),
                  (-side*0.96,15.1,152.78-0.75*j,1.04),(-side*2.5,14.26,150.19,.79),
                  (-side*1.63,13.43,148.31,.48),(side*1.91,11.81,147.37,.14)]
        lock(surface,points,MID if j else BASE,.52,.43,center=KNOT,steps=18)
    # Hair tied around the upper seam of the bun.
    for j in range(4):
        pts = []
        for i in range(9):
            a = pi*i/8
            pts.append((3.4*cos(a), 9.97+2.41*sin(a)+0.48*j,
                        153.82+3.24*sin(a)-0.32*j,0.16+0.72*sin(a)))
        lock(surface,pts,[NAVY,MID,BASE,NAVY][j],.74,.48,center=KNOT,steps=15)


def tendrils(surface):
    strands = [
        [(-.2,-7,163),(-4.3,-9.7,162),(-9.62,-8,156.67),(-14.4,-5,153.84),
         (-16.2,-4,150.5),(-15.5,-4.4,147.3),(-13.4,-5.2,146.53)],
        [(-5.85,-7.9,160),(-7.68,-7.65,156),(-11.45,-6.84,152.21),
         (-12.6,-7,148.27),(-11.68,-7.4,145.7),(-11.1,-7.95,144.45)],
        [(-8.35,-6.9,157.1),(-9.93,-6.7,154.3),(-10.55,-6.4,152.19),
         (-9.21,-6.92,149.35),(-9.96,-7.1,146.3)],
        [(-4,-6.9,164.86),(-8.37,-5.3,162.4),(-10.3,-3.1,161.9),
         (-11.34,-3.61,160.4),(-11.13,-4.61,158.9)],
        [(-1.8,-7.09,164.2),(-2.6,-8.8,161.9),(-2.1,-9.1,159.46),(-1.91,-9.2,157.88)],
        [(4,-7.87,163.8),(6.6,-8.44,160.65),(6.96,-7.88,157.09),
         (6.53,-7.18,155.22),(6.78,-6.49,153.37)],
        [(5.11,-6.4,162.95),(8.09,-6.4,159.85),(10.13,-5.49,157.06),
         (10.49,-4.1,154.93),(9.36,-3.76,153.44),(8.42,-4.66,151.65)],
        [(7.7,-5.01,159.66),(9.7,-4.95,157.26),(10.76,-3.9,156.59),
         (11.18,-2.51,155.4),(10.36,-2.12,154.4),(9.6,-2.15,153.42)],
        [(7.22,-4.48,158.6),(8.11,-5.1,155.7),(8.23,-5.5,153.38),
         (7.32,-6.66,151.7),(7.68,-6.21,149.62)],
        [(1.1,-7.34,164.1),(2.93,-6.4,167.91),(5.41,-4.6,167.34),(7.43,-3.83,164.93)],
        [(1,-6.03,164.98),(.11,-5,168.55),(-2.34,-3.91,169.51),(-5.06,-2.69,167.56)],
        [(-.2,-5,165.48),(2.19,-3.34,169.28),(3.4,-.75,170.06),(4.71,1.11,167.54)],
    ]
    strands.extend([
        [(-5.5,-8.44,159.05),(-9,-9.58,157.07),(-13.82,-6,153.3),(-15.23,-5,151.17),(-14.01,-4.5,149.0)],
        [(-8.22,-4.93,159.64),(-11.11,-4.81,156.79),(-14.01,-4.99,155.17),(-15.32,-4.59,153.23)],
        [(1.8,8.7,155.9),(3.23,11.3,157.34),(3.01,14.3,154.74),(-.5,15.61,150.29),(-3.1,13.75,149.64)],
        [(-1.73,10.7,154.07),(-4.01,11.2,156.07),(-6.71,10.94,154.69),(-6.87,9.49,151.74),(-4.8,10.2,150.06)],
        [(-4.01,9.06,153.53),(-5.66,10.86,149.01),(-4.5,13.85,147.3),(-2.32,13.51,146.51),(.5,11.49,146.97)],
        [(2.05,5.66,164.87),(6.81,6.42,163.02),(7.86,7.02,160.5),(5.61,8.8,158.33),(4.21,8.5,157.7)],
        [(-3.6,-3.72,165.88),(-6.0,-3.16,167.4),(-8.4,-2.88,165.41),(-10.04,-3.92,162.41),(-9.44,-4.06,160.2)]
    ])
    for s in (-1,1):
        strands.extend([
            [(s*3,-.24,167.7),(s*6,1,168.3),(s*9,1.1,165),
             (s*9.57,2.3,161.26),(s*8.7,4.3,159.6)],
            [(s*7,-1,162.3),(s*9.67,.9,160.77),(s*10.72,3.43,157.96),
             (s*9.2,5.21,155.92),(s*6.3,6.59,154.53)],
            [(s*7.3,3.07,154.9),(s*8.84,3.4,152.78),(s*8.3,3.4,150.76),
             (s*6.47,2.4,148.43),(s*6.24,2.12,145.9)],
            [(s*4.4,8.3,156.3),(s*6.87,8.67,154.47),(s*7.69,9.8,151.56),
             (s*6.37,12.8,150.4),(s*5.4,12.77,148.66)],
            [(s*3.04,9.4,154.9),(s*4.63,13.11,155.04),(s*5.96,13.74,152.75),
             (s*4.68,13.7,150.3),(s*3.1,13.65,149.7)],
            [(s*2.4,9.13,151.12),(s*4.1,11,148.9),(s*4.67,11.37,146.57),
             (s*3.72,11.6,144.1),(s*4.1,11.3,142.9)],
            [(s*2.7,4.67,165.7),(s*2.3,7.01,166.33),(s*3.3,10.27,163.29),
             (s*2.83,10.4,160.43),(s*1.23,10.32,155.63)],
        ])
    for j, points in enumerate(strands):
        path = []
        for i,p in enumerate(points):
            w = (0.14 + 0.064*cos(1.9*j))*(1-i/(len(points)-1))**.68
            path.append((*p,max(.008,w)))
        lock(surface,path,NAVY if j%3 else BASE,.88,steps=15,sides=5,stripe=False)


def build():
    for name, construct in (("Scalp",cap),("Swept crown",swept),("Fringe",fringe),
                            ("Coiled bun",low_bun),("Flyaways",tendrils)):
        surface = Surface()
        construct(surface)
        colors = list(dict.fromkeys(surface.colors))
        palette = [kit.mat("Hair "+color,color,rough=0.64) for color in colors]
        obj = kit.mesh("Hair "+name, surface.points, surface.faces, palette)
        for face, color in zip(obj.data.polygons, surface.colors):
            face.material_index = colors.index(color)
