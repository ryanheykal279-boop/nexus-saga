"""Hana's shared field trousers, ribbed gaiters and laced leather boots, in cm.

The torso module supplies the overlapping belt and long wrap tails. Each leg
is a shaped cloth shell. The fullness at the shins is gathered above the ankle
and cut on a diagonal below the knee, as in the costume detail sheet.
"""
import bpy
import bmesh
from math import sin, cos, pi, tau, exp, copysign
from mathutils import Vector
from kit import mat, mesh


def _section(levels, z):
    """Interpolate a table of tailored cross sections."""
    for first, second in zip(levels, levels[1:]):
        if z <= second[0]:
            weight = max(0.0, (z - first[0]) / (second[0] - first[0]))
            return [a + (b - a) * weight for a, b in zip(first[1:], second[1:])]
    return levels[-1][1:]


def _surface(name, rings, material, wrap=True, cap=False, flip=False, smooth=True):
    count = len(rings[0])
    vertices = [p for ring in rings for p in ring]
    polygons = []
    for j in range(len(rings) - 1):
        for i in range(count if wrap else count-1):
            a, b = j*count+i, j*count+(i+1) % count
            polygons.append((a, b, b+count, a+count))
    if cap:
        polygons.extend([tuple(reversed(range(count))), tuple(range(len(vertices)-count, len(vertices)))])
    if flip:
        polygons = [poly[::-1] for poly in polygons]
    return mesh(name, vertices, polygons, material, smooth=smooth)


def _cord(name, segments, material, width, sides=5):
    """Thin leather laces, piping and short stitches in one mesh per finish."""
    vertices, faces = [], []
    for poly in segments:
        poly = [Vector(p) for p in poly]
        closed = (poly[0]-poly[-1]).length < .0001
        if closed:
            poly = poly[:-1]
        first = len(vertices)
        previous = None
        for j, p in enumerate(poly):
            if closed:
                axis = poly[(j+1) % len(poly)] - poly[j-1]
            else:
                axis = poly[min(len(poly)-1, j+1)] - poly[max(0,j-1)]
            axis.normalize()
            if previous is None:
                previous = Vector((1,0,0)) if abs(axis.x) < 0.94 else Vector((0,0,1))
            tangent = (previous - previous.dot(axis) * axis).normalized()
            binormal = axis.cross(tangent)
            previous = tangent
            start = len(vertices)
            for i in range(sides):
                theta = tau*i/sides
                vertices.append(Vector(p) + width*(tangent*cos(theta)+binormal*sin(theta)))
                if j:
                    a, b = start+i, start+(i+1)%sides
                    faces.append((a-sides,b-sides,b,a))
        if closed:
            # Weld the final ring to the closest oriented side at the seam.
            last = len(vertices)-sides
            shift = min(range(sides),key=lambda i:(vertices[first+i]-vertices[last]).length)
            for i in range(sides):
                faces.append((last+i,last+(i+1)%sides,
                              first+(i+shift+1)%sides,first+(i+shift)%sides))
    return mesh(name, vertices, faces, material)


def _power(v, k):
    return copysign(abs(v)**k, v)


