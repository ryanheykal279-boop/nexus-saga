"""Hana • continuous hand surfaces, gathered sleeves and layered gauntlets."""
import math

from math import cos, sin, pi, tau
from mathutils import Vector

from kit import SKIN, INK, BRONZE, CLOTH, mat, mesh, path


def handed(v, side):
    return (v[0] * side, v[1], v[2])


def join(faces, start, end, skip=()):
    for i in range(len(start)):
        if i not in skip:
            j = (i + 1) % len(start)
            faces.append((start[i], end[i], end[j], start[j]))


def surface(name, side, verts, faces, material, **kwargs):
    if side < 0:
        faces = [tuple(reversed(f)) for f in faces]
    suffix = '.L' if side > 0 else '.R'
    return mesh(name + suffix, [handed(v, side) for v in verts], faces, material, **kwargs)


WRIST = Vector((36, -2, 92))
DOWN = Vector((.339, -.067, -.939)).normalized()
OUTER = Vector((-DOWN.z, 0, DOWN.x)).normalized()
FRONT = DOWN.cross(OUTER)
TWIST = .59
WIDTH = OUTER*cos(TWIST) - FRONT*sin(TWIST)
BACK = OUTER*sin(TWIST) + FRONT*cos(TWIST)


def palm(s, lateral, depth):
    return WRIST + DOWN*s + WIDTH*lateral + BACK*depth


def hand(side, masked):
    skin = mat('Skin', SKIN)
    material = mat('Glove • storm kid leather', '322B38', rough=.72) if masked else skin
    # Each hand shares one continuous quad surface with its five digits.
    verts, faces, rows = [], [], []
    padding = .14 if masked else 0
    forearm = Vector((-10.0, 2.14, 19)).normalized()
    profile = [
        # Distance from carpus, radius across, depth, lateral offset
        (-25, 2.50, 2.50, 0), (-21, 3.30, 3.25, 0), (-18, 3.65, 3.52, 0),
        (-14.6, 3.40, 3.35, 0), (-10, 2.89, 2.72, 0),
        (-4.5, 2.44, 2.10, 0), (-1.4, 2.41, 1.77, 0), (0, 2.63, 1.85, 0),
        (1.4, 2.87, 1.9, 0), (3.25, 3.26, 1.92, .10), (5, 3.52, 1.79, .19),
        (6.65, 3.64, 1.66, .18), (8.45, 3.69, 1.36, .16)]
    for row, (s, w, d, shift) in enumerate(profile):
        if masked and s < -4:
            continue
        w += padding
        d += padding
        ring = []
        for i in range(20):
            angle = i*pi/10
            a = -cos(angle)
            b = sin(angle)
            # Flatten the metacarpals and open out the knuckle spacings.
            u = shift + w*a
            h = d*b
            if s > 0:
                k = min(1.0, s/7)
                u = shift + w*((1-k)*a + k*max(-1.0, min(1.0, (min(i,20-i)-5)/4.0)))
                h = d*math.copysign(abs(b)**(1-.55*k), b)
                h -= .57*a*a*k
            contour = (.8*a*a + .5*a) * max(0, (s-4)/4.45)
            ring.append(len(verts))
            if s < 0:
                verts.append(WRIST - forearm*s + WIDTH*u + BACK*h)
            else:
                verts.append(palm(s - contour, u, h))
        if rows:
            join(faces, rows[-1], ring, skip=(19, 0) if row in (9, 10) else ())
        rows.append(ring)
    faces.append(tuple(rows[0]))

    # The adjacent digits use the same webbing vertices at the knuckles.
    webs = [rows[-1][0]]
    for i in (3, 5, 7):
        webs.append(len(verts))
        verts.append((verts[rows[-1][i]] + verts[rows[-1][20-i]]) * .5 + DOWN*.52)
    webs.append(rows[-1][10])
    nail_mat = mat('Natural nail', 'F0B597')
    for digit, (length, w, drift, bend) in enumerate([
            (7.35, .87, -.45, 1.04), (7.99, .90, -.08, 1.64),
            (7.37, .82, .12, 2.03), (5.89, .72, .53, 2.31)]):
        i = 2 + 2*digit
        root = rows[-1]
        last = [webs[digit], root[i-1], root[i], root[i+1],
                webs[digit+1], root[-i-1], root[-i], root[-i+1]]
        center = .5 * (verts[root[i]] + verts[root[-i]])
        radial = w + .52*padding

        def point(t, offset, depth):
            curl = .20*t + .54*max(0, t-.37) + .35*max(0, t-.72)
            return (center + DOWN*(length*t - .17*bend*t*t)
                    + WIDTH*(drift*t + offset) + BACK*(depth + .18*t - bend*curl))

        for t, scale in [(0.11, 1), (.32,.89), (.46,.94), (.55,.88),
                         (.70,.76), (.77,.78), (.90,.72), (.978,.53), (1,.24)]:
            ring = []
            for j in range(8):
                angle = j*pi/4
                ring.append(len(verts))
                verts.append(point(t, -radial*scale*cos(angle), radial*scale*1.13*sin(angle)))
            join(faces, last, ring)
            last = ring
        faces.append(tuple(reversed(last)))
        if not masked:
            nail, quads = [], []
            for r, (t, scale, width) in enumerate([(.80,.758,.34), (.83,.75,.51), (.916,.69,.48), (.955,.596,.36)]):
                for c in range(5):
                    f = (c-2)/2
                    nail.append(point(t, f*w*width, (scale-.14*f*f)*w*1.088))
                    if c and r:
                        n = len(nail)-1
                        quads.append((n-6, n-1, n, n-5))
            surface('Natural nail', side, nail, quads, nail_mat)

    last = [rows[-5][-1], rows[-5][0], rows[-5][1], rows[-4][1],
            rows[-3][1], rows[-3][0], rows[-3][-1], rows[-4][-1]]
    for s, lateral, depth, r in [
        (4.42,-3.65,-.31,1.43), (5.35,-4.21,-.51,1.21), (6.4,-4.69,-.78,1.05),
        (7.75,-5.05,-1.16,.93), (8.18,-5.03,-1.39,.96), (9.25,-4.92,-1.89,.83),
        (9.94,-4.69,-2.22,.63), (10.21,-4.58,-2.31,.25)]:
        ring = []
        for j in range(8):
            a = (j-1)*pi/4
            radius = r + padding
            ring.append(len(verts))
            tilt = max(-.3, min(.58, (7.2-s)*.26))
            verts.append(palm(s-radius*tilt*cos(a), lateral-radius*cos(a),
                              depth+radius*1.13*sin(a)))
        join(faces, last, ring)
        last = ring
    faces.append(tuple(reversed(last)))
    surface('Glove' if masked else 'Bare hand and forearm', side, verts, faces, material, sub=1)
    if masked:
        gauntlet(side)
    else:
        nail, quads = [], []
        for r, (s, x, d, radius, fraction) in enumerate([
            (8.39,-5.01,-1.5,.913,.25), (8.64,-4.98,-1.61,.875,.54),
            (9.28,-4.89,-1.90,.796,.51), (9.68,-4.79,-2.08,.701,.33)]):
            for i in range(5):
                angle = .47 + fraction * (i-2)/2
                nail.append(palm(s+.25*radius*cos(angle), x-radius*cos(angle),
                                 d+radius*1.13*sin(angle)))
                if i and r:
                    n = len(nail)-1
                    quads.append((n-6, n-1, n, n-5))
        surface('Thumb • nail', side, nail, quads, nail_mat)


