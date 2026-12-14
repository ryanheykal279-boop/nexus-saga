"""Hana 003.4. Local sculpt from 003.3 features.py, facial sculpt in centimetres. The face looks along negative Y.

The front portrait is scaled from the chin to the centre of the eyes. A separate
sagittal profile drives the bridge, lips and chin. All eyelid and mouth contours
sample this surface, including the cheeks' recession towards the ear.
"""
import math
from math import cos, sin, pi, tau, exp
from functools import lru_cache

import bpy

# Height, half breadth, lip/forehead plane, Y at the cheek edge, occipital Y.
PROFILE = [
    (146.80, 0.18, -6.70, -6.51, -6.43),
    (146.88, 0.71, -7.05, -6.45, -5.62),
    (147.09, 1.17, -7.34, -5.71, -3.59),
    (147.52, 1.82, -7.52, -4.39, -1.43),
    (148.35, 2.91, -7.65, -2.54,  0.94),
    (149.05, 3.81, -7.59, -1.39,  2.62),
    (150.25, 4.99, -7.88, -0.38,  4.56),
    (150.68, 5.36, -7.99, -0.31,  5.01),
    (151.90, 6.18, -8.08, -0.11,  6.39),
    (153.70, 7.04, -7.99,  0.01,  7.66),
    (155.15, 7.42, -8.02,  0.06,  8.43),
    (156.35, 7.55, -7.86,  0.08,  8.86),
    (157.80, 7.64, -8.09,  0.13,  9.20),
    (159.60, 7.80, -8.37,  0.16,  9.30),
    (161.25, 7.70, -8.45,  0.21,  9.23),
    (162.50, 7.41, -8.21,  0.26,  8.84),
    (164.00, 6.93, -7.41,  0.31,  8.22),
    (165.50, 5.98, -6.06,  0.33,  6.91),
    (166.70, 4.50, -4.52,  0.34,  5.16),
    (167.50, 2.86, -2.76,  0.34,  3.25),
    (167.91, 1.24, -0.89,  0.34,  1.53),
    (168.00, 0.08,  0.27,  0.34,  0.41),
]

# Height, nose projection, width. Deliberately narrow bridge and raised tip.
BRIDGE = [
    (151.50, 0.0, 0.38), (151.79, 0.15, 0.53), (152.03, 0.51, 0.70),
    (152.27, 1.00, 0.67), (152.48, 1.45, 0.61), (152.62, 1.59, 0.57),
    (152.88, 1.50, 0.58), (153.48, 1.18, 0.60), (154.75, 0.76, 0.68),
    (156.00, 0.52, 0.74), (157.00, 0.15, 0.95), (158.60, 0.00, 1.15),
]


def _sample(rows, z):
    """Local cubic Hermite profile, interpolating exact landmark heights."""
    if z <= rows[0][0]:
        return rows[0][1:]
    if z >= rows[-1][0]:
        return rows[-1][1:]
    i = next(i for i in range(len(rows)-1) if rows[i+1][0] >= z)
    a, b, c, d = rows[max(0,i-1)], rows[i], rows[i+1], rows[min(len(rows)-1,i+2)]
    span = c[0] - b[0]
    t = (z-b[0])/span
    def interpolate(k):
        m1 = span*(c[k]-a[k])/(c[0]-a[0])
        m2 = span*(d[k]-b[k])/(d[0]-b[0])
        return b[k] + (c[k]-b[k])*t*t*(3-2*t) + t*(1-t)*((1-t)*m1-t*m2)
    return tuple(interpolate(k) for k in range(1,len(b)))


@lru_cache(maxsize=10000)
def _section(z):
    return _sample(PROFILE, z) + _sample(BRIDGE, z)


def _falloff(x, center, width):
    return exp(-((x-center)/width)**2)


