"""Hana • battle cowl and mask. Draft surfaces in centimetres, facing -Y."""
from math import cos, sin, pi
from mathutils import Vector
from kit import mat, mesh, path, oval, PURPLE

# Each meridian starts at the opening and ends at the nape seam. The front
# projection of the brim changes quickly between crown and cheeks.
CUT = [
    [(0,-15.8,160.7), (0,-10.6,165.2), (0,-4.4,169.2), (0,2.8,170.8), (0,9.7,168.3), (0,11.8,165.8), (0,12.5,164.1)],
    [(2.9,-15.2,160.1), (3.3,-10.8,164.8), (3.7,-4.1,168.4), (3.9,2.9,170), (3.1,9.4,167.6), (2.4,11.7,164.1), (0,12.8,162.5)],
    [(5.6,-14.0,158.9), (5.8,-10.6,163.2), (6.1,-4.1,166.8), (6.5,2.6,167.9), (5.7,9.1,165.8), (4,12,162.0), (0,13.2,160.3)],
    [(8.7,-11.8,157.2), (8.6,-8.7,161.2), (8.4,-4.2,164.1), (8.8,2.6,165.5), (7.6,8.9,163.2), (5.3,12.0,159.9), (0,13.8,157.8)],
    [(10.6,-9.7,155.5), (10.3,-6.9,158.5), (10.1,-3.6,161.2), (10.4,2.3,162.4), (9.3,8.1,160.1), (6.2,11.6,157.8), (0,13.0,155.1)],
    [(11.9,-7.7,153.6), (11.6,-5.4,155.1), (11.8,-2.2,157), (11.4,2.8,158.6), (10.4,7.7,157.9), (6.8,11.7,155.1), (0,12.4,152.9)],
    [(11.9,-5.2,151.5), (11.8,-3.7,152.0), (11.4,-0.4,153.6), (11.9,3.8,155.0), (10.6,8.5,154.7), (6.2,11.6,152.5), (0,12.9,150.2)],
    [(10.4,-4.0,149.6), (10.5,-2.5,149.9), (10.7,0.6,150.1), (10.8,4.2,151), (9.3,8.6,151), (6.6,11.8,149.6), (0,13.3,147.4)],
    [(8.9,-4.6,147.5), (9.6,-2.4,147.3), (9.1,0.4,147.8), (10.2,3.7,148), (9.0,8,148.7), (5.8,11.1,146.9), (0,12.4,145)],
    [(7.4,-5.8,145.3), (8,-2.9,145.1), (8.3,0.0,145.8), (9,4.6,146.1), (7.3,7.6,145.3), (4.9,10.2,144.4), (0,10.7,142.7)],
    [(4.4,-5.1,142.4), (6,-2.8,142.3), (7,0,142.7), (7,4.4,142.4), (5.7,6.5,142), (4,7.5,141.7), (0,8,141.2)],
]
CUT = [[Vector(v) for v in row] for row in CUT]


def _spline(points, t):
    i = min(int(t), len(points)-2)
    u = t - i
    a, b, c, d = points[max(0, i-1)], points[i], points[i+1], points[min(i+2, len(points)-1)]
    return b + 0.5*u*((c-a) + u*((2*a-5*b+4*c-d) + u*(-a+3*b-3*c+d)))


def _drape(turn, depth):
    u = abs(turn)
    sign = 1 if turn >= 0 else -1
    p = _spline([_spline(row, depth) for row in CUT], u)
    # Long diagonal ridges on bias-cut cloth between brow and nape.
    wave = u + 0.5*cos(depth) - 0.39*depth + sign*0.16
    fold = (sin(3.9*wave) + 0.48*sin(6.7*wave)) * sin(depth*pi/6)
    fold *= 0.26 + 0.18*sin(u*0.6)**2
    fold += 0.11*cos(3*u + depth*1.5)*sin(min(u/4,1)*pi/2)
    fold *= (1 - max(0, (u-7)/4))
    weight = min(1.0, u/3.5)
    p.z += fold*(1-weight)
    p.x = sign*(p.x + weight*fold*sin((6-depth)*pi/8))
    p.y += 0.11*sin(depth*2.3 + u) + weight*fold*depth/6
    return p