def gauntlet(side):
    # Applied reinforcement on the dorsal plane with two embossed chevrons.
    bronze = mat('Glove • stamped bronze', BRONZE, metal=.45)
    pad = mat('Glove • reinforcement', '4B4048')
    seam = mat('Glove • piping', '645057')

    def on_glove(s, x):
        h = 2.25 - max(0, s-3)*.090 - .063*x*x
        return palm(s, x, h)
    rows, verts, faces = [], [], []
    for s, w in [(1.0,1.54), (2.2,2.38), (5.1,2.45), (6.63,1.92), (7.0,.65)]:
        row = []
        for i in (-2,-1,0,1,2):
            row.append(len(verts))
            verts.append(on_glove(s, i*w*.5))
        if rows:
            last = rows[-1]
            for i in range(len(row)-1):
                faces.append((last[i], row[i], row[i+1], last[i+1]))
        rows.append(row)
    surface('Glove • pad', side, verts, faces, pad, solid=.06)
    for s, w in [(2.4,1.00), (3.34,1.38), (4.37,1.52)]:
        mark = [on_glove(s+(.78 if x==0 else 0), x)+BACK*.096 for x in [-w,0,w]]
        path('Glove • chevron', [handed(p, side) for p in mark], bronze, .096, resolution=1)
    for direction in (-1,1):
        edge = [verts[row[direction*2+2]]+BACK*.05 for row in rows]
        path('Glove • piping', [handed(p, side) for p in edge], seam, .055, resolution=1)


def axis(z):
    # The elbow sits just behind the front plane of the relaxed wrist.
    if z > 111:
        x, y = 26 - (z-111)*.36, .14*cos((z-111)*.17)
        tangent = Vector((.36,.02,-1)).normalized()
    else:
        x, y = 36 - (z-92)*10/19, -2 + (z-92)*2.14/19
        tangent = Vector((.46,-.105,-1)).normalized()
    u = Vector((-tangent.z, 0, tangent.x)).normalized()
    return Vector((x,y,z)), tangent, u, tangent.cross(u)