def front(x, z, lip_relief=0.25):
    r, plane, edge, _, projection, width = _section(z)
    x = abs(x)
    # Fuller temples than an ellipsoid, with a taper through the mandible.
    curve = max(0.0, 1-(x/r)**2)**0.395
    depth = edge + (plane-edge)*curve
    depth += 0.19*_falloff(x,3.55,2.3)*_falloff(z,156.32,0.93)
    depth -= 0.18*_falloff(x,3.75,2.45)*_falloff(z,157.92,0.58)
    depth -= 0.45*_falloff(x,4.26,2.41)*_falloff(z,154.66,1.44)
    depth += 0.025*_falloff(x,4.76,1.60)*_falloff(z,152.15,1.65)
    depth -= projection*_falloff(x,0,width)
    depth -= 0.18*_falloff(x,0.58,0.30)*_falloff(z,152.32,0.34)
    depth -= 0.27*_falloff(x,0,1.71)*_falloff(z,150.30,1.58)
    depth -= 0.22*_falloff(x,0.22,1.25)*_falloff(z,150.55,0.22)
    depth -= lip_relief*_falloff(x,0,1.17)*_falloff(z,150.02,0.25)
    depth += 0.07*_falloff(x,0,0.94)*_falloff(z,149.57,0.25)
    return depth


def _head():
    levels = [row[0] for row in PROFILE] + [v[0] for v in BRIDGE]
    levels += [149.59, 149.85, 150.02, 150.16, 150.35, 150.55, 150.75, 151.23,
               154.22, 155.52, 156.81, 157.32, 158.18]
    levels = sorted(set(levels))
    levels = sorted(levels + [(a+b)/2 for a,b in zip(levels,levels[1:]) if b-a > 0.68])
    # Denser contour spacing in the nasolabial area and around the lips.
    half = [i*0.027 for i in range(10)]
    half += [0.243+(pi/2-0.243)*i/22 for i in range(1,23)]
    half += [pi/2+pi/2*i/14 for i in range(1,15)]
    angles = [-a for a in reversed(half[1:-1])] + half
    points = []
    quads = []
    n = len(angles)
    for row, z in enumerate(levels):
        r, _, edge, back, _, _ = _section(z)
        for i, angle in enumerate(angles):
            x = r*sin(angle)
            # Keep the visible lower-lip volume on the moving vermilion.
            # The static support must clear the chord between mouth poses.
            y = front(x,z,lip_relief=0.075) if abs(angle) <= pi/2 else edge - cos(angle)*(back-edge)
            points.append((x,y,z))
            if row:
                k = row*n + i
                h = row*n + (i+1)%n
                quads.append((k-n,h-n,h,k))
    quads.append(tuple(reversed(range(n))))
    quads.append(tuple(range(len(points)-n,len(points))))
    return points, quads


# Positive-x eye. Each column gives the upper lid, lower lid and lash weight.
EYE = [
    (1.60, 155.90, 155.90, 0.018), (2.05, 156.31, 155.83, 0.138),
    (2.81, 156.68, 155.69, 0.210), (3.54, 156.84, 155.65, 0.292),
    (4.12, 156.94, 155.77, 0.363), (4.72, 156.93, 156.03, 0.405),
    (5.15, 156.87, 156.39, 0.353), (5.36, 156.79, 156.79, 0.204),
]
MORPHS = ("Focused", "Determined", "Calm", "Blink", "Mouth")


@lru_cache(maxsize=1024)
def eye_contour(x):
    return _sample(EYE, x)


def _ocular_depth(x, z):
    return front(x, z) - 0.046 - 0.27*_falloff(abs(x),3.51,1.39)*_falloff(z,156.25,1.05)


