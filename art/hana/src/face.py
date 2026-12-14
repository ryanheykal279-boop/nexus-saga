"""Hana, facial sculpt in centimetres. The face looks along negative Y.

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
    (146.80, 0.12, -6.15, -6.09, -6.00),
    (146.89, 0.62, -6.53, -6.10, -5.23),
    (147.10, 1.12, -6.85, -5.47, -3.27),
    (147.52, 1.84, -7.02, -4.30, -1.07),
    (148.35, 3.02, -7.30, -2.64,  1.53),
    (149.05, 3.92, -7.53, -1.56,  3.05),
    (150.25, 5.13, -7.98, -0.43,  4.80),
    (151.90, 6.13, -8.09, -0.08,  6.39),
    (153.70, 7.13, -7.98,  0.01,  7.66),
    (155.15, 7.50, -8.02,  0.06,  8.43),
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
    (151.50, 0.0, 0.38), (151.79, 0.14, 0.54), (152.03, 0.56, 0.72),
    (152.27, 1.16, 0.70), (152.53, 1.87, 0.61), (152.69, 1.97, 0.59),
    (152.96, 1.84, 0.62), (153.48, 1.59, 0.65), (154.75, 1.08, 0.65),
    (156.00, 0.64, 0.74), (157.00, 0.20, 0.95), (158.60, 0.00, 1.15),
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


def front(x, z):
    r, plane, edge, _, projection, width = _section(z)
    x = abs(x)
    # Fuller temples than an ellipsoid, with a taper through the mandible.
    curve = max(0.0, 1-(x/r)**2)**0.395
    depth = edge + (plane-edge)*curve
    depth += 0.14*_falloff(x,3.55,2.3)*_falloff(z,156.32,0.83)
    depth -= 0.29*_falloff(x,4.24,2.40)*_falloff(z,154.30,1.70)
    depth -= projection*_falloff(x,0,width)
    depth -= 0.31*_falloff(x,0.63,0.34)*_falloff(z,152.32,0.34)
    depth -= 0.30*_falloff(x,0,1.71)*_falloff(z,150.30,1.52)
    depth -= 0.22*_falloff(x,0,1.39)*_falloff(z,150.55,0.22)
    depth -= 0.20*_falloff(x,0,1.10)*_falloff(z,150.02,0.23)
    return depth


def _head():
    levels = [row[0] for row in PROFILE] + [v[0] for v in BRIDGE]
    levels += [149.59, 149.85, 150.02, 150.16, 150.35, 150.55, 150.75, 151.23]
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
            y = front(x, z) if abs(angle) <= pi/2 else edge - cos(angle)*(back-edge)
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
    (1.81, 155.94, 155.94, 0.016), (2.17, 156.29, 155.81, 0.094),
    (2.75, 156.63, 155.60, 0.158), (3.44, 156.84, 155.54, 0.186),
    (4.17, 156.94, 155.69, 0.226), (4.74, 156.87, 155.96, 0.312),
    (5.21, 156.71, 156.46, 0.221), (5.34, 156.66, 156.66, 0.150),
]
MORPHS = ("Focused", "Determined", "Calm", "Blink", "Mouth")


@lru_cache(maxsize=1024)
def eye_contour(x):
    return _sample(EYE, x)


def _ocular_depth(x, z):
    return front(x, z) - 0.046 - 0.27*_falloff(abs(x),3.62,1.28)*_falloff(z,156.25,1.05)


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
        first = len(self.points)
        idx = self.palette.setdefault(color,len(self.palette))
        for j in range(nv+1):
            for i in range(nu+1):
                u,v = i/nu, j/nv
                x,y,z,group = point(u,v)
                self.points.append((x,y,z))
                for name in MORPHS:
                    self.keys[name].append(self.pose(x,y,z,group,name))
                if j and i:
                    d = first+(nu+1)*j+i
                    quad = (d-nu-2,d-nu-1,d,d-1)
                    self.faces.append(tuple(reversed(quad)) if reverse else quad)
                    self.indices.append(idx)

    @staticmethod
    def pose(x,y,z,group,key):
        ax = abs(x)
        dz = 0.0
        if group == "brow":
            strength = {"Focused": 0.57, "Determined": 0.93, "Calm": -0.22}.get(key,0)
            dz = strength*(ax-4.19)*0.31
        if group in ("eye", "crease", "lash"):
            u = min(1,max(0,(ax-1.81)/3.53))
            upper, lower, thickness = eye_contour(ax)
            closed = 155.94 + u*0.68 - 0.52*sin(pi*u)
            if key in ("Blink","Calm"):
                if group == "lash":
                    dz = closed - upper
                elif group == "crease":
                    dz = (closed-upper)*0.76
                else:
                    dz = (closed-z)*0.998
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
                dz = -0.16*weight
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
    center = 3.45
    def span(x,z,offset,part="eye"):
        return (side*x,_ocular_depth(x,z)-offset,z,part)

    def liner(u,v):
        x = 1.78+3.69*u
        hi,lo,_ = eye_contour(x)
        return span(x,hi-0.07+0.45*v*sin(pi*u),-0.012,"crease")
    face.patch(mat("Skin • socket accent","BF7A5C"),26,2,liner,side<0)

    def globe(u,v):
        x = 1.81 + 3.53*u
        upper, lower, _ = eye_contour(x)
        return span(x, lower+(upper-lower)*v,0)
    face.patch(mat("Eye • warm porcelain","FFF0E1"),32,6,globe,side<0)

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
    iris_layer("limbal ink","311728",0.817,0.018)
    iris_layer("burnt umber","91461C",0.755,0.034)
    iris_layer("antique gold","DF8C20",0.717,0.047,0.84,156.255)

    def crescent(u,v):
        a = pi*(1.04+0.92*u)
        r = (0.51+0.14*v) * (1-0.045*sin(15*a))
        return span(center + cos(a)*r, 156.35+sin(a)*r,0.060)
    face.patch(mat("Eye • fire rim","FFCA4C",glow=1.12),38,2,crescent,side>0)
    iris_layer("pupil","2C1422",0.323,0.077,1.58,156.37)

    def glint(x0,z0,rx,rz,offset,color):
        def sample(u,v):
            x = x0+rx*sin((u-0.5)*pi)
            z = z0+rz*cos((u-0.5)*pi)*(2*v-1)
            return span(x,z,offset)
        face.patch(color,12,2,sample,side<0)
    white = mat("Eye • reflected sky","FFFDFC",glow=1.26)
    glint(center-side*0.35,156.56,0.14,0.116,0.10,white)
    glint(center+side*0.41,156.01,0.058,0.053,0.10,white)

    def top_lash(u,v):
        x = 1.79+3.55*u
        hi,lo,thickness = eye_contour(x)
        return span(x,hi+thickness*(v-0.34),0.122,"lash")
    face.patch(ink,34,2,top_lash,side<0)

    def under_lash(u,v):
        x = 2.32+3.02*u
        hi,lo,_ = eye_contour(x)
        width = 0.064+0.114*u**4
        return span(x,lo+width*(v-0.50),0.123,"eye")
    face.patch(mat("Eye • lash root","48222B"),28,1,under_lash,side<0)

    for k in range(3):
        def flick(u,v):
            x = 4.77+k*0.060+u*(0.94+0.07*k)
            hi,_,_ = eye_contour(x)
            z = hi-0.034+0.067*k+u*(0.22+0.105*k)+0.23*(v-0.5)*(1-u)
            return span(x,z,0.13,"lash")
        face.patch(ink,10,1,flick,side<0)

    def lid_fold(u,v):
        x = 2.16+u*3.01
        hi,_,_ = eye_contour(x)
        return span(x,hi+0.48+v*0.068*sin(pi*u),0.019,"crease")
    face.patch(crease,20,1,lid_fold,side<0)

    def brow(u,v):
        x = 1.57+4.61*u
        z,w = _sample([(0.0,157.64,0.26),(0.13,157.87,0.51),(0.43,158.38,0.51),
                       (0.71,158.68,0.39),(0.85,158.54,0.23),(1.0,158.02,0.015)],u)
        z += (v-0.5)*w-0.12*(1-u)
        return side*x,front(x,z)-0.086,z,"brow"
    face.patch(mat("Eye • violet brows","271726"),30,2,brow,side<0)


def _mouth_line(x):
    return 150.37 + 0.035*sin(x*3.6) - 0.14*(x/1.94)**2


def _lips(face):
    from kit import mat
    def lip(u,v,upper):
        x = (u-0.50)*3.68
        z0 = _mouth_line(abs(x))
        shape = max(0.,1-(x/1.84)**2)
        if upper:
            z = z0 + (0.11+0.09*_falloff(abs(x),0.42,0.32))*shape*v
        else:
            z = z0 - 0.36*shape*(1-v)
        return x,front(x,z)-0.034,z,"upperlip" if upper else "lowerlip"
    face.patch(mat("Skin • upper vermilion","A55C52"),32,4,lambda u,v:lip(u,v,True))
    face.patch(mat("Skin • lower vermilion","D7836D"),32,4,lambda u,v:lip(u,v,False))

    def line(u,v):
        x = (u-0.5)*3.86
        z = _mouth_line(abs(x)) + (v-0.5)*0.121*(sin(pi*u)**0.46)
        return x,front(x,z)-0.110,z,"inside"
    face.patch(mat("Skin • parted lips","51292C"),34,10,line)

    def lower(u,v):
        x = (u-0.5)*1.79
        z = 149.70 -0.09*sin(pi*u) + v*0.106*sin(pi*u)
        return x,front(x,z)-0.061,z,"lowerlip"
    face.patch(mat("Skin • labial shadow","8F5144"),20,1,lower)

    def highlight(u,v):
        x = (u-0.5)*0.44
        z = 152.55 + v*0.15*sin(pi*u) + x*0.32
        return x,front(x,z)-0.045,z,"nose"
    face.patch(mat("Eye • bridge glint","FFE0AF"),10,1,highlight)
    for sign in [-1,1]:
        def nostril(u,v):
            x = 0.285 + 0.51*u
            z = 152.048+0.091*sin(u*pi)+0.097*v*sin(pi*u)
            return sign*x,front(x,z)-0.038,z,"nose"
        face.patch(mat("Skin • nostril","813F34"),12,1,nostril,sign<0)


def _ear(side,skin):
    """Conchal bowl with a rolled helix, crus and tapered lobe."""
    from kit import mesh, mat
    points,faces,indices = [],[],[]
    rings = [(0.01,-0.32), (0.32,-0.33), (0.49,-0.48), (0.67,-0.62),
             (0.78,-0.55),(0.87,-0.76),(0.97,-0.59),(1.00,-0.27),(0.86,0.14),(0.01,0.30)]
    segments = 30
    for row,(radius,depth) in enumerate(rings):
        for j in range(segments):
            angle = j*tau/segments
            u = radius*cos(angle)
            v = radius*sin(angle)
            x = 7.42 + u*(1.36+0.21*v) + 0.37*v + depth*0.40
            points.append((side*x,depth+0.77*u-0.85,154.87+2.29*v))
            if row:
                a = row*segments + j
                b = row*segments + (j+1)%segments
                quad = (a-segments,a,b,b-segments)
                faces.append(quad if side==1 else tuple(reversed(quad)))
                indices.append(int(row <= 3))
    ob = mesh("Hana • auricle",points,faces,[skin,mat("Skin • concha","A75B47")])
    for p,idx in zip(ob.data.polygons,indices):
        p.material_index = idx


def _neck(skin):
    from kit import mesh
    points,faces = [],[]
    # Fits under the open collar. The head overlaps this seam beneath the jaw.
    for i,(z,width,depth,y) in enumerate([
        (135,6.7,5.7,0.37),(137,5.94,5.13,0.37),(139,4.80,4.39,0.38),
        (141.35,4.20,4.15,0.32),(144,4.04,4.32,0.22),(147,4.13,4.53,0.10),
        (150,4.44,4.62,0),(152,4.66,4.78,0)]):
        for j in range(32):
            a = tau*j/32
            tendon = 0.16*_falloff(abs(a-pi),2.42+(z-146)*0.045,0.18)
            points.append(((width+tendon)*sin(a),y-(depth+tendon)*cos(a),z))
            if i:
                k = i*32+j
                h = i*32+(j+1)%32
                faces.append((k-32,h-32,h,k))
    from kit import mat
    # Give the neck a painted V-shaped ambient shadow from the lower jaw.
    for j in range(32):
        idx = 4*32+j
        x,y,z = points[idx]
        points[idx] = (x, y, z+2.8*(1-cos(tau*j/32)**2))
    occlusion = mat("Skin • under jaw","9B5646")
    neck = mesh("Hana • neck",points,faces,[skin,occlusion])
    for poly in neck.data.polygons:
        if poly.index >= 4*32 and poly.center.y < 0:
            poly.material_index=1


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
