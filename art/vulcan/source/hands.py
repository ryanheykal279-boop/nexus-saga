"""Volcanic hands. The palm, thumb saddle, webbing and fingers share topology."""
from forge import mesh
from math import sin, cos, pi, floor, radians
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from random import Random

X, Y, Z = [Vector(axis) for axis in ((1,0,0), (0,1,0), (0,0,1))]

def hand(side):
    label = 'L' if side == 1 else 'R'
    # Across the knuckles (index to little), out of the dorsum, distally.
    def world(p):
        a,b,c = p
        return ((124 + .475*a + .8799858*b)*side, -14 + .8799858*a - .475*b, 436-c)
    class Surface:
        def __init__(self):
            self.v, self.f, self.m = [], [], []
        def point(self, v):
            self.v.append(Vector(v))
            return len(self.v)-1
        def face(self, f, m):
            self.f.append(tuple(f if side==1 else reversed(f)))
            self.m.append(m)
        def bridge(self, a, b, material):
            for i in range(len(a)):
                self.face([a[i-1], a[i], b[i], b[i-1]], material(i) if callable(material) else material)
        def cap(self, row, point, mat, invert=False):
            idx = self.point(point)
            for i in range(len(row)):
                self.face([row[i], row[i-1], idx] if invert else [row[i-1],row[i],idx], mat)
        def submit(self, name, smooth=False):
            mesh(name+'.'+label, [world(v) for v in self.v], self.f, self.m, smooth)
    skin, shell, seams = Surface(), Surface(), Surface()
    palm = []
    # (depth below wrist, base of hand U,V, half width and half depth, blend into flat palm)
    profiles = [
        (-5,.3,-1.9,12.1,9.5,0), (0,0,0,12.7,10,0),
        (4,-.35,1.4,13.3,10.05,.13), (8,-.56,2.75,14.8,10.35,.29),
        (12.5,-.8,4.1,15.95,10.25,.55), (17.7,-.96,5.75,16.8,9.92,.7),
        (23,-.86,7.3,17.15,9.1,.82), (27.5,-.8,8.5,17.4,8.65,.9),
        (31,-.7,9.65,17.65,8.5,.95), (34.1,-.6,10.25,17.9,8.25,1),
        (37.8,-.55,10.86,17.65,6.5,1)]
    for j,(w,du,dv,ru,rv,k) in enumerate(profiles):
        row=[]
        for i in range(40):
            t=i*pi/20
            a=cos(t); b=sin(t)
            dorsal = i<=20
            col = i if dorsal else 40-i
            # Rounded-square sides and the four metacarpal ridges.
            aa = max(-.968, min(.968, (10-col)*.121))
            if col in (0,20): aa=1 if col==0 else -1
            if col in (1,19): aa=.998 if col==1 else -.998
            h = max(0,1-abs(aa)**2)
            if col in (0,1,19,20): bb = .36 if col in (1,19) else 0
            elif dorsal:
                bb = .685 + h*.245 - cos(col*pi/2)*.102*k
            else:
                bb = .73 + .2*(1-h) - cos(col*pi/2)*.064*k
                bb += .29*max(0,1-abs(j-5.5)/3.5)*max(0,1-abs(aa+.59)/.66)
            a = (1-k)*a+k*aa
            b = (1-k)*b+k*bb*(1 if dorsal else -1)
            x = du + ru*a
            y = dv + rv*b - k*k*(2.6*a*a+.88*a)
            z = w - k**4*(2*a+2.15*a*a) + max(0,j-8)*.48*sin(col*pi/2)**2
            row.append(None if 4<=j<=6 and 19<=i<=21 else skin.point((x,y,z)))
        palm.append(row)
        if not j: continue
        for i in range(40):
            if 4 <= j <= 7 and 18<=i<22: # thumb joint
                continue
            ni=(i+1)%40
            m = 'obsidian' if i<20 else 'basalt'
            skin.face([palm[j-1][i], palm[j-1][ni], row[ni], row[i]],m)
    skin.cap(palm[0],(.3,-1.9,-5.4),'onyx',True)
    webs=[]
    for k in range(5):
        edge = [palm[-1][22+4*k]]
        for j in (1,2,3):
            if k in (0,4):
                edge.append(palm[-1][22-j if k==0 else (38+j)%40])
            else:
                p=skin.v[edge[0]].lerp(skin.v[palm[-1][18-4*k]],j/4)
                edge.append(skin.point(p+Z*(.65 if j==2 else .4)))
        edge.append(palm[-1][18-4*k])
        webs.append(edge)
    # Parametric sampling keeps the seams and nail beds on the sculpt.
    def pos(rows, j, i, offset=0):
        r = max(0,min(len(rows)-2,int(j)))
        def get(n):
            row = rows[n]
            k=floor(i)
            return skin.v[row[k%len(row)]].lerp(skin.v[row[(k+1)%len(row)]], i-k)
        p=get(r).lerp(get(r+1),j-r)
        if offset:
            q=rows[r]
            norm=(skin.v[q[(round(i)+1)%len(q)]] - skin.v[q[(round(i)-1)%len(q)]]).cross(get(r+1)-get(r))
            p+=offset*norm.normalized()
        return p
    veins=[]
    def fault(*spec):
        veins.append(spec)
    rng=Random(1701)
    def illuminate(rows, path, width, mat='ember'):
        """Closed, tapered lava filament, subdivided across each contour."""
        points=[]
        for a,b in zip(path,path[1:]):
            n = max(1,round(max(abs(a[0]-b[0]),abs(a[1]-b[1]))*1.58))
            for k in range(n):
                points.append((a[0]+(b[0]-a[0])*k/n,a[1]+(b[1]-a[1])*k/n+(rng.uniform(-.119,.119) if k else 0)))
        points.append(path[-1])
        trace=[]
        for row,idx in points:
            p=pos(rows,row,idx)
            normal=(pos(rows,row,idx,1)-p).normalized()
            hit=bvh.ray_cast(p+normal*1.95,-normal,2.45)[0]
            if hit is not None and (hit-p).length<1.65:
                p=hit
            trace.append(p+normal*.088)
        points=trace
        previous=None
        for t,p in enumerate(points):
            tangent=(points[min(len(points)-1,t+1)]-points[max(0,t-1)]).normalized()
            if t==0:
                across=tangent.orthogonal().normalized()
            else:
                across=(across-across.dot(tangent)*tangent).normalized()
            normal=tangent.cross(across)
            radius=width*rng.uniform(.91,1.37)*(.16+.84*abs(sin(pi*t/(len(points)-1)))**.55)
            row=[seams.point(p+radius*(across*cos(i*pi/2)+normal*sin(i*pi/2))) for i in range(4)]
            if previous:
                seams.bridge(previous,row,'lava' if mat=='ember' and radius>.173 else mat)
            else:
                seams.face(row[::-1],mat)
            previous=row
        seams.face(previous,mat)
    def blade(rows, steps, cols=4, nail=False):
        # Filled inlaid lozenges and nail crests.
        top=[]; under=[]
        for t,(j,i,width,lift) in enumerate(steps):
            rim=[]; bed=[]
            for k in range(cols+1):
                u=(k/cols)*2-1
                angle=i+u*width
                rim.append(shell.point(pos(rows,j,angle,.045+lift*(1-abs(u)**1.45))))
                bed.append(shell.point(pos(rows,j,angle,-.08 if nail else -.23)))
            top.append(rim);under.append(bed)
            if not t: continue
            for k in range(cols):
                m='obsidian' if nail else 'basalt'
                if k==cols//2: m='basalt' if nail else 'obsidian'
                if k in (0,cols-1): m='onyx'
                if nail and k==cols//2-1: m='steel'
                shell.face([top[-2][k],top[-2][k+1],rim[k+1],rim[k]],m)
                shell.face([bed[k],bed[k+1],under[-2][k+1],under[-2][k]],'onyx')
            shell.face([top[-2][0],rim[0],bed[0],under[-2][0]],'onyx')
            shell.face([rim[-1],top[-2][-1],under[-2][-1],bed[-1]],'onyx')
        for k in range(cols):
            shell.face([top[0][k+1],top[0][k],under[0][k],under[0][k+1]],'onyx')
            shell.face([top[-1][k],top[-1][k+1],under[-1][k+1],under[-1][k]],'onyx')

    def segment(rows,p,axis,r,d,thumb=False,crease=False):
        u=(Y.cross(axis) if thumb else X-axis*X.dot(axis)).normalized()
        v=axis.cross(u).normalized()
        row=[]
        for i in range(16):
            a=i*pi/8
            # Fuller pads and slightly flatter dorsal planes.
            rx=cos(a)
            ry=sin(a)
            if ry>0: ry=ry**.81
            row.append(skin.point(p+u*(rx*r)+v*(ry*d)))
        m='onyx' if crease else lambda i:'basalt' if i==0 or i>8 else 'obsidian'
        skin.bridge(rows[-1],row,m)
        rows.append(row)
    for k in range(4):
        ring=[webs[k+1][2],webs[k+1][3]]
        ring+=palm[-1][14-4*k:19-4*k]
        ring+=webs[k][3:0:-1]
        ring+=palm[-1][22+4*k:27+4*k]
        ring.append(webs[k+1][1])
        rows=[ring]
        base=(skin.v[ring[4]]+skin.v[ring[12]])*.5
        length=(39.7,43,40.5,33.6)[k]
        r=(4.02,4.16,3.99,3.44)[k]
        spread=(-.115,-.035,.061,.126)[k]
        bends=((0,15,35), (5,26,51), (11,33,58), (15,38,64))[k]
        def direction(b):
            return Vector((spread,-sin(radians(b)),cos(radians(b)))).normalized()
        # Lengthwise samples at MCP, PIP, DIP and the distal pad.
        sections=[(.055,1.01,1.39),(.146,.997,1.22),(.318,.938,1.09),
                  (.402,1.013,1.16),(.444,1.027,1.186),(.464,.946,1.09),
                  (.492,.965,1.13),(.604,.871,1.03),(.692,.927,1.055),
                  (.735,.952,1.074),(.762,.87,.966),(.811,.858,1.013),
                  (.894,.81,.91),(.954,.684,.61),(.982,.413,.353),(.998,.14,.13)]
        p=base
        prev=0
        for t,w,d in sections:
            b=bends[0]+(bends[1]-bends[0])*min(1,max(0,(t-.391)/.109))
            b+=(bends[2]-bends[1])*min(1,max(0,(t-.68)/.095))
            axis=direction(b if t>.10 else b*.18)
            p=p+direction(.5*(b+prevbend) if prev>0 else b)*(length*(t-prev))
            prev,prevbend=t,b
            segment(rows,p,axis,r*w,r*d,crease=t in (.464,.762))
        skin.cap(rows[-1],p+axis*.25,'obsidian')
        blade(rows,[(11.38,4,1.14,.13),(12,4,2.21,.46),(13,4,2.17,.75),
                    (14,4,1.86,.82),(15,4,1.32,.79),(16,4,.4,.48)],6,True)
        blade(rows,[(3.2,4,.2,.05),(4.55,4,1.47,.55),(5.18,4,1.14,.36),(5.68,4,.1,.1)])
        fault(rows,[(.18,4.3),(1.84,4.56+.43*k),(3.1,5.43),(4.32,6.54),(5.5,5.36),(7.25,3.7)],.147)
        fault(rows,[(3.7,1.05),(4.49,1.95),(5.49,4.87),(5.6,5.5)],.124,'lava' if k in (0,2) else 'ember')
        fault(rows,[(7.7,5.69),(9.73,3.96),(10.62,1.68),(12.32,.2)],.138)
        fault(rows,[(11.89,6.11),(13.5,6.04),(14.83,5.48),(15.54,4.73),(15,2.74)],.126,'lava')
        fault(rows,[(3.41,10.42),(5.48,11.55),(5.82,13.32),(6.52,15.58)],.114,'onyx')
    # The thumb exits the radial side and sweeps under the thenar eminence.
    thumb = [palm[7][20],palm[7][19],palm[7][18],palm[6][18],palm[5][18],palm[4][18],
             palm[3][18],palm[3][19],palm[3][20],palm[3][21],palm[3][22],palm[4][22],
             palm[5][22],palm[6][22],palm[7][22],palm[7][21]]
    rows=[thumb]
    knuckles=[
        (-20.3,3.92,18,7.9,6.68), (-22.65,3.23,21.6,6.74,6.43),
        (-24.26,2.44,25.8,5.67,6.02), (-24.63,1.5,29,5.46,5.92),
        (-24.85,.53,31,5.53,5.37), (-24.71,-.39,33.48,5.02,5.11),
        (-23.78,-2,38.2,4.79,4.96), (-23.88,-2.64,41.12,5.18,5.11),
        (-23.8,-3,43.27,5.22,5.08), (-23.46,-3.3,44.8,4.8,4.74),
        (-22.91,-3.52,47.27,4.9,4.76), (-21.75,-3.64,50.67,4.72,4.49),
        (-20.46,-3.34,53.27,3.86,3.43), (-19.61,-3.2,54.52,2.24,2.23),
        (-19.02,-3.02,55.48,.81,.74)]
    prev=Vector((-15.9,4.8,17.6))
    for k,s in enumerate(knuckles):
        p=Vector(s[:3])
        axis=(Vector(knuckles[min(k+1,len(knuckles)-1)][:3])-prev).normalized()
        if k<3: axis = Vector((-.94,-.05,(.01,.36,.95)[k])).normalized()
        segment(rows,p,axis,s[3],s[4],True,k in (4,9))
        prev=p
    skin.cap(rows[-1],p+axis*.36,'obsidian')
    blade(rows,[(10.45,6,1.37,.1),(11,6.02,2.27,.56),(12,6.16,2.26,.84),
                (13,6.2,1.91,.85),(14,6.19,1.31,.65),(14.83,6.14,.5,.38)],6,True)
    fault(rows,[(1,4.12),(3.3,4),(4.71,6.15),(6.3,6.9),(8.84,7),(9.44,5)],.172)
    fault(rows,[(7.66,10.76),(8.49,9.34),(8.84,7),(10.91,5.02),(12,4.72)],.153,'lava')
    fault(rows,[(11.72,8.51),(13,8.03),(14.2,7.43),(14.79,6.54),(13.4,4.47)],.132,'lava')
    # Branching inlays above the four metacarpals.
    for j in range(4):
        a=16-4*j
        blade(palm,[(4.27,10+(a-10)*.62,.13,.12),(6.6,10+(a-10)*.81,1.08,.42),
                     (8.4,a,1.49,.92),(9.36,a,1.32,.61),(9.94,a,.12,.09)])
    fault(palm,[(1,16.7),(2.31,15.76),(3.6,15.15),(5.74,11.81),(6.68,11.25),(7.67,9.96),(9.41,9.02),(9.97,8.28)],.231,'lava')
    fault(palm,[(2.23,6.2),(4.12,7.86),(5.52,10.52),(5.74,11.81),(7.51,14.25),(9.32,14.31),(9.99,15.93)],.161)
    fault(palm,[(7.67,9.96),(7.51,8.13),(6.77,6.24),(6.92,5.65),(8.4,5.82),(9.41,4.92)],.152)
    fault(palm,[(2,27.61),(5,25.28),(6.52,26.64),(6.48,28.45),(7.07,31.3),(6.6,34.97),(7.45,38.33)],.134)
    fault(palm,[(6.52,26.64),(7.4,26.25),(8.6,28.19),(8.7,31.1)],.093,'onyx')
    # Distal carpal scales integrate the wrist with the forearm.
    for i in (4,10,16):
        blade(palm,[(.1,i+.8,.24,.61),(.72,i+.31,2.18,1.13),(1.65,i,2.57,1.22),
                    (2.52,i-.19,1.89,.87),(4.02,i-.68,.21,.1)])
    fault(palm,[(.79,12.33),(1.86,10.59),(2.07,10.43),(3.55,7.8),(4.26,7.38)],.17)
    fault(palm,[(3.6,15.15),(4.34,16.3),(5.39,16.42),(6.78,17.35)],.14)
    fault(palm,[(5.58,1.85),(6.02,3.89),(6.92,5.65),(7.32,6)],.13)
    bvh=BVHTree.FromPolygons(skin.v+shell.v,skin.f+[tuple(i+len(skin.v) for i in f) for f in shell.f])
    for spec in veins:
        illuminate(*spec)
    skin.submit("Anatomy • Hand",True)
    shell.submit("Knuckles • Talons")
    seams.submit("Fissures • Hand",True)

def build():
    for side in (1,-1):
        hand(side)