class Features:
    """Build one blendshape surface with separate material islands.

    Iris, sclera, eyelids and linework share lid movement. All states are sampled
    with the same vertex order, so their weights can be mixed without swapping
    materials. Lamps and perspective still affect the geometry at oblique views.
    """
    def __init__(self):
        self.points, self.faces, self.indices = [], [], []
        self.keys = {key: [] for key in MORPHS}
        self.palette = {}

    def patch(self, color, nu, nv, point, reverse=False):
        # A tapered stroke or iris ends at a single apex. Reuse that index
        # down the column in every pose. Islands stay independent at overlaps.
        grid = []
        for j in range(nv+1):
            if j:
                pigment = color[j-1] if isinstance(color,tuple) else color
                idx = self.palette.setdefault(pigment,len(self.palette))
            row = []
            for i in range(nu+1):
                u,v = i/nu, j/nv
                x,y,z,group = point(u,v)
                if j and math.dist(self.points[grid[-1][i]],(x,y,z)) < 1e-6:
                    row.append(grid[-1][i])
                else:
                    row.append(len(self.points))
                    self.points.append((x,y,z))
                    for name in MORPHS:
                        self.keys[name].append(self.pose(x,y,z,group,name))
                if j and i:
                    cell = tuple(dict.fromkeys((grid[-1][i-1],grid[-1][i],row[i],row[i-1])))
                    if len(cell)<3:
                        continue
                    self.faces.append(tuple(reversed(cell)) if reverse else cell)
                    self.indices.append(idx)
            grid.append(row)

    @staticmethod
    def pose(x,y,z,group,key):
        ax = abs(x)
        dz = 0.0
        if group == "brow":
            strength = {"Focused": 0.57, "Determined": 0.93, "Calm": -0.22}.get(key,0)
            dz = strength*(ax-4.19)*0.31
        if group in ("eye", "crease", "lash"):
            u = min(1,max(0,(ax-1.60)/3.76))
            upper, lower, thickness = eye_contour(ax)
            closed = 155.94 + u*0.68 - 0.52*sin(pi*u)
            if key in ("Blink","Calm"):
                if group == "lash":
                    dz = closed - upper
                elif group == "crease":
                    dz = (closed-upper)*0.76
                else:
                    dz = (closed-z)*0.985
            elif key in ("Focused","Determined"):
                weight = 0.20 if key=="Focused" else 0.39
                dz = -weight * (z-lower)*(1-u)
            return x,y+_ocular_depth(x,z+dz)-_ocular_depth(x,z),z+dz
        if group in ("upperlip", "lowerlip", "inside"):
            weight = max(0,1-(ax/1.86)**2)
            if key == "Mouth":
                if group == "inside":
                    dz = weight*((z-_mouth_line(ax))*5.8-0.16)
                else:
                    dz = weight*(0.18 if group=="upperlip" else -0.56)
            elif key == "Determined":
                dz = 0.1*weight
            elif key == "Calm":
                dz = 0.035*weight
        if group == "lowerlip":
            # Preserve the volume of the moving vermilion. Both endpoints
            # are offset from the same lip support, including at mid-weight.
            return x, y+front(x,z+dz,.075)-front(x,z,.075)-abs(dz)*.08, z+dz
        return x, y+front(x,z+dz)-front(x,z)-abs(dz)*0.13, z+dz

    def finish(self):
        from kit import mesh
        ob = mesh("Hana • expression contours",self.points,self.faces,list(self.palette))
        for poly,idx in zip(ob.data.polygons,self.indices):
            poly.material_index = idx
        ob.shape_key_add(name="Basis")
        for key,pts in self.keys.items():
            morph = ob.shape_key_add(name=key)
            for slot,v in zip(morph.data,pts):
                slot.co = v
        return ob


