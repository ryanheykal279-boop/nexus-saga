"""Hana, 003.4 portrait. Swept clumps and tapered, broken brush accents.

Coordinates in cm. Strokes are arranged relative to the forehead part and
the nape. The open ends and asymmetric flyaways are intentional.
"""
from math import atan2, cos, sin, pi, tau, sqrt, exp
from mathutils import Vector
import kit


CROWN = Vector((0, 0.8, 158))
KNOT = Vector((0, 10, 151.6))
NAVY = "18121F"
INK = "100C17"
BASE = "241B2C"
MID = "34253D"
LIGHT = "4D3756"
GLOSS = "73537B"
GLINT = "A480A6"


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
    # Stable clump-specific phase. Every section has a raised off-centre
    # ridge and a low crease on the opposite side, like a folded fan.
    phase = data[0].x*1.8 + data[-1].z + data[1].y
    cross = []
    for i, point in enumerate(points):
        tangent = (points[min(i+1,steps)].xyz - points[max(0,i-1)].xyz).normalized()
        facing = Vector(normal) if normal else point.xyz-center
        side = tangent.cross(facing).normalized()
        if i and side.dot(cross[-1][1]) < 0:
            side.negate()
        up = side.cross(tangent)
        twist = 0.23*sin(phase + 5.2*i/steps)
        side, up = side*cos(twist)+up*sin(twist), up*cos(twist)-side*sin(twist)
        # Vary the edge and reduce the regular, rounded cross section.
        width = max(point.w, 0.009)
        cross.append((point.xyz, side*width, up*width*thickness))

    def sample(section, angle):
        p, side, up = section
        ridge = .17*cos(3*angle+phase) + .09*sin(5*angle+phase)
        return p + side*sin(angle) + up*(cos(angle)*(1+ridge))

    rows = [[sample(r, tau*j/sides) for j in range(sides)] for r in cross]
    surface.grid(rows,color,close=True,caps=True)
    if not stripe:
        return

    def mark(start, finish, offset, width, pigment, skew, pressure=.73):
        # Follow the bent clump. Stroke boundaries use the actual loft
        # surface rather than an analytic ellipse, keeping the ink on the hair.
        lo = max(0,round(start*steps))
        hi = min(steps,round(finish*steps))
        if hi-lo < 2:
            return
        band = []
        for i in range(lo,hi+1):
            t = (i-lo) / (hi-lo)
            # Drop pressure at the tip and catch a broken brush edge.
            shape = sin(t*pi)**pressure*(.85+.14*sin(phase+t*8)+.18*cos(phase+t*14))
            half = width*(.028+shape*(1.19-.38*t))
            drift = .075*sin(t*5.8+phase)*sin(t*pi)
            section = []
            for a in (-half,half):
                idx = (offset + drift + a + skew*(t-0.5)) * sides / tau
                j = int(idx // 1)
                v = rows[i][j%sides].lerp(rows[i][(j+1)%sides],idx-j)
                section.append(v+(v-cross[i][0]).normalized()*.019)
            band.append(section)
        surface.grid(band,pigment)

    # Uneven, tapered inner lines. The reflected strip is wider on the
    # up-facing clumps, with finer dry strokes split off its left edge.
    beat = sin(phase)
    tint = cos(phase*2.7)
    mark(.14+.08*beat,.88+.07*tint,-.71,.048,INK,.25)
    if steps>=18 and max(p.w for p in points)>.9:
        mark(.11+.04*beat,.77+.11*tint,.43,.031,INK,-.24)
        mark(.27+.03*tint,.89+.05*beat,.86,.03,INK,-.13)
        mark(.13,.52+.13*tint,.29,.029,LIGHT,-.19)
    if tint > -.54:
        mark(.21+.08*beat,.77+.11*tint,-.54,.025,INK,.28)
    if beat > -.6:
        mark(.11,.64+.18*tint,.67,.054,LIGHT,-.19)
    if light:
        centerline = light + .065*tint
        mark(centerline-.224,centerline+.24,-.048,.285,LIGHT,.25,.56)
        if tint > -.55:
            mark(centerline-.101,centerline+.111,-.075,.201,GLOSS,.17,.54)
            mark(centerline-.162,centerline+.062,-.302,.051,GLOSS,.11)
            if beat > .06:
                mark(centerline-.07,centerline+.065,.18,.084,GLINT,.06,.61)
        else:
            mark(centerline-.084,centerline+.152,.204,.068,GLOSS,-.12)


def cap(surface):
    # Irregular temple line clears the ear rim and descends to the nape.
    rows = []
    edges = [(0,162.1),(.38,162.4),(.70,161),(.98,159.6),
             (1.18,156.6),(1.40,157.35),(1.61,156.9),(1.8,154.8),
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
    # Roll the edge into the scalp under the fringe. This covers the
    # shallow gap between the hair shell and forehead at oblique angles.
    root = [Vector((p.x*.82,.8+(p.y-.8)*.82,p.z+.18)) for p in rows[0]]
    rows.insert(0,root)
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
                # Make room for the ear helix under the outermost sections.
                if j >= 4:
                    b -= s*(j-3)*.13*exp(-((v-.466)/.177)**2)
                scale = sin(pi*v)
                x = 8.7*cos(a)*sin(b) + 0.8*(1-v)**2
                y = 0.8 + 10.22*(sin(a)*cos(tilt)+cos(b)*cos(a)*sin(tilt))
                z = 158 + (11.23+0.24*sin(j+v*7.5+s))*(cos(b)*cos(a)*cos(tilt)-sin(a)*sin(tilt))
                w = (1.62+0.34*sin(1.4*j+0.5*s))*scale**0.78
                path.append((x,y,z,w+0.11))
            lock(surface,path,[BASE,MID,BASE,NAVY,MID,BASE,MID][j],
                 thickness=.39,light=.35+0.05*sin(2.4*j+s),steps=24)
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
            x = j*.33
            lock(surface,[(s*7.13,1.1*x,158.6-2*x,.09),(s*8.06,2.85,157.9-3*x,.89),
                  (s*7.42,5.23,155.45-x*3.9,1.15),(s*5.35,7.5,153.7-x*4.5,.98),
                  (s*2.8,9.4,153.35-x*3.4,.27)], MID if j%2 else BASE, light=.46, steps=14)
        # A taper over the temple frames the helix. The tip then follows
        # the sideburn down and away from the cheek.
        lock(surface,[(s*6.32,-4.11,161.8,.1),(s*8.19,-3.3,160.18,.78),
             (s*8.62,-2.23,158.23,1.01),(s*8.34,-2.67,156.86,.78),
             (s*7.84,-3.15,155.43,.45),(s*7.62,-3.04,153.88,.024)],
             BASE,.53,.37,normal=(s,-.15,.03),steps=15,sides=6)
        lock(surface,[(s*7.29,-4.41,159.37,.1),(s*8.78,-3.09,158.39,.37),
             (s*8.92,-2.42,156.88,.33),(s*8.13,-2.92,155.75,.23),
             (s*7.92,-3.28,154.38,.08),(s*7.76,-3.15,153.15,.02)],
             MID,.57,.41,normal=(s,-.15,.03),steps=12,sides=6)
        # A finer wave over the temple, cresting above the ear.
        lock(surface,[(s*6.8,-4.82,161.1,.15),(s*8.91,-2.2,159.3,.67),
             (s*9.12,1.51,158.07,.86),(s*8.13,4.85,156.6,.49),
             (s*5.09,7.47,154.92,.12)],BASE,.49,.42,steps=14)


def fringe(surface):
    # Asymmetric forehead sweeps. Widths are half the lock span.
    locks = [
        ([(1,-6,164,.16),(-.6,-8.3,166.1,1.27),(-3.7,-8.5,164.4,2.07),
          (-6.3,-7.75,159.88,1.63),(-9.5,-6.78,156.65,1.03),(-13.36,-5.86,154.54,.56),
          (-15.43,-5.38,152.54,.13),(-15.73,-5.07,151.1,.01)], MID,.36),
        ([(1,-7.2,163.6,.19),(-1.1,-8.55,165.5,1.19),(-3.24,-9.14,163.8,1.44),
          (-5.22,-9.5,159.4,1.18),(-8.35,-8.74,155.77,.76),(-10.3,-7.97,151.86,.47),
          (-10.16,-7.3,149.0,.17),(-9.45,-6.7,147.87,.01)], MID,.33),
        ([(.9,-7.4,162.5,.13),(-.9,-8.9,163.58,.88),(-2.9,-9.48,162.4,.99),
          (-4.3,-9.64,159.45,.55),(-5.9,-8.9,157.81,.21),(-7.46,-8.2,155.2,.012)], MID,.38),
        ([(-1.73,-5.63,166.58,.08),(-5,-6.85,165.5,1.03),(-7.25,-5.9,163.2,1.43),
          (-8.8,-4.2,159.2,1.07),(-10.43,-4,157.25,.32),(-12.7,-4.7,155.34,.01)], BASE,.34),
        ([(-5.2,-5,161.9,.03),(-7.6,-5.65,158.8,.9),(-8.1,-5.35,156.27,.62),
          (-7.52,-5.95,153.84,.4),(-6.99,-6.3,151.94,.2),(-7.3,-6.7,150,.008)], BASE,.26),
        ([(.3,-6.83,163.6,.12),(1.84,-8.2,165.21,1.37),(4.35,-8.33,163.85,1.83),
          (6.52,-7.12,160.3,1.45),(7.93,-5.31,157.81,.85),(8.23,-4.76,155.11,.4),
          (7.28,-4.88,152.31,.01)], BASE,.3),
        ([(.84,-7.9,162.67,.05),(2.3,-8.8,164.46,.56),(4.3,-8.87,163.22,1.15),
          (5.61,-8.89,160.77,.88),(6.75,-8.01,158.3,.53),(7.24,-6.6,156.44,.23),
          (6.68,-6.09,153.96,.01)], MID,.37),
        ([(2.27,-5.4,165.9,.06),(4.98,-6.52,165.8,1.13),(7.21,-5.97,163.84,1.63),
          (8.45,-4.68,161.1,1.42),(9.3,-2.51,159.59,.71),(9.49,.7,158.4,.15),
          (9.21,2.54,157.57,.01)], MID,.37),
        ([(6.4,-6.31,161.2,.19),(8.1,-5.8,158.62,.68),(9.24,-4.34,156.12,.58),
          (9.84,-4.67,154.32,.26),(9.03,-5.44,152.46,.03),(9.12,-5.72,150.5,.01)], BASE,.23),
    ]
    # Vary clump breadth across the part. The upper surface of the two
    # framing locks is broad, with thinner layers beneath.
    for i,(pts,pigment,shine) in enumerate(locks):
        thickness = (.29,.35,.33,.34,.39,.33,.30,.31,.38)[i]
        lock(surface,pts,pigment,thickness,shine,normal=(0,-1,.3),steps=32,sides=10)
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
    # Forking ends of the left sweep and a loose wisp beside the right jaw.
    for points,shade in [
        ([(-2.65,-9.3,164.45,.02),(-4.59,-9.18,161.63,.53),
          (-7.54,-8.4,158.39,.74),(-10.33,-7.38,155.4,.35),
          (-13.7,-6.5,153.12,.19),(-14.66,-6.19,151.61,.018)],BASE),
        ([(-3.17,-8.89,163.89,.04),(-4.08,-9.74,161.49,.4),
          (-5.71,-9.1,158.44,.48),(-7.56,-9.03,156.7,.32),
          (-8.74,-7.9,153.74,.22),(-8.18,-6.77,152.18,.01)],MID),
        ([(6.44,-6.38,161.02,.07),(7.66,-5.96,158.25,.45),
          (7.74,-5.17,155.58,.52),(6.66,-5.75,153.87,.26),
          (6.3,-6.01,152.43,.13),(6.72,-6.05,151.17,.008)],MID),
    ]:
        lock(surface,points,shade,.35,.32,normal=(0,-1,.1),steps=26,sides=6)
    # Split the long temple sweep into independent, lifted points. Small
    # changes in depth release one shadow and then another on a turn.
    for path,tone in [
       ([(1.23,-8.87,163.38,.06),(-.9,-9.77,165.73,.38),(-4.17,-9.86,163.11,.54),
         (-5.39,-9.97,159.64,.28),(-6.72,-9.7,156.82,.115),(-7.79,-8.83,155.06,.009)],BASE),
       ([(-.5,-9.41,164.1,.02),(-2.85,-9.98,162.95,.19),(-4.05,-10.04,159.92,.205),
         (-5.64,-9.3,157.64,.19),(-6.72,-8.4,154.84,.11),(-5.42,-7.64,152.29,.01)],MID),
       ([(2.8,-8.49,164.6,.06),(4.66,-9.28,162.37,.24),(5.42,-9.17,159.46,.27),
         (6.04,-8.12,156.3,.14),(5.55,-7.94,154.39,.07),(4.91,-7.41,153.46,.01)],BASE),
       ([(3.3,-8.64,164.91,.04),(5.51,-8.84,163.33,.38),(7.15,-7.9,160.41,.37),
         (9.98,-6.62,157.73,.21),(12.15,-5.42,157.93,.026)],MID),
       ([(-3.59,-8.42,162.18,.1),(-6.57,-9.23,160.79,.34),(-10.63,-8.42,157.65,.39),
         (-14.06,-7.85,156.68,.16),(-16.2,-7.83,157.51,.013)],BASE),
    ]:
        lock(surface,path,tone,.37,.39,steps=19,sides=6,normal=(0,-1,.2))
    # Soft overlapping crests on the high side of the part.
    for points,shade in [
        ([(-.18,-7.11,164.77,.04),(-1.15,-5.83,167.96,.59),
          (-3.76,-3.62,168.7,1.22),(-6.9,-2.58,165.37,.66),
          (-8.06,-1.35,162.53,.11)],BASE),
        ([(1.84,-6.06,166.22,.04),(-.55,-4.48,169.19,.34),
          (-3.12,-1.18,169.24,.62),(-6.49,.14,166.61,.39),
          (-7.73,1.66,164.25,.05)],MID),
        ([(1.91,-6.8,165.19,.07),(3.1,-5.5,167.92,.34),
          (5.21,-4.56,167.66,.86),(7.27,-2.09,165.05,.76),
          (8.56,.53,161.58,.21)],BASE)
    ]:
        lock(surface,points,shade,.4,.33,normal=(0,-.5,.62),steps=21,sides=8)
    # High crests soften the silhouette of the central part, curving
    # into the low tie at the back of the head.
    for points,shade in [
        ([(-2.5,-6.3,166.56,.07),(-1.01,-5.3,168.74,.41),
          (.74,-3.3,169.6,.65),(2.32,-.6,169.44,.60),
          (3.68,2.66,167.89,.34),(4.92,5.32,165.67,.03)],MID),
        ([(1.36,-6.04,165.71,.05),(1.22,-4.46,167.94,.62),
          (-.14,-2.05,169.18,.83),(-1.49,.21,169.53,.46),
          (-3.76,3.75,167.82,.31),(-5.4,5.98,163.52,.02)],BASE)
    ]:
        lock(surface,points,shade,.46,.48,steps=21,sides=8)
    # Small vertical roots break up a symmetrical or combed part.
    for s in (-1,1):
        lock(surface,[(1,-8.7,162.3,.05),(1+s*.42,-8.8,164.3,.46),
                      (1+s*2.02,-7.24,166.52,.96),(1+s*4.18,-4.92,167.12,1.14),
                      (1+s*6.21,-.94,165.3,.58),(1+s*5.82,2.8,163.2,.08)],
             BASE,.61,.35,steps=18)
        lock(surface,[(.96,-7.92,164.95,.10),(1+s*1.58,-7.13,166.88,.50),
                 (1+s*3.57,-5.84,167.73,.69),(1+s*5.06,-3.45,166.47,.51),
                 (1+s*6.93,-1.21,162.95,.044)],
             MID,.47,.43,steps=14,sides=6)
        lock(surface,[(.89,-8.97,162.23,.04),(1+s*.73,-9.08,163.04,.33),
                  (1+s*1.91,-9.28,163.19,.39),(1+s*3,-9.05,162.7,.27),
                  (1+s*4.49,-8.59,160.98,.015)],NAVY,.54,.52,
             normal=(0,-1,.21),steps=12,sides=6)


def low_bun(surface):
    # Radial loops roll away from the core and fold back into the nape.
    for j in range(13):
        a = tau*j/13
        pts = []
        for i in range(10):
            t = i/9
            u = -1.45 + t*2.96
            v = a + 0.49*sin(u) - 0.22*cos(u*3+0.28*j)
            rho = .46+cos(u)+.112*sin(a*5.3+u)
            x = 3.52*cos(v)*rho + .14*sin(j*3.84)
            z = 2.91*sin(v)*rho
            point = (x, 11.25+4.13*sin(u)+0.74*sin(2*a), 151.47+z)
            width = (1.14+.34*cos(j*3.55))*sin(pi*t)**.64
            # Narrow the inside of the tight upper turn before the knot.
            taper = .90 if j == 2 and i >= 6 else 1.
            pts.append((*point,(.095+width)*taper))
        lock(surface,pts,[BASE,MID,BASE,NAVY][j%4],.62,.69+0.028*sin(j),center=KNOT,steps=18)
    for j in range(5):
        pts = []
        for i in range(11):
            t = i/10
            a = 0.89*pi*t + j*tau/5 + 0.23*sin(j)
            r = .13+3.9*t
            pts.append((r*cos(a),14.49-t*1.54,151.4+r*sin(a),0.06+1.04*sin(t*pi)))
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
            pts.append(((3.21+.47*sin(j))*cos(a)+.15, 9.75+2.83*sin(a)+.58*j,
                        153.78+3.56*sin(a)-.32*j+.66*sin(a*2+j),.13+.53*sin(a)))
        lock(surface,pts,[NAVY,MID,BASE,NAVY][j],.74,.48,center=KNOT,steps=15)


    # One broad folded loop emerging from beneath the wrap. Several finer
    # curls break free of the roll to soften the nape in profile.
    lock(surface,[(1.54,10.95,154.89,.4),(3.14,13.57,155.26,.73),
                  (4.93,13.14,153.16,.99),(3.6,14.52,150.79,.88),
                  (1.1,14.59,149.23,.53),(-2.86,13.29,148.74,.032)],
         MID,.54,.37,center=KNOT,steps=17)
    lock(surface,[(-2.76,10.46,153.93,.14),(-4.98,12.88,155.49,.52),
                  (-6.29,12.54,153.39,.45),(-5.2,13.43,151.36,.34),
                  (-2.28,15.31,150.75,.026)],BASE,.58,.56,center=KNOT,steps=14,sides=6)


    # Open folded loops. The return curves sit at different depths so the
    # knot reads as gathered hair with daylight through the outside edges.
    for sign in (-1,1):
        for i in range(3):
            path=[(sign*1.73,10.62,154.35,.03),(sign*(3.82+i*.54),12.33,156.28-.65*i,.26),
                  (sign*(5.46+.55*i),14.8-.82*i,155.58-i*1.59,.31-.068*i),
                  (sign*(5.32+.6*i),15.61-.94*i,152.45-i*1.79,.20-.039*i),
                  (sign*(3.54+i*.44),14.74-.85*i,150.91-i*1.43,.11),
                  (sign*2.55,13.26,151.16-i*1.55,.01)]
            lock(surface,path,MID if i==0 else BASE,.54,.41,normal=(0,1,.12),steps=22,sides=6)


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
        [(1.1,-7.34,164.1),(2.23,-6.4,167.72),(4.67,-4.08,167.93),
         (6.54,-3.22,166.57),(7.43,-3.83,164.93)],
        [(1,-6.03,164.98),(.11,-5,168.97),(-2.82,-4.52,169.73),
         (-4.59,-2.85,168.22),(-5.69,-1.21,166.58)],
        [(-.2,-5,165.48),(2.97,-4.48,169.83),(5.39,-2.99,169.19),
         (6.82,-1.56,166.86),(6.71,1.11,164.54)],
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
    strands.extend([
        [(-1.11,-7.53,164.8),(-1.98,-6.2,168.99),(-5.18,-2.27,168.22),(-7.91,-.84,163.8)],
        [(1,-6.1,165.15),(1.03,-6.9,168.56),(-1.2,-5.97,170.28),
         (-3.86,-3.34,169.19),(-4.83,-1,166.17)],
        [(-2.05,-7.9,165.11),(-5.48,-8.02,163.22),(-9.72,-7.85,158.98),
         (-13.03,-5.94,155.29),(-15.7,-4.85,154.09),(-16.73,-4.82,151.72)],
        [(-4.26,-7,161.55),(-7.92,-9.68,158.57),(-10.51,-8.26,154.03),
         (-11.63,-6.34,150.25),(-10.52,-6.2,146.94)],
        [(8.01,-4.43,160.12),(9.52,-4.1,159.57),(11.52,-2,157.76),
         (10.66,-1.68,155.61),(8.93,-1.2,154.55),(8.81,-.51,152.46)],
        [(6.42,-6.31,159.9),(6.22,-6.8,156.83),(7.51,-6.3,154.41),
         (6.57,-6.93,151.76),(6.24,-6.58,150.41)],
        [(-1.09,8.56,156.84),(-4.64,10.44,155.58),(-7.63,11.95,154.36),
         (-6.94,13.41,151.43),(-5.44,13.99,149.97)],
        [(1.64,8.37,154.88),(4.03,12.81,156.11),(6.7,14.31,154.56),
         (7.33,13.94,151.64),(6.63,13,149.93),(4.46,13.17,149.37)],
        [(4.12,10.49,151.3),(6.04,11.87,149.17),(4.24,13.17,147.19),
         (.77,13.27,146.03),(-2.79,11.91,147.35)],
        [(1.72,10.01,155.71),(.19,13.68,157.39),(-1.57,15.52,155.21),(-2.75,15.15,153.62)],
    ])
    strands.extend([
        [(-.97,11.51,154.95),(-3.27,14.29,156.92),(-5.51,15.17,156.29),
         (-6.44,14.88,153.62),(-4.48,14.65,151.59),(-2.87,14.15,150.14)],
        [(-1.35,9.25,155.44),(-2.96,10.85,154.97),(-5.17,11.28,153.24),
         (-5.6,10.02,150.17),(-4.64,9.21,147.48),(-4.61,9.76,145.96)],
        [(1.11,12.19,153.26),(4.6,13.7,155.96),(6.68,12.78,153.43),
         (7.87,12.05,150.66),(7.16,11.92,148.14),(5.73,12.35,147.36)],
        [(5.39,8.73,155.92),(7.11,10.17,154.36),(6.51,12.69,149.47),
         (5.95,11.53,147.16),(6.58,10.1,145.02)],
        [(7.76,-1.94,159.98),(9.48,-1.48,158.09),(10.64,1.2,155.79),
         (9.64,3.21,153.47),(6.87,5.27,152.25),(6.3,5.01,150.98)],
        [(-7.1,1.29,159.45),(-9.41,3.04,156.79),(-10.09,3.29,153.64),
         (-8.81,3.17,151.51),(-6.47,3.44,149.86),(-5.31,4.84,147.04)],
        [(-6.95,.59,158.35),(-8.38,2.27,157.58),(-9.16,3.78,154.52),
         (-8.01,4.26,153.19),(-6.83,3.72,152.21),(-6.56,3.09,150.6)],
    ])
    # The loose double loop under the long fringe is free of the face
    # and breaks the silhouette on both the frontal and profile views.
    strands.extend([
        [(-5.34,-8.64,159.16),(-7.07,-8.82,157.32),(-10.24,-7.98,154.26),
         (-13.04,-7.07,151.64),(-14.29,-6.8,148.12),(-13.45,-6.49,144.77),
         (-13.93,-5.9,143.36)],
        [(-3.8,-9.11,162.46),(-5.95,-8.32,159.28),(-8.81,-7.31,156.58),
         (-12.74,-6.3,154.78),(-16.78,-4.7,152.37),(-17.24,-3.7,149.73),
         (-15.52,-3.18,148.92),(-14.16,-3.21,150.61)],
        [(-4.12,-9.15,162.76),(-6.07,-9.56,161.37),(-8.52,-8.44,158.07),
         (-12.25,-5.96,155.5),(-15.26,-6.78,154.67),(-16.3,-6.83,153.62)],
        [(2.1,-7.2,165.79),(4.98,-8.87,163.03),(6.89,-7.17,159.11),
         (7.51,-6.39,155.42),(6.03,-6.28,153.73),(5.68,-6.19,152.05)],
        [(4.94,-5.37,165.06),(7.25,-6.05,163.47),(9.84,-4.85,160.11),
         (10.93,-3.18,159.47),(11.21,-2.01,157.64),(10.16,-1.76,156.11)],
        [(-1.66,-6.7,166.19),(-4.4,-7.04,166.46),(-7.76,-5.16,164.27),
         (-9.6,-2.12,163.45),(-10.68,-1.88,162.44),(-10.7,-1.11,160.73)],
    ])
    strands.extend([
        [(-.98,-6.46,165.11),(.04,-6.72,169.33),(2.36,-5.42,170.22),
         (4.33,-2.76,169.42),(4.78,-.38,167.81)],
        [(2.53,-4.17,166.43),(5.08,-4.16,168.36),(7.42,-3.06,167.06),
         (8.05,-1.22,164.95),(7.29,2.55,161.91)],
        [(7.77,1.13,160.12),(9.27,3.11,158.73),(9.71,5.08,155.76),
         (7.16,7.71,155.88),(6.4,8.5,153.97),(7.47,9.02,151.83)],
        [(-6.23,5.25,161.36),(-8.47,5.94,158.45),(-7.42,7.56,156.15),
         (-6.07,8.69,154.72),(-7.58,9.02,152.36),(-6.65,8.0,150.26)],
        [(4.26,8.16,152.72),(5.78,9.47,149.02),(4.79,9.37,147.61),
         (3.42,8.65,146.37),(3.17,8.21,144.93)],
    ])
    strands.extend([
        [(1,-7.8,164),(-1.5,-10.46,166.01),(-3.4,-10.11,164.31),(-4.14,-9.73,160.37),(-3.83,-9.5,157.64)],
        [(1.4,-7.19,164.28),(2.75,-8.71,166.42),(4.65,-9.63,164.1),(4.7,-9.2,160.21),(5.08,-8.92,158.83)],
        [(-5.3,-7.1,163),(-9.62,-7.87,161.6),(-14.71,-8.05,157.76),(-16.33,-6.2,158.74),(-15.38,-5.6,160.23)],
        [(3,9.5,154),(5.1,14.33,156.72),(6.9,16.68,154.77),(5.17,16.51,151.69),(2.7,14.3,150.4)],
        [(-1,12,150),(-2.6,15.4,147.02),(-5.1,15.58,146.21),(-7.24,13.28,148.45),(-7.51,11.5,151.9)],
        [(1,10,149),(2.2,12,146),(4.67,13,145.86),(6.79,12.95,148.16),(6.45,12.37,149.24)],
        [(-4.61,9.67,155),(-6.43,12.84,157.33),(-5.56,15.39,158.33),(-2.42,16.37,156.79),(-.6,14.5,154.59)],
        [(-6,3.81,155),(-7.49,4.6,152.17),(-6.28,5.1,148.47),(-6.21,5.94,146.19),(-6.9,5.95,144.63)],
    ])
    for j, points in enumerate(strands):
        path = []
        for i,p in enumerate(points):
            w = (.092+.023*cos(1.9*j))*(1-i/(len(points)-1))**.63
            if j in (0,1,3,6,8,15,16,17):
                w *= 1.62
            path.append((*p,max(.009,w)))
        lock(surface,path,NAVY if j%3 else BASE,.82,
             steps=max(17,len(points)*3+2),sides=5,stripe=False)


def fit_silhouette(component, p):
    """Shared profile adjustment keeps surface strokes fitted to their base."""
    x,y,z = p
    if component == 'Coiled bun':
        # Keep the tied volume just below the ear, pinched in at the nape.
        return Vector((.91*x+.15*sin(z),11.36+1.02*(y-10.9),151.53+.97*(z-151.47)))
    if component in ('Scalp','Swept crown','Flyaways','Fringe'):
        # A narrow swept silhouette and a raised part offset to Hana's left.
        crown = exp(-((z-165)/5.3)**2)
        part = exp(-((x-1)/3.1)**2 - ((y+8)/3.0)**2 - ((z-164)/3.9)**2)
        # Preserve the full temple over the highest point of the forehead.
        temple = exp(-((abs(x)-5.3)/3.3)**2 - ((y+4.45)/4.8)**2 - ((z-164.2)/4.4)**2)
        x = x*(1-.032*crown+.059*temple) + .64*part
        z += .41*part - .09*crown + .26*temple
        if component == 'Flyaways':
            tie = min(1,max(0,(y-5.4)*.28))*min(1,max(0,(163-z)*.24))
            x *= 1-.14*tie
            y -= (y-10.9)*.065*tie
            z += (.66-.14*(z-151.47))*tie
        if y < -1:
            # The longest fringe curls round the cheek, clearing the
            # lateral eyeline, then bends forwards again at the tip.
            sweep = 1/(1+exp((x+5.92)*3.4))
            turn = 1/(1+exp((y+6.61)*1.48))
            eye = exp(-((z-155.8)/3.27)**2)
            trail = 1/(1+exp((z-151.8)*1.75))
            y += .77*max(0,-5.11-y)*sweep*eye + 2.54*trail*min(1,max(0,(-x-7)*.3))
            x -= .35*turn*sweep*eye
            if component in ('Fringe','Flyaways'):
                temple = 1/(1+exp((4.8-x)*1.52))
                y += temple*eye*max(0.,-4.1-y)*.56
                x += .29*eye*temple
        if component=='Flyaways':
            x+=.24*sin(.79*z+.15*y)
        if component=='Fringe':
            z+=.37*part
        if y > 0 and z < 154:
            x *= 1-.21*min(1,(154-z)*.28)*min(1,y*.24)
        if component == 'Scalp' and y > 2 and z < 153:
            z += 1.01*min(1,(153-z)/4.2)*min(1,(y-2)/2.4)
    return Vector((x,y,z))


def build():
    for name, construct in (("Scalp",cap),("Swept crown",swept),("Fringe",fringe),
                            ("Coiled bun",low_bun),("Flyaways",tendrils)):
        surface = Surface()
        construct(surface)
        surface.points = [fit_silhouette(name,p) for p in surface.points]
        colors = list(dict.fromkeys(surface.colors))
        palette = [kit.mat("Hair "+color,color,rough=0.64) for color in colors]
        obj = kit.mesh("Hair "+name, surface.points, surface.faces, palette)
        for face, color in zip(obj.data.polygons, surface.colors):
            face.material_index = colors.index(color)