def _cloth(side, fabric, seam, rib):
    # z, offset from midline, movement in depth, half-width, half-depth
    levels = [
        (28.1, 12.8, 0.5, 5.1, 5.5), (29.3, 12.7, 0.5, 6.4, 6.5),
        (31.8, 12.6, 0.5, 8.13, 8.22), (34.8, 12.3, 0.6, 8.3, 8.3),
        (38, 11.9, 0.4, 7.6, 8.2), (42, 11.7, 0, 7.8, 8.2),
        (46, 11.6,-0.7, 7.65, 8.3), (49.6,11.1,-1, 8.2, 8.5),
        (54, 10.7,-0.5, 8.15, 8.4), (59,10.3,0,8.0,8.55),
        (68, 9.5,0,8.1,9.1), (76, 8.6,0,8.1,9.2), (78,8.1,0,8.1,9.5),
        (83, 8,0.35,8,10.7), (89,8,0.5,8,11.5), (94,7.4,0.4,7.4,10.4),
        (101,6,0,6,9),
    ]
    # Folding a ridge into a valley avoids the radial silhouette of a hose.
    def cloth_point(z, a, bias=0):
        x, y, rx, ry = _section(levels, z)
        phase = 0.28 * side
        long = sin(4*a + 0.09*z + phase) * 0.027 + sin(7*a - 0.105*z) * 0.025
        gather = sin(9*a + 0.31*z + phase) * 0.052 * exp(-((z-31.0)/5)**2)
        delta = long + gather
        for height, slope, skew, radius, strength in [
            (32.3, -2.4, 0.9, 1.65, 0.107),
            (36.7, 4.6, -0.9, 1.4, 0.107),
            (42.2, -5.5, 1.2, 1.4, 0.145),
            (48.2, 5, -0.9, 1.7, 0.158),
            (55.3, -7.1, 1.7, 1.9, 0.156),
            (64.2, 10, -0.9, 2.0, 0.14),
            (71, -10.8, 2.1, 2.4, 0.056),
        ]:
            d = (z-height-slope*sin(a+phase)-skew*cos(a*2)-phase*2)/radius
            delta += strength*(exp(-d*d) - 0.95*exp(-((d-1.12)/0.86)**2))
        delta *= min(1.0, max(0, (89-z)/12))
        delta = max(-0.23,min(0.156,delta))
        width = rx * (1+delta)
        depth = ry * (1+delta)
        if z >= 56:
            slack = max(0,1-(z-56)/11)
            width = min(width, rx+.47+.75*slack)
            depth = min(depth, ry+.43+.75*slack)
            tuck = exp(-((sin(a-0.22+z*0.051)-0.25)/0.19)**2)*exp(-((z-66)/14.6)**2)
            width -= tuck*0.88
            depth -= tuck*1.25
        if sin(a) < 0 and z <= 77:
            width = min(x, width)
        xx = x + (width + bias)*sin(a)
        yy = y - (depth + bias)*cos(a)
        # Transition the two lobes into matching half-ellipses at the hip.
        if z >= 77:
            t = min(1, (z-77)/7)
            front_angle = (a + pi/2)/2
            xx = (1-t)*xx + t*(x+rx+bias)*sin(front_angle)
            yy = (1-t)*yy + t*(y - (ry+bias)*cos(front_angle))
            if abs(cos(a)) < 1e-6 and sin(a) < 0:
                xx = 0.0
        return (side*xx, yy, z)

    angles = [-pi/2 + tau*i/30 for i in range(31)]
    zs = [28.1 + 0.8*i for i in range(37)] + [58,59,60,61.5,63,65,67,69,72,75,77,79,81,84,89,94,101]
    rings = [[cloth_point(z, a) for a in angles] for z in zs]
    # Inner edges bifurcate at the crotch. The upper open edges meet the other leg.
    leg = _surface("Harem trouser • bias folds", rings, fabric, wrap=False, flip=side<0)
    # Trace the same longitudinal cut line as the cloth to keep the seam attached.
    _cord("Outer trouser seam", [[cloth_point(z,pi/2,0.024) for z in zs]], seam, 0.071)
    # Ribbing is sculpted into the elastic rather than laid out as separate cylinders.
    cuff = []
    for height, radius in [(22.8,4.55),(23.6,4.96),(27.7,5.28),(28.6,5.39),(29.8,5.47)]:
        ring = []
        for i in range(72):
            angle = tau*i/72
            r = radius - (0.162 if i%3 == 0 else 0)
            ring.append((side*(13.25 - 0.07*(height-22))+r*sin(angle),
                         0.28-1.04*r*cos(angle),height))
        cuff.append(ring)
    _surface("Gathered rib knit",cuff,rib,smooth=False)
    return leg