def _eye(face, side):
    from kit import mat
    ink = mat("Eye • kohl", "191121")
    crease = mat("Skin • warm crease", "824436")
    center = 3.29
    def span(x,z,offset,part="eye"):
        return (side*x,_ocular_depth(x,z)-offset,z,part)

    def liner(u,v):
        x = 1.60+3.82*u
        hi,lo,_ = eye_contour(x)
        return span(x,hi-0.045+0.51*v*sin(pi*u),-0.032,"crease")
    face.patch(mat("Skin • socket accent","BD755C"),26,2,liner,side<0)

    def globe(u,v):
        x = 1.60 + 3.76*u
        upper, lower, _ = eye_contour(x)
        v = 0.745*1.5*v if v<=2/3 else 0.745+0.255*(3*v-2)
        return span(x, lower+(upper-lower)*v,0)
    # Share the lid-shadow seam so intermediate keys cannot split it.
    white = mat("Eye • warm porcelain","F7E4D5")
    shadow = mat("Eye • canopy","C6A3A3")
    face.patch((white,)*4+(shadow,)*2,32,6,globe,side<0)

    def iris_layer(name, color, radius, offset, height=1.0, center_z=156.35):
        def iris(u,v):
            a = (u-0.5)*pi
            x = center + radius*sin(a)
            top,bottom,_ = eye_contour(x)
            dz = radius*cos(a)*height
            lo = max(bottom,center_z-dz)
            hi = max(lo,min(top,center_z+dz))
            return span(x,lo + (hi-lo)*v, offset)
        face.patch(mat("Eye • "+name,color),24,6,iris,side<0)
    iris_layer("limbal ink","351722",0.887,0.018)
    iris_layer("burnt umber","73341D",0.805,0.034)
    iris_layer("antique gold","C47720",0.734,0.047,0.68,156.225)

    def crescent(u,v):
        a = pi*(1.04+0.92*u)
        r = (0.455+0.174*v) * (1-0.036*sin(11*a)+0.021*cos(7*a))
        return span(center + cos(a)*r, 156.34+sin(a)*r*0.83,0.060)
    face.patch(mat("Eye • fire rim","FFC64A",glow=1.08),38,2,crescent,side>0)
    # Tapered golden strokes add broken reflected light along the lower fan.
    # These follow the same deformation as the pigment, without using a billboard.
    for i in range(7):
        angle = pi*(1.04+0.92*i/6)
        def filament(u,v):
            r = 0.33 + (0.28+0.035*sin(8*angle))*u
            a = angle + (v-.5)*0.097*sin(pi*u)+.052*u*u
            return span(center+r*cos(a),156.35+r*sin(a),.069)
        face.patch(mat("Eye • fire rim","FFC64A",glow=1.08),6,1,filament,side<0)
    iris_layer("pupil","2C1422",0.39,0.077,1.27,156.41)

    def glint(x0,z0,rx,rz,offset,color):
        def sample(u,v):
            x = x0+rx*sin((u-0.5)*pi)
            z = z0+rz*cos((u-0.5)*pi)*(2*v-1)
            return span(x,z,offset)
        face.patch(color,12,2,sample,side<0)
    white = mat("Eye • reflected sky","FFFDFC",glow=1.26)
    glint(center-side*0.38,156.48,0.161,0.110,0.10,white)
    glint(center+side*0.51,156.04,0.076,0.043,0.10,white)
    glint(center-side*0.18,156.31,0.044,0.038,0.10,white)
    glint(center+side*0.29,155.94,0.093,0.061,0.10,mat("Eye • horizon","FFE69A"))

    def top_lash(u,v):
        x = 1.60+3.76*u
        hi,lo,thickness = eye_contour(x)
        return span(x,hi+thickness*(v-0.30),0.122,"lash")
    face.patch(ink,34,2,top_lash,side<0)

    def under_lash(u,v):
        x = 2.41+2.95*u
        hi,lo,_ = eye_contour(x)
        width = (0.038+0.172*u**4)*min(1,5*u)
        return span(x,lo+width*(v-0.50),0.11,"eye")
    face.patch(mat("Eye • lash root","48222B"),28,1,under_lash,side<0)

    # Three distinct pen lifts at the outer canthus. Faint negative space
    # between the tips keeps the edge legible when viewed from an angle.
    for k in range(3):
        def flick(u,v):
            start = (4.93,4.79,4.55)[k]
            x = start + u*(.85,1.23,1.12)[k]
            hi,_,_ = eye_contour(x)
            angle = (.056,.445,.755)[k]
            z = hi-.13+.14*k + u*u*angle + (.23-.04*k)*(v-.5)*(1-u)
            return span(x,z,0.14+k*0.014,"lash")
        face.patch(ink,16,1,flick,side<0)

    # A short broken lower lash accent follows the curved lower lid.
    for i in range(2):
        def tail(u,v):
            x = 4.58+.30*i+u*(.35+.08*i)
            _,lo,_ = eye_contour(x)
            z = lo+0.025 - (.34+.17*i)*u + v*.097*(1-u)
            return span(x,z,.188,"eye")
        face.patch(mat("Eye • lash root","48222B"),7,1,tail,side<0)

    def lid_fold(u,v):
        x = 2.05+u*3.08
        hi,_,_ = eye_contour(x)
        return span(x,hi+0.43+0.17*u+v*0.082*sin(pi*u),0.019,"crease")
    face.patch(crease,20,1,lid_fold,side<0)

    def brow(u,v):
        x = 1.25+4.88*u-0.11*v*(1-u)**4
        z,w = _sample([(0.0,157.72,0.107),(0.11,157.99,0.501),(0.32,158.34,0.596),
                       (0.67,158.61,0.420),(0.77,158.59,0.325),
                       (0.90,158.36,0.122),(1.0,158.04,0.012)],u)
        # A slight asymmetry at rest distinguishes the relaxed brow from
        # the broad brow rotation in the focused and determined keys.
        z += (v-0.5)*w-0.095*(1-u) + side*.103*sin(pi*u)
        return side*x,front(x,z)-0.086,z,"brow"
    face.patch(mat("Eye • violet brows","271726"),30,2,brow,side<0)
    def feather(u,v):
        x = 1.22+u*1.09
        z = 157.59+0.34*u+0.062*v*sin(pi*u)
        return side*x,front(x,z)-0.104,z,"brow"
    face.patch(ink,8,1,feather,side<0)