def garment(side, label, material, profile, pleat, seam=None, tilt=0, hollow=False):
    """Ruled cloth surface. Profiles carry height, radius and local bias of each fold."""
    verts, faces, rows = [], [], []
    for z, radius, bias in profile:
        c, along, across, front = axis(z)
        ids = []
        for i in range(20):
            a = i*pi/10
            pinch = .31*sin(5*a+z*.24) + .26*sin(3*a-z*.43)
            rise = bias*(.76*cos(a+.62) + .38*sin(3*a))
            rise += tilt*cos(a-.7) + pleat*.34*sin(3*a+z*.17)
            r = radius + pleat*pinch
            v = c + across*(-r*cos(a)) + front*(r*1.055*sin(a)) + along*rise
            ids.append(len(verts))
            verts.append(v)
        if rows:
            join(faces, rows[-1], ids)
        rows.append(ids)
    if hollow:
        join(faces, rows[-1], rows[0])
    else:
        faces.extend([tuple(rows[0]), tuple(reversed(rows[-1]))])
    if seam:
        index, color, width = seam
        path(label + ' • seam', [handed(verts[i],side) for i in rows[index]], color, width,
             cyclic=True, resolution=1)
    if label == 'Sleeve • gathered':
        # The tailor's outer seam tracks each fold of the draped sleeve.
        edge = [handed(verts[row[9]], side) for row in rows[2:-1]]
        path('Sleeve • outer seam', edge, '312A34', .068, resolution=1)
    surface(label, side, verts, faces, material)


def sleeve(side, masked):
    shade = mat('Sleeve • charcoal', CLOTH if masked else '4C4149')
    binding = mat('Sleeve • folded edge', '6F5B59')
    pleats = [
        (140.4,1.0,0), (139.6,3.7,.14), (137.6,5.31,.2), (134.2,6.39,.36),
        (131,6.21,.4), (127,5.85,1.65), (125.1,5.7,1.43), (124.2,5.0,.75),
        (122.5,5.74,-.74), (120.6,5.92,-1.55), (119.7,4.75,-1.41),
        (117.8,5.31,-.52), (116,5.98,.69), (115,4.92,1.11),
        (113.9,5.58,.71), (112.4,5.31,.21), (111.35,4.60,.11)]
    if masked:
        pleats.extend([
            (110.2,4.98,-.43), (109.3,5.02,-.85), (107.1,4.95,.33),
            (105.8,4.1,1.02), (104.3,4.67,1.6), (103.2,4.37,1.25),
            (101.15,4.1,-.63), (100.5,3.78,-.59), (99.3,3.94,-.91),
            (97.2,3.40,-.28), (95.5,3.01,0), (94.7,2.93,0)])
    else:
        pleats.extend([(110.1,5.15,-.53), (108.2,5.51,-.41), (106.9,4.4,-.43)])
    garment(side, 'Sleeve • gathered', shade, pleats, .89)
    if masked:
        leather = mat('Glove • high cuff', '2F2832')
        aged = mat('Glove • ochre winding', 'B48153')
        faded = mat('Glove • outer wrap', '9A6542')
        garment(side, 'Glove • high cuff', leather,
                [(97.8,3,0),(97.5,3.85,.04),(96.1,3.86,.06),(92.7,3.34,.01),
                 (91.55,3.37,.02),(90.9,3.13,0),(90.85,2.34,0),(97.8,2.58,0)],
                .10, (4,INK,.10), hollow=True)
        for z, tilt, r, band in [(96.47, .68, 3.95, faded), (95.25, -.75, 4.12, aged),
                                 (93.7, .67, 3.95, faded)]:
            garment(side, 'Glove • wrapped wrist', band,
                    [(z+1.09,r-.45,0),(z+.95,r,.02),(z+.58,r+.06,.09),
                     (z-.76,r-.09,.05),(z-.98,r-.19,.04),(z-.92,r-.79,0)],
                    .13, tilt=tilt, hollow=True)
    else:
        cuff = mat('Sleeve • linen facing', 'A4887F')
        welt = mat('Sleeve • inner fold', '89736F')
        garment(side, 'Sleeve • lower roll', welt,
                [(111,5.05,0), (110.6,6.38,.2), (108.4,6.04,.73), (104.5,5.64,-.34),
                 (103.9,5.30,-.48), (104.2,4.05,-.46), (106.3,3.79,0)],
                .36, (3,binding,.085), tilt=-.34, hollow=True)
        garment(side, 'Sleeve • outer roll', cuff,
                [(111.6,5.27,.48), (111.5,6.30,.49), (110.43,6.62,-.06),
                 (109.7,6.65,-.46),(109,6.34,-.33), (107.5,6.61,.57),
                 (106.2,6.19,.76),(105.8,5.92,.67),(105.8,5.42,.63)],
                .53, (6,welt,.085), tilt=.15, hollow=True)


def build(masked):
    for side in (-1, 1):
        hand(side, masked)
        sleeve(side, masked)
