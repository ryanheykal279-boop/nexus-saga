"""Hana • battle cowl and mask. Tailored surfaces in centimetres, facing -Y."""
from math import cos, sin, pi, exp
from mathutils import Vector
from kit import mat, mesh, path, oval, PURPLE

# Each meridian starts at the opening and ends at the nape seam. The front
# projection of the brim changes quickly between crown and cheeks.
CUT = [
    [(0,-15.45,160.28), (0,-10.6,165.2), (0,-4.4,169.2), (0,2.8,170.8), (0,9.7,168.3), (0,11.8,165.8), (0,12.5,164.1)],
    [(2.9,-14.85,159.54), (3.3,-10.8,164.8), (3.7,-4.1,168.4), (3.9,2.9,170), (3.1,9.4,167.6), (2.4,11.7,164.1), (0,12.8,162.5)],
    [(5.6,-13.55,158.35), (5.8,-10.6,163.2), (6.1,-4.1,166.8), (6.5,2.6,167.9), (5.7,9.1,165.8), (4,12,162.0), (0,13.2,160.3)],
    [(8.7,-11.3,156.65), (8.6,-8.7,161.2), (8.4,-4.2,164.1), (8.8,2.6,165.5), (7.6,8.9,163.2), (5.3,12.0,159.9), (0,13.8,157.8)],
    [(10.6,-9.1,155.18), (10.3,-6.9,158.5), (10.1,-3.6,161.2), (10.4,2.3,162.4), (9.3,8.1,160.1), (6.2,11.6,157.8), (0,13.0,155.1)],
    [(11.6,-7.3,153.58), (11.6,-5.4,155.1), (11.8,-2.2,157), (11.4,2.8,158.6), (10.4,7.7,157.9), (6.8,11.7,155.1), (0,12.4,152.9)],
    [(11.45,-4.8,151.58), (11.8,-3.7,152.0), (11.4,-0.4,153.6), (11.9,3.8,155.0), (10.6,8.5,154.7), (6.2,11.6,152.5), (0,12.9,150.2)],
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
    bias = sign * min(1, u*.5) * min(1, 6-depth)
    wave = u + 0.5*cos(depth) - 0.39*depth + bias*0.16
    fold = (sin(3.9*wave) + 0.48*sin(6.7*wave)) * sin(depth*pi/6)
    fold *= 0.26 + 0.18*sin(u*0.6)**2
    fold += 0.11*cos(3*u + depth*1.5)*sin(min(u/4,1)*pi/2)
    fold *= (1 - max(0, (u-7)/4))
    # Compression under the temple and long re-entrant folds off the darts.
    # Taper at both cut edges so that both halves meet at the nape.
    def ridge(distance, width):
        x = distance / width
        return exp(-x*x) - .72*exp(-((x+.95)**2))

    crown = u - (1.1 + .82*depth + .09*bias)
    pinch = u - (5.5 + .64*depth + .2*bias)
    pleats = .55*ridge(crown, .56) + .34*ridge(crown-1.24, .42)
    pleats += .84*ridge(pinch, .66) + .64*ridge(pinch+1.8, .48)
    pleats += .52*ridge(u-8.6+.28*depth, .43)
    fold += pleats * min(u,1) * min(1,10-u) * min(1,depth*1.4,6-depth)
    # The top dart pulls the fabric inward along each side of the crown.
    # Raise one edge of that tuck and let its opposite edge fall into shade.
    pull = ridge(u-.85-.68*depth-bias*.2,.59)
    pull += .72*ridge(u-3.3+.58*depth-.35*bias,.70)
    gather = pull * min(1,u) * min(1,depth*1.8) * exp(-((depth-1.15)/1.35)**2)
    p.y -= 1.02*gather
    p.z += .67*gather
    weight = min(1.0, u/3.5)
    p.z += fold*(1-weight)
    p.x = sign*(p.x + weight*fold*sin((6-depth)*pi/8))
    p.y += 0.11*sin(depth*2.3 + u) + weight*fold*depth/6
    # Tuck the lower cuff under the stand collar instead of crossing it.
    tuck = min(1, max(0,(146-p.z)/3.8))
    p.x *= 1-.24*tuck
    p.y *= 1-.24*tuck
    return p


def _hood():
    cloth = mat("Cowl • twilight weave", PURPLE)
    lining = mat("Cowl • lining", "23182C")
    trim = mat("Cowl • worn edges", "74516F")
    thread = mat("Cowl • topstitch", "AD856F")
    shade = mat("Cowl • seam", "342237")
    turns = [i/3 for i in range(-30,31)]
    depth = [i/4 for i in range(25)]
    surface = [[_drape(u, v) for u in turns] for v in depth]
    # Sew both halves at the nape. The lining and folded returns share the
    # shell's edge loops. The brim uses a separate material, not an overlap.
    width = len(turns)
    verts, faces, slots = [], [], []

    def add_face(indices, slot):
        faces.append(indices)
        slots.append(slot)

    def shell(normals=None):
        grid = []
        for j, row in enumerate(surface):
            strip = []
            for i, p in enumerate(row):
                if j == len(depth)-1 and i > width//2:
                    strip.append(strip[width-1-i])
                    continue
                strip.append(len(verts))
                if normals is None:
                    verts.append(p)
                else:
                    # Offset along local cloth normals to keep both sides of
                    # the folded brim clear, even along diagonal creases.
                    offset = .4 - .15*max(0, (depth[j]-4)*.5)
                    verts.append(p-offset*normals[outer[j][i]].normalized())
            grid.append(strip)
            if j:
                for i in range(1,width):
                    quad = (grid[j-1][i-1],grid[j-1][i],strip[i],strip[i-1])
                    add_face(quad[::-1] if normals else quad, int(bool(normals)))
        return grid

    outer = shell()
    normals = [Vector() for v in verts]
    for q in faces:
        a,b,c,d = (verts[i] for i in q)
        n = (c-a).cross(d-b).normalized()
        for i in q:
            normals[i] += n
    inner = shell(normals)
    for i in range(1,width):
        add_face((outer[0][i],outer[0][i-1],inner[0][i-1],inner[0][i]),2)
    for j in range(1,len(depth)):
        for i in (0,-1):
            q = (outer[j-1][i], outer[j][i], inner[j][i], inner[j-1][i])
            add_face(q if i==0 else q[::-1],1)
    obj = mesh("Cowl | bias-cut outer and lining", verts, faces, [cloth,lining,trim])
    obj.data.polygons.foreach_set("material_index",slots)
    brim = set(inner[0])
    for e in obj.data.edges:
        if max(e.vertices)<width or all(v in brim for v in e.vertices):
            e.use_edge_sharp = True

    # Interpolate on the actual cloth grid so darts follow each pleat.
    def stitch(u, v, lift=0):
        x, y = 3*u+30, 4*v
        i, j = min(int(x),width-2), min(int(y),len(depth)-2)
        a = surface[j][i].lerp(surface[j][i+1],x-i)
        b = surface[j+1][i].lerp(surface[j+1][i+1],x-i)
        n = (surface[j][i+1]-surface[j][i]).cross(b-a).normalized()
        return a.lerp(b,y-j)+n*lift

    def welt(*args, **kwargs):
        # Ends tuck into the neighbouring seam. Avoid duplicate curve caps.
        path(*args, **kwargs).data.use_fill_caps = False

    welt("Cowl | piping", surface[0], shade, .082, resolution=1)
    welt("Cowl | rim", [stitch(u, .086, .02) for u in turns], trim, .055, resolution=1)
    welt("Cowl | crown seam", [stitch(0,v) for v in depth], shade, .055, resolution=1)
    welt("Cowl | nape seam", surface[-1][30:], shade, .062, resolution=1)
    # A single mesh of recessed thread segments avoids 50 tiny curve objects.
    thread_verts, thread_faces = [], []
    for sign in (-1,1):
        for n in range(26):
            a = sign*(n*.35+.1)
            b = a+sign*.17
            k = len(thread_verts)
            for u in (a,b):
                for v in (.235,.265):
                    thread_verts.append(stitch(u,v,.034))
            q = (k,k+2,k+3,k+1)
            thread_faces.append(q if sign>0 else q[::-1])
        for offset, slot, radius in ((0,shade,.067),(-.075,trim,.037)):
            dart = [stitch(sign*(2.8+.45*v+offset),v,.035) for v in depth]
            welt("Cowl | dart", dart, slot, radius, resolution=2)
    mesh("Cowl | running stitches", thread_verts, thread_faces, thread, smooth=False)


def _helm():
    # Black seals fill the space under the cheek returns.
    seal = mat("Mask • soft seals", "100E17", rough=0.88)
    plate = mat("Mask • tempered charcoal", "514754", metal=0.16, rough=0.51)
    jaw = mat("Mask • jaw return", "2F2838", metal=0.22, rough=0.42)
    edge = mat("Mask • honed edge", "776571", metal=0.34, rough=0.37)
    brow = mat("Mask • visor housing", "201A24", metal=0.15, rough=0.42)
    bronze = mat("Mask • copper rim", "975334", metal=0.46)
    amber = mat("Visor • amber", "FF7306", glow=2.9)
    light = mat("Visor • luminous core", "FFD276", glow=5.2)
    umber = mat("Visor • reflected amber", "593221")
    oval("Mask | cranium", (0,0.7,158.0), (7.63,8.3,9.35), seal, seg=32, rings=18)
    oval("Mask | neck", (0,0.2,144.3), (4.85,5.25,10.7), seal, seg=24, rings=14)
    oval("Mask | throat gasket", (0,-1.25,151.7), (5.88,6.32,4.55), seal, seg=24, rings=12)

    # Keep the segmented cheek shape of the original shell but seat each
    # chamfer, visor strip and hinge on shared vertices. No stacked strips
    # that would flicker or obscure the light channel at grazing angles.
    lower = [
        [(0,-8.75,146.1),(2.7,-7.97,146.96),(4.65,-6.54,147.76),(6.1,-4.11,148.87),(6.8,-1.25,150.18)],
        [(0,-9.43,147.02),(3.03,-8.51,147.91),(5.17,-6.9,148.65),(6.44,-4.21,149.76),(7.19,-1.28,151.10)],
        [(0,-10.95,151.24),(3.73,-9.66,152.09),(5.83,-7.97,153.11),(7.56,-5.39,154.02),(8.2,-1.18,155.4)],
        [(0,-11.18,152.48),(3.84,-9.79,153.48),(6.18,-7.81,154.72),(7.66,-5.1,155.75),(8.33,-1.1,156.36)],
    ]
    lower = [[Vector((x*width, y, z+lift*min(x/4,1))) for x,y,z in row]
             for row,width,lift in zip(lower,[.82,.87,.94,.96],[1.24,.8,.32,0])]
    underside = [Vector((x*.80,y*.56,z-.06)) for x,y,z in lower[0]]
    forehead = [
        [(0,-11.04,157.1),(3.7,-9.64,158.77),(6.6,-7.01,160.17),(7.9,-3.18,160.54),(8.08,-1,161)],
        [(0,-9.75,161.5),(3.3,-8.65,162.5),(6.5,-6.52,162.51),(7.51,-3,162.4),(7.6,-1,162.45)],
        [(0,-6.45,165.3),(3.3,-5.51,165.8),(5.52,-4.85,165.7),(6.72,-3.1,164.5),(6.88,-1,164.48)]
    ]
    # Interpose intermediate sections on each side of the V. The
    # luminous core broadens just under each brow before tapering to a point.
    def divide(row):
        row = list(map(Vector,row))
        return [pt for a,b in zip(row,row[1:]) for pt in (a,a.lerp(b,.5))]+row[-1:]

    slit = [(0,-11.64,154.03),(1.84,-10.89,154.81),(3.7,-10.05,155.81),
            (5.1,-8.91,156.56),(6.49,-7.76,157.21),(7.15,-6.57,157.67),
            (7.7,-5.3,158.06),(8,-3.13,158.32),(8.17,-1.09,158.5)]
    taper = [.8,.86,1.27,.82,.52,.2,.07,.05,.05]
    layers = []
    materials = [seal,plate,jaw,edge,brow,umber,bronze,amber,light]
    def layer(points, slot):
        layers.append((points,slot))

    layer(divide([(x*.5,-.2,z+.12) for x,y,z in underside]),0)
    layer(divide(underside),0)
    layer(divide(lower[0]),0)
    layer(divide([a.lerp(b,.16) for a,b in zip(*lower[:2])]),2)
    for ring in lower[1:]:
        layer(divide(ring),1)
    layer(divide([(x,y+.056,z+.115) for x,y,z in lower[-1]]),3)
    layer(divide([(x,y+.265,z+.13) for x,y,z in lower[-1]]),0)
    for width, inset, slot in ((-.68,.1,0),(-.405,.007,5),(-.23,0,6),(-.067,-.05,7),
                               (.067,-.05,8),(.23,0,7),(.405,.007,6),(.68,.1,5)):
        layer([(x,y+inset,z+width*t) for (x,y,z),t in zip(slit,taper)],slot)
    for ring in forehead:
        layer(divide(ring),4)

    # A narrow chamfer on the central ridge catches the key light. Taper
    # the outer cheek joint from the jaw back toward the temple.
    sections = []
    for j,(row,slot) in enumerate(layers):
        a,b,c,d,e,f,g,h,i = map(Vector,row)
        chamfer = a.lerp(b, .044 if j<9 else .08)
        if 2<=j<=7:
            chamfer.y -= .052
        joint = e.lerp(f, .055)
        if 4<=j<=6:
            joint.y += .10
        sections.append(([a,chamfer,b,c,d,e,joint,f,g,h,i],slot))
    layers = sections
    half = len(layers[0][0])-1
    width = half*2+1
    vertices, faces, slots = [], [], []
    for j,(row,slot) in enumerate(layers):
        vertices.extend([(-x,y,z) for x,y,z in row[:0:-1]]+row)
        if not j:
            continue
        for i in range(width-1):
            a = (j-1)*width+i
            faces.append((a,a+1,a+1+width,a+width))
            col = int(abs(i+.5-half))
            m = slot
            if slot == 1 and col>=6:
                m = 2
            if slot == 1 and col==5:
                m = 0
            if slot == 1 and col==0:
                m = 3
            if 9<=j<=16 and col>=8:
                m = 0
            slots.append(m)

    obj = mesh("Mask | pressed jaw and recessed visor",vertices,faces,materials)
    obj.data.polygons.foreach_set("material_index",slots)
    for e in obj.data.edges:
        a,b = sorted(e.vertices)
        # Keep the cheek turns and brow line sharp without triangulated facets.
        if a//width == b//width:
            e.use_edge_sharp = a//width not in (5,18)
        else:
            e.use_edge_sharp = abs(a%width-half) in (0,1,3,5,6,8)


def build():
    _helm()
    _hood()