def _mouth_line(x):
    return 150.30 + 0.039*sin(x*3.3) - 0.021*(x/1.94)**2


def _lips(face):
    from kit import mat
    def lip(u,v,upper):
        x = (u-0.50)*3.68
        z0 = _mouth_line(abs(x))
        shape = max(0.,1-(x/1.84)**2)
        if upper:
            z = z0 + (0.158+0.079*_falloff(abs(x),0.50,0.37))*shape*v
        else:
            z = z0 - 0.414*shape*(1-v)
            # Roll back to the support at the lower edge in profile.
            relief = .075 + .175*sin(min(1,v*2.25)*pi*.5)**2
            return x,front(x,z,relief)-.020,z,"lowerlip"
        return x,front(x,z)-.04,z,"upperlip"
    face.patch(mat("Skin • upper vermilion","A35748"),32,4,lambda u,v:lip(u,v,True))
    face.patch(mat("Skin • lower vermilion","D48063"),32,8,lambda u,v:lip(u,v,False))

    def line(u,v):
        x = (u-0.5)*3.86
        width = (0.106 + 0.042*sin(2.2*abs(x))**2) * sin(pi*u)**.49
        z = _mouth_line(abs(x)) + (v-0.5)*width
        return x,front(x,z)-0.079,z,"inside"
    face.patch(mat("Skin • parted lips","51292C"),34,10,line)

    def lower(u,v):
        x = (u-0.5)*1.46
        z = 149.67 -0.077*sin(pi*u) + v*0.099*sin(pi*u)
        return x,front(x,z,.075)-0.022,z,"lowerlip"
    face.patch(mat("Skin • labial shadow","8F5144"),20,1,lower)

    def highlight(u,v):
        x = (u-0.5)*0.37
        z = 152.59 + v*0.153*sin(pi*u) + x*0.32
        return x,front(x,z)-0.020,z,"nose"
    glint = mat("Eye • bridge glint","FFE0AF")
    face.patch(glint,10,1,highlight)
    def lip_glint(u,v):
        x = -0.67+0.68*u
        z = 150.045+0.079*v*sin(pi*u)-0.03*u
        return x,front(x,z)-0.041,z,"lowerlip"
    face.patch(glint,9,1,lip_glint)
    for sign in [-1,1]:
        def nostril(u,v):
            x = 0.26 + 0.355*u
            z = 152.043+0.064*sin(u*pi)+0.065*v*sin(pi*u)
            return sign*x,front(x,z)-0.038,z,"nose"
        face.patch(mat("Skin • nostril","813F34"),12,1,nostril,sign<0)


def _ear(side,skin):
    """Conchal bowl with a rolled helix, crus and tapered lobe."""
    from kit import mesh, mat
    points,faces,indices = [],[],[]
    rings = [(0.08,-0.25),(0.28,-0.30),(0.41,-0.42),(0.52,-0.65),
             (0.62,-0.68),(0.71,-0.46),(0.79,-0.43),(0.87,-0.73),
             (0.96,-0.71),(1.0,-0.47),(0.97,-0.18),(0.76,0.14),(0.29,0.32)]
    segments = 32
    for row,(radius,depth) in enumerate(rings):
        for j in range(segments):
            angle = j*tau/segments
            u = radius*cos(angle)
            v = radius*sin(angle)
            # Tilt the concha toward the camera. The lower lobe loses
            # the secondary ridge as it merges into the rim.
            fold = min(1.0,max(0.,(v+0.78)/0.46))
            d = depth if row>8 else -0.55+fold*(depth+0.55)
            if row < 7:
                d -= 0.25*_falloff(u,-0.47,0.21)*_falloff(v,-0.12,0.21)
                d -= 0.19*_falloff(u,0.12,0.38)*_falloff(v,0.31,0.09)
            x = 7.48+u*(0.90+0.25*v) + 0.28*v - 0.79*d
            y = -1.29 + (1.47+0.27*v)*u + 0.39*v + 0.63*d
            # Draw the crus forward into the concha at the tragus.
            if row < 7:
                y -= 0.30*_falloff(u,0.42,0.23)*_falloff(v,0.06,0.24)
            points.append((side*x,y,154.96+2.28*v))
            if row:
                a = row*segments + j
                b = row*segments + (j+1)%segments
                quad = (a-segments,a,b,b-segments)
                faces.append(quad if side==1 else tuple(reversed(quad)))
                indices.append(int(row <= 2 or (row == 3 and v<.04) or (row in (5,6) and v>-.36 and u>-.49)))
    for row,winding in [(0,side), (len(rings)-1,-side)]:
        ring = tuple(row*segments+j for j in range(segments))
        faces.append(ring if winding==1 else tuple(reversed(ring)))
        indices.append(int(row==0))
    ob = mesh("Hana • auricle",points,faces,[skin,mat("Skin • concha","A75B47")])
    for p,idx in zip(ob.data.polygons,indices):
        p.material_index = idx