def _surface(name, rows, material, smooth=False, reverse=False, **kwargs):
    width = len(rows[0])
    faces = []
    for j in range(len(rows)-1):
        for i in range(width-1):
            k = j*width+i
            quad = (k,k+1,k+width+1,k+width)
            faces.append(quad[::-1] if reverse else quad)
    return mesh(name, [p for row in rows for p in row], faces, material, smooth=smooth, **kwargs)


def _hood():
    cloth = mat("Cowl • twilight weave", PURPLE)
    lining = mat("Cowl • lining", "23182C")
    trim = mat("Cowl • worn edges", "74516F")
    thread = mat("Cowl • topstitch", "B58D76")
    shade = mat("Cowl • seam", "342237")
    turns = [i/3 for i in range(-30,31)]
    depth = [i/4 for i in range(25)]
    surface = [[_drape(u, v) for u in turns] for v in depth]
    _surface("Cowl | bias-cut outer", surface, cloth, True)

    def inside(p):
        return Vector((p.x*0.968, p.y*0.976, 155+(p.z-155)*0.972))

    lining_rows = [[inside(p) for p in row] for row in surface]
    _surface("Cowl | deep hood lining", lining_rows, lining, True, True)
    _surface("Cowl | rolled edge", [lining_rows[0], surface[0]], trim, True)
    _surface("Cowl | lower return", [surface[-1], lining_rows[-1]], shade, True)
    path("Cowl | piping", surface[0], shade, 0.082, resolution=2)
    path("Cowl | rim", [_drape(u, 0.1) for u in turns], trim, 0.062, resolution=2)
    path("Cowl | crown seam", [_drape(0,v) for v in depth], shade, 0.065, resolution=2)
    path("Cowl | nape seam", surface[-1][30:], shade, 0.062, resolution=2)
    # Two small loops of stitching per meridian.
    for sign in (-1,1):
        for n in range(25):
            a = sign*(n*0.36+0.13)
            b = a+sign*0.16
            path("Cowl | stitch", [_drape(a,0.27), _drape(b,0.27)], thread, 0.032, resolution=1)
        dart = []
        for v in depth[:-2]:
            point = _drape(sign*(2.8+0.45*v), v)
            normal = Vector((point.x,point.y,point.z-155)).normalized()
            dart.append(point+0.032*normal)
        path("Cowl | dart", dart, shade, 0.076, resolution=2)