def _boot(side, masked):
    yaw = side*0.172
    def world(x,y,z):
        return Vector((side*13.3+cos(yaw)*x-sin(yaw)*y, sin(yaw)*x+cos(yaw)*y, z))

    upper = mat("Leather • combat" if masked else "Leather • umber", "473236" if masked else "503632", 0.03, 0.75)
    counter = mat("Leather • combat yoke" if masked else "Leather • burnished", "58403B" if masked else "624236", 0.06, 0.62)
    welt = mat("Boot • welt", "92664C", 0.05, 0.7)
    rubber = mat("Boot • vulcanised", "211D26", 0, 0.82)
    edge = mat("Boot • edge", "392B2A")
    metal = mat("Boot • eyelets", "B08153", 0.58, 0.43)
    wax = mat("Boot • tactical lace" if masked else "Boot • waxed lace", "996041" if masked else "A06F4F", 0.1, 0.58)

    # The last has a broad, offset toe, a narrow waist and a rolled heel.
    # z, half-width, toe end, heel end, superellipse exponent
    levels = [
        (2.2,5.6,-18,6.2,0.67), (3.0,5.72,-17.95,6.2,0.66),
        (3.7,5.65,-17.9,6.15,0.67), (4.7,5.52,-17.55,6.05,0.68),
        (5.4,5.35,-16.95,6.0,0.69), (5.9,5.11,-15.65,5.94,0.72),
        (6.55,4.97,-12.1,5.86,0.78), (7.15,4.78,-10.15,5.8,0.86),
        (8.2,4.6,-8.25,5.7,0.91),(10,4.4,-6.3,5.5,0.96),
        (11.7,4.54,-5.3,5.55,0.99),(13.5,4.38,-5.03,5.33,0.97),
        (15,4.65,-5.12,5.62,0.95),(16.7,4.64,-5.27,5.52,0.96),
        (19,4.89,-5.56,5.81,0.95),(21.5,5.05,-5.69,6.04,0.97),
        (23.6,5.22,-5.65,5.97,0.98),(24.2,5.17,-5.52,5.96,0.98)
    ]

    def skin(z,a,margin=0):
        w, fore, aft, exponent = _section(levels,z)
        flex = 0.16*sin(z*1.52 + 2.2*sin(a))*exp(-((z-13.6)/3.8)**2)
        radius = w+margin+flex
        x = radius*_power(sin(a),exponent)
        y = (aft+fore)/2 - ((aft-fore)/2+margin+flex)*_power(cos(a),exponent)
        if z < 8:
            x *= 1 - 0.18*exp(-((y+1)/5.2)**2) * min(1, (8-z)/3.0)
            x -= side * 0.42*exp(-((y+14.5)/5)**2)
        return world(x,y,z)

    def foot_ring(z,extra,arch=0):
        row=[]
        for i in range(32):
            p = skin(2.6,tau*i/32,extra)
            y = p.y
            p.z = z + max(0,-y-12)**2*0.018 + arch*exp(-((y+3.7)/3.1)**2)
            row.append(p)
        return row

    _surface("Boot • shaped sole", [foot_ring(z,w,arch) for z,w,arch in [
        (0.58,0.08,0.74),(0.82,0.32,0.74),(2.15,0.42,0.23),(2.42,0.23,0.05)]],rubber,cap=True)
    _surface("Boot • laminated welt", [foot_ring(z,w) for z,w in [
        (2.32,0.26),(2.47,0.42),(2.69,0.38),(2.85,0.26)]],welt,cap=True)
    _surface("Boot • fitted upper", [[skin(row[0],tau*i/32) for i in range(32)] for row in levels],
             upper, cap=True)
    # Independent sole blocks follow the raised toe arc.
    for y,w in [(-15.6,3.93),(-13.45,5.03),(-11.22,5.56),(-8.95,5.63),
                (-6.85,5.5),(-0.75,4.88),(1.48,4.81),(3.69,4.47),(5.26,3.36)]:
        h = max(0,-y-12)**2 * 0.019
        length = 0.58 if y>4 else 0.92
        tread = []
        for z,scale in [(h,0.95),(1.04+h,1.0)]:
            tread.append([world(scale*x,y+scale*b*length,z) for x,b in [
                (-w,-0.6),(-w*0.86,-1),(0,-0.67),(w*0.86,-1),(w,-0.6),
                (w,0.6),(w*0.84,1),(0,0.68),(-w*0.84,1),(-w,0.6)]])
        _surface("Boot • lug",tread,rubber,cap=True,smooth=False)

    stitches, piping, eyelets, cords = [], [], [], []
    for s in (-1,1):
        # Separate leather quarters. The seam curves around the heel and meets the band.
        def side_panel(t,u,bias):
            z = 3.05 + t*(18.9 - 8.65*max(0,u-0.72)/0.28)
            a0 = 0.39 + 0.85*max(0,1-t*3.2)
            a1 = 2.95
            return skin(z, s*(a0+(a1-a0)*u), bias)
        _surface("Boot • leather quarters", [[side_panel(t/28,i/12,0.215) for i in range(13)]
                  for t in range(29)], counter,wrap=False,flip=s<0)
        for u in (0,0.74):
            piping.append([side_panel(t/28,u,0.255) for t in range(29)])
            for j in range(18):
                stitches.append([side_panel((j+q)/18,u+0.033,0.292) for q in (0,0.6)])

        # Dark lace-facing strips and dual rows of stitching.
        def guard(t,u,bias):
            return skin(7.2 + 14.0*t, s*(0.32 + 0.37*u), bias)
        _surface("Boot • lace facing",[[guard(j/20,i/3,0.285) for i in range(4)]
                      for j in range(21)],upper,wrap=False,flip=s<0)
        piping.append([guard(t/25,1,0.31) for t in range(26)])
        for i in range(16):
            stitches.append([guard((i+q)/16,0.8,0.38) for q in (0,0.6)])

        def hole(z,extra=0):
            return skin(z,s*0.465,extra+0.30)
        heights=[7.12,8.52,10.15,12.26,14.35,16.52,18.71,20.82,22.96]
        for j, z in enumerate(heights):
            center = hole(z,0.085)
            right = (skin(z,s*0.52) - skin(z,s*0.41)).normalized()
            up = (hole(z+0.14)-hole(z-0.14)).normalized()
            eyelets.append([center + 0.38*(right*cos(tau*i/8) + up*sin(tau*i/8)) for i in range(9)])
            if j:
                lace=[]
                for i in range(6):
                    t=i/5
                    h=z*t + heights[j-1]*(1-t)
                    lace.append(skin(h,s*0.465*(2*t-1),0.48+(0.18+0.17*s)*sin(t*pi)))
                cords.append(lace)

    def heel(t,u,bias):
        a = pi + (u - 0.5)*3.10
        z = 3.4 + t*(7.3 + 2.3*sin(pi*u) - 4.4*(2*u-1)**2)
        return skin(z,a,bias)
    _surface("Boot • heel counter",[[heel(t/10,i/18,0.37) for i in range(19)]
                  for t in range(11)],upper,wrap=False)
    piping.append([heel(1,i/24,0.39) for i in range(25)])
    for i in range(28):
        stitches.append([heel(0.935,(i+q)/28,0.45) for q in (0,0.5)])
    # Rear stay bridges the gap between both quarters and overlaps the counter.
    def stay(t,u):
        z = 3.25 + 18*t
        half_angle = .264 + .14*exp(-((z-5)/3.5)**2)
        return skin(z,pi+(u*2-1)*half_angle,.46-.20*t)
    _surface("Boot • rear stay",[[stay(t/24,u/4) for u in range(5)]
              for t in range(25)],counter,wrap=False)
    for u in (.08,.92):
        piping.append([stay(t/24,u) for t in range(25)])
        for i in range(20):
            stitches.append([stay((i+q)/20,.16+.68*u)+Vector((0,.055,0)) for q in (0,.6)])

    # Rolled collar, strap and a stitched toe.
    _surface("Boot • ankle strap",[[skin(z,tau*i/28,off) for i in range(28)]
              for z,off in [(20.92,0.05),(21.07,0.27),(21.28,0.34),(23.5,0.37),(23.78,0.12)]],upper)
    for z in (21.19,23.54):
        piping.append([skin(z,tau*i/32,0.38) for i in range(33)])
    for i in range(40):
        stitches.append([skin(23.15,tau*(i+q)/40,0.41) for q in (0,0.55)])
    piping.append([skin(3.16,tau*i/36,0.05) for i in range(37)])
    for i in range(57):
        stitches.append([skin(3.38,tau*(i+q)/57,0.19) for q in (0,0.55)])

    # Rounded toe cap seam following a stitched arc over the last.
    def toe(t,bias):
        a = (t-0.5)*2.52
        z = 3.3 + 3.04 * (1 - (t*2-1)**4)
        return skin(z,a,bias)
    piping.append([toe(i/48,0.09) for i in range(49)])
    for i in range(28):
        stitches.append([toe((i+q)/28,0.18) + Vector((0,-0.16,-0.035)) for q in (0,0.5)])

    # The knot sits above the upper cross, with short loose ends over the instep.
    anchor = skin(21.4,0,0.73)
    for s in (-1,1):
        cords.append([anchor + Vector((s*1.75*(1-cos(tau*i/12)), -0.34*sin(tau*i/12),
                                        0.65*sin(tau*i/12)-0.58*(1-cos(tau*i/12)))) for i in range(13)])
        cords.append([anchor, anchor+Vector((s*1,-0.12,-1.1)),anchor+Vector((s*2.1,0.05,-2.4)),
                      anchor+Vector((s*2.4,0.3,-3.3)),anchor+Vector((s*2.7,0.6,-5.1-s*0.75))])
    _cord("Boot • side piping",piping,edge,0.079,4)
    _cord("Boot • saddle stitches",stitches,welt,0.052,3)
    _cord("Boot • eyelet rings",eyelets,metal,0.105,4)
    _cord("Boot • waxed cross laces",cords,wax,0.146,6)


def build(masked: bool):
    fabric = mat("Field trousers • combat" if masked else "Field trousers", "423940" if masked else "494047", rough=0.93)
    seam = mat("Inseam", "2A232B", rough=0.9)
    rib = mat("Knitted gaiter", "463C42", rough=0.98)
    legs = []
    for side in (-1,1):
        legs.append(_cloth(side, fabric, seam, rib))
        _boot(side, masked)
    # Sew the inseams and hip into one continuous animation surface.
    bm = bmesh.new()
    for leg in legs:
        bm.from_mesh(leg.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=0.0001)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(legs[0].data)
    bm.free()
    bpy.data.objects.remove(legs[1], do_unlink=True)