def _neck(skin):
    from kit import mesh
    points,faces = [],[]
    # Fits under the open collar. The head overlaps this seam beneath the jaw.
    profile = [
        (135,6.7,5.7,0.37),(137,6.18,5.43,0.37),(139,5.15,4.64,0.38),
        (141.35,4.04,4.09,0.32),(144,3.74,4.22,0.22),(147,3.92,4.48,0.10),
        (150,4.44,4.62,0),(152,4.66,4.78,0)]
    n = 52
    levels = [135+i*0.35 for i in range(16)] + [141.35,142.6,144,145.5,147,150,152]
    for i,z in enumerate(levels):
        width,depth,y = _sample(profile,z)
        for j in range(n):
            a = tau*j/n
            angle = pi-abs(a-pi)
            tendon = 0.14*_falloff(angle,0.32+(z-139)*0.089,0.15)*_falloff(z,142.6,5.35)
            # Sloping clavicles, dipping into the suprasternal notch.
            outer = 1-_falloff(angle,0,0.22)
            collar = 0.41*_falloff(z,137.35+2.26*angle,0.45)*outer*_falloff(angle,0,1.12)
            notch = 0.29*_falloff(z,137.9,0.74)*_falloff(angle,0,0.19)
            points.append(((width+tendon)*sin(a),y-(depth+tendon+collar-notch)*cos(a),z))
            if i:
                k = i*n+j
                h = i*n+(j+1)%n
                faces.append((k-n,h-n,h,k))
    # A vertex wash under the chin keeps the actual key shadow free to
    # move. Multiply the shared skin grade before splitting direct light.
    neck_skin = skin.copy()
    neck_skin.name = "Skin • neck"
    ob = mesh("Hana • neck",points,faces,neck_skin)
    tints = ob.data.color_attributes.new('Underjaw', 'FLOAT_COLOR', 'POINT')
    for i,(x,y,z) in enumerate(points):
        w = min(1.,max(0.,(z-141.35-0.12*x*x)/4.75))
        tints.data[i].color = (1-0.27*w,1-0.46*w,1-0.43*w,1)
    nodes = neck_skin.node_tree.nodes
    tint = nodes.get('Key tint')
    if tint:
        wash = nodes.new('ShaderNodeVertexColor')
        wash.layer_name = 'Underjaw'
        wash.location = (860, -170)
        grade = nodes.new('ShaderNodeMixRGB')
        grade.blend_type = 'MULTIPLY'
        grade.inputs[0].default_value = 1
        grade.location = (1140,-90)
        connect = neck_skin.node_tree.links.new
        for link in list(tint.outputs[0].links):
            connect(grade.outputs[0],link.to_socket)
        connect(tint.outputs[0],grade.inputs[1])
        connect(wash.outputs[0],grade.inputs[2])


def build():
    from kit import mesh,mat,SKIN
    skin = mat("Skin • face",SKIN)
    points,quads = _head()
    mesh("Hana • facial sculpt",points,quads,skin)
    _neck(skin)
    features = Features()
    for side in [-1,1]:
        _ear(side,skin)
        _eye(features,side)
    _lips(features)
    features.finish()