def _helm():
    # A continuous black pressure seal, visible between the independent plates.
    seal = mat("Mask • soft seals", "100E17", rough=0.88)
    plate = mat("Mask • tempered charcoal", "49404D", metal=0.28, rough=0.41)
    jaw = mat("Mask • jaw return", "2F2838", metal=0.22, rough=0.42)
    edge = mat("Mask • honed edge", "776571", metal=0.34, rough=0.37)
    brow = mat("Mask • visor housing", "211D2A", metal=0.27, rough=0.36)
    bronze = mat("Mask • copper rim", "AE6338", metal=0.52)
    amber = mat("Visor • amber", "FF740B", glow=3.8)
    light = mat("Visor • luminous core", "FFE591", glow=5.3)
    oval("Mask | cranium", (0,0.7,158.0), (7.96,8.6,9.6), seal, seg=32, rings=18)
    oval("Mask | neck", (0,0.2,144.3), (4.85,5.25,10.7), seal, seg=24, rings=14)
    oval("Mask | throat gasket", (0,-1.25,151.7), (5.88,6.32,4.55), seal, seg=24, rings=12)

    # Ears-to-chin sectional radii, projecting a narrow ridge down the middle.
    # Columns from the front centreline to the temple.
    shell = [
        [(0,-8.0,146.7),(2.1,-6.6,147.8),(3.4,-4.7,149.2),(4.7,-2.4,150.5),(5.2,0,151.5)],
        [(0,-9.3,149.2),(2.4,-7.45,149.9),(4.3,-5.4,151.1),(5.3,-3.5,152.0),(5.9,0,152.7)],
        [(0,-10.26,152.25),(3.4,-8.12,153.25),(5.7,-5.92,154.8),(6.9,-3.1,155.3),(7.65,0,155.5)],
        [(0,-11.56,153.95),(3.7,-9.97,155.86),(6.9,-7.34,157.67),(7.6,-5.4,157.95),(8.1,0,159)],
        [(0,-9.7,160.3),(3.7,-8.8,161),(6.3,-6.3,161.3),(7.3,-3.9,161.6),(7.5,0,162)],
        [(0,-6.4,164.3),(3.7,-5.15,164.6),(5.3,-4.2,164.9),(5.8,-2.4,165.3),(5.9,0,165.3)]
    ]
    _surface("Mask | under-visor", [
        [(-x,y,z) for x,y,z in row[:0:-1]] + row for row in shell], seal)
    for side in (-1,1):
        def panel(name, rows, material, **options):
            points = [[(side*x, y, z) for x,y,z in row] for row in rows]
            return _surface("Mask | " + name, points, material, reverse=side == -1, **options)

        # Angled shell wrapping into the jaw. Edge strips are actual chamfers.
        lower = [
            [(0.035,-8.75,146.1),(2.7,-7.97,146.96),(4.65,-6.54,147.76),(6.1,-4.11,148.87),(6.8,-1.25,150.18)],
            [(0.035,-9.43,147.02),(3.03,-8.51,147.91),(5.17,-6.9,148.65),(6.44,-4.21,149.76),(7.19,-1.28,151.10)],
            [(0.035,-10.95,151.24),(3.73,-9.66,152.09),(5.83,-7.97,153.11),(7.56,-5.39,154.02),(8.2,-1.18,155.4)],
            [(0.035,-11.18,152.48),(3.84,-9.79,153.48),(6.18,-7.81,154.72),(7.66,-5.1,155.75),(8.33,-1.1,156.36)],
        ]
        # Pronounced taper in the front view, with a continuous return to the neck below.
        lower = [[(x*width, y, z+lift*min(x/4,1)) for x,y,z in row]
                 for row,width,lift in zip(lower,[0.82,0.87,0.94,0.96],[1.24,0.8,0.32,0])]
        underside = [(x*0.80,y*0.56,z-0.06) for x,y,z in lower[0]]
        panel("under chin", [[(x*0.5,-0.2,z+0.12) for x,y,z in underside], underside, lower[0]], seal)
        panel("jaw bell", lower, plate, solid=0.13)
        panel("jaw edge", [lower[-1],[(x,y-0.02,z+0.105) for x,y,z in lower[-1]]], edge)
        panel("hinge", [
            [(3.82,-6.63,148.81),(5.45,-3.95,149.78),(6.33,-1.22,151.01)],
            [(4.78,-6.9,149.7),(6.27,-4.34,150.61),(7.2,-0.85,151.83)],
            [(6.02,-7.89,154.49),(7.46,-5.15,155.53),(8.14,-1.15,156.11)]], jaw, solid=0.085)

        panel("brow", [
            [(0,-11.42,154.25),(3.7,-9.92,156.17),(6.9,-7.3,157.99),(8.1,-3.18,159.05)],
            [(0,-11.04,157.1),(3.7,-9.64,158.77),(6.6,-7.01,160.17),(7.9,-3.18,160.54)],
            [(0,-9.75,161.5),(3.3,-8.65,162.5),(6.5,-6.52,162.51),(7.51,-3.0,162.4)],
            [(0,-6.45,165.3),(3.3,-5.51,165.8),(5.52,-4.85,165.7),(6.72,-3.1,164.5)]
        ], brow)
        slit = [(0,-11.64,154.03),(1.84,-10.89,154.88),(3.7,-10.05,155.94),(5.6,-8.63,157.01),(6.99,-7.44,157.71),(7.7,-5.77,158.21)]
        def band(width, inset, material, tag):
            rows = [[(x, y + inset, z + sign * width * taper)
                     for (x,y,z), taper in zip(slit,[0.71,0.96,1.06,0.81,0.43,0.03])]
                    for sign in (-1,1)]
            panel(tag, rows, material)
        panel("light channel", [
            [(x, y + 0.14, z + 0.035) for x,y,z in lower[-1]],
            [(0,-11.45,154.02),(3.7,-9.82,155.9),(5.83,-8.03,157.15),(7.75,-5.4,158.3),(8.21,-1.2,158.7)]
        ], seal)
        band(0.474,0.04,bronze,"fillet")
        band(0.295,0,amber,"light well")
        band(0.104,-0.04,light,"high beam")


def build():
    _helm()
    _hood()
