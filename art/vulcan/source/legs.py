"""WRATH | V01 • joined breeches, volcanic cuisses, greaves and sabatons."""
from forge import *
from math import pi, cos, sin
from mathutils import Vector as V
from random import Random


class Part:
    def __init__(self, name, side):
        self.name = name
        self.side = side
        self.v, self.f, self.m = [], [], []

    def add(self, p):
        self.v.append(tuple(p))
        return len(self.v)-1

    def face(self, ids, mat, flip=False):
        self.f.append(tuple(reversed(ids)) if flip else tuple(ids))
        self.m.append(mat)

    def join(self, lo, hi, mat, flip=False):
        for i in range(len(lo)):
            j = (i+1) % len(lo)
            self.face([lo[i],lo[j],hi[j],hi[i]], mat(i) if callable(mat) else mat, flip)

    def finish(self):
        suffix = {1:' • L', -1:' • R', 0:''}[self.side]
        p = [(x*(self.side or 1),y,z) for x,y,z in self.v]
        f = [face[::-1] if self.side<0 else face for face in self.f]
        mesh(self.name+suffix,p,f,self.m)

    def vein(self, pts, widths, mat='lava'):
        # A tapering triangular prism lies half in the stone.
        prev = None
        for i, (pt,w) in enumerate(zip(pts,widths)):
            if i: w = min(w,(pt-pts[i-1]).length*.32)
            if i+1<len(pts): w = min(w,(pt-pts[i+1]).length*.32)
            t = (pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized()
            if not i:
                a = t.orthogonal().normalized()
            b = t.cross(a).normalized()
            a = b.cross(t).normalized()
            ring = [self.add(pt+a*w),self.add(pt+b*w*.78),self.add(pt-a*w),self.add(pt-b*w*.78)]
            if prev:
                self.join(prev,ring,mat)
            else:
                self.face(ring[::-1],mat)
            prev = ring
        self.face(prev,mat)


# z, distance from sagittal plane, depth, breadth radius, depth radius, rotation
SECTIONS = [
    (5,73,6,15,15,.45),(28,73,6,14,15,.45),(48,73,6,12.1,13.7,.43),
    (65,72.6,7,11.5,13.6,.37),(92,71.4,8.5,12.3,14.1,.34),
    (124,69,10,13,15.8,.29),(161,65,9.8,17.4,21.2,.21),
    (181,62,9.5,19.5,24.5,.18),(205,59,6.5,21.9,26.8,.14),
    (222,56.5,2.5,22.2,26.5,.11),(244,54,-2,21.4,23,.1),
    (258,52,-4,20,21,.08),(271,50,-6,20.5,23.9,.08),
    (287,48,-6,21.2,24,.08),(308,45,-6,23.2,26,.08),
    (325,43,-5.1,25.6,28.5,.08),(350,40.5,-3.8,27.8,32.4,.07),
    (375,37.5,-2,29.5,34.5,.06),(391,35,-1,30.8,35.8,.05),
    (408,33,0,31.5,36,.03),(423,31,0,31,36,.01)
]


def interp(profile, z):
    prev = profile[0]
    for row in profile[1:]:
        if z <= row[0]:
            t = max(0,(z-prev[0])/(row[0]-prev[0]))
            return [a*(1-t)+b*t for a,b in zip(prev[1:], row[1:])]
        prev = row
    return prev[1:]


def local(x, y, angle, u, v, z):
    return V((x+cos(angle)*u-sin(angle)*v,y+sin(angle)*u+cos(angle)*v,z))


def leg(a,z,d=0):
    x,y,r,h,t = interp(SECTIONS,z)
    return local(x,y,t,(r+d)*sin(a),-(h+d)*cos(a),z)


def trousers():
    """Two 24-sector thigh loops meet along a shared four-edge saddle."""
    p = Part('Charcloth • tailored breeches',0)
    h = pi/12
    top = None
    for z,rx,ry in [(500,47,31),(481,50,32),(462,55,35.5),(445,60,37),(427,63,37)]:
        ring = []
        for i in range(40):
            a = i*pi/20
            pleat = 1 + .016*cos(12*a+.045*z)
            ring.append(p.add((rx*sin(a)*pleat,-ry*cos(a)*pleat,z+.6*cos(4*a))))
        if top is None:
            p.face(ring,'cloth')
        else:
            p.join(ring,top,'cloth')
        top = ring
    saddle = [p.add((0,21,407)),p.add((0,0,399)),p.add((0,-21,406))]
    for s in [1,-1]:
        prev = [top[s*i] for i in range(21)]+saddle
        for z in (393,374,353,334,319,303,293,282,269):
            ring=[]
            for i in range(24):
                a=(i-2)*h
                zf = z - (2.8+4.3*sin(z*.091))*cos(a*2+.035*z)
                d = .65*sin(a*5+z*.043)+.38*cos(a*8-z*.088)
                if z<280: d-=2.7
                if i in (22,23): d-=.68
                x,y,w = leg(a,zf,d)
                ring.append(p.add((s*x,y,w)))
            p.join(ring,prev,lambda i: 'cloth_dark' if i in [20,21,22,16] else ('cloth_light' if i in [2,10,14] else 'cloth'),s<0)
            prev = ring
        p.face(prev[::-1],'cloth_dark',s<0)
    p.finish()


DARK = ['onyx','obsidian','obsidian','basalt','obsidian','onyx']
GREY = ['obsidian','basalt','basalt','steel','basalt','onyx']


def shard(p, proj, outline, mid, rng, palette=DARK, fire=(), cracks=(), glint=(), rim=.048):
    """A closed relief, split into rock facets with a narrow chipped chamfer."""
    c = proj(*mid)
    m = p.add(c)
    base = p.add(proj(mid[0],mid[1],-.9))
    contour = [proj(*xyz) for xyz in outline]
    def N(xyz):
        a,z,d=xyz
        return (proj(a,z,d+1)-proj(a,z,d)).normalized()
    normals = [N(xyz) for xyz in outline]
    # Clamp radial ordering around the crest. This prevents the chamfer from
    # pinching through the backing under tight curves at the ankles and heel.
    normal = N(mid)
    for _ in range(8):
        clean = True
        for i in range(len(contour)):
            a = contour[i-1]-c
            b = contour[i]-c
            area = normal.dot(a.cross(b))
            if area < .7:
                clean = False
                f = (.84-area)/(a.cross(normal).length_squared+b.cross(normal).length_squared)
                contour[i-1] += b.cross(normal)*f
                contour[i] += normal.cross(a)*f
        if clean:
            break
    inside = [pt.lerp(c,rim)+normal*.3 for pt in contour]
    ring = [p.add(pt) for pt in contour]
    bevel = [p.add(pt) for pt in inside]
    for i,pt in enumerate(contour):
        j = (i+1)%len(ring)
        p.face([base,ring[j],ring[i]],'onyx')
        p.face([ring[i],ring[j],bevel[j],bevel[i]],'edge' if i in glint else palette[2 if i%2 else 0])
        shade = palette[(i+rng.choice([0,0,1]))%len(palette)]
        p.face([bevel[i],bevel[j],m],shade)
        if i in fire:
            # Forked lip heating and tapering orange-to-red embers on the edge.
            q = inside[i]
            r = inside[j]
            a = q.lerp(r,rng.uniform(.28,.57))
            n = normals[i]
            pts = [q,a.lerp(c,.035)+n*.09,r]
            p.vein(pts,[.145,rng.uniform(.34,.56),.052],'lava')
            f = a.lerp(c,rng.uniform(.28,.65))
            p.vein([pts[1],pts[1].lerp(f,.54).lerp(q,.056),f],[.25,.155,.032],'ember')
        if i in cracks:
            a=inside[i]
            b = inside[j]
            q = c.lerp(a,.42)
            r = c.lerp(a,.71).lerp(b,.09)
            p.vein([a,r,q,c],[.27,.37,.235,.035],'lava')
            p.vein([r,r.lerp(b,.36),q.lerp(b,.58)],[.2,.135,.024],'ember')


def shell(p):
    prev=None
    for z,*_ in SECTIONS:
        if z>325: break
        ring = [p.add(leg(i*pi/9,z,-.3)) for i in range(18)]
        if prev:
            p.join(prev,ring,'onyx')
        else:
            p.face(ring[::-1],'onyx')
        prev=ring
    p.face(prev,'onyx')


def leg_armor(s,rng):
    p=Part('Rift • greave foundations',s)
    shell(p)
    # Half-diamond cuisses emerging from the knee into the cloth.
    for row in range(3):
        height = 277+row*20
        for k in range(-2,3):
            a = k*.70 + (.35 if row==1 else 0)
            z = height + (5 if row==1 else 0) - k*1.8
            border = [(a,z-17,3),(a+.40,z+4,1.15),(a+.28,z+10,.7),
                      (a,z+20,.12),(a-.40,z+4,1.1),(a-.21,z-9,2.8)]
            shard(p,leg,border,(a,z,4.2),rng,fire=[(5 if k<0 else 0)] if (k+row)%3==1 else [],
                  cracks=[0] if k==0 and row==1 else [],glint=(4,) if k==1 else ())
    # The flexor area has two narrow folds over the join with the cuisse.
    for start, bank in [(263,8),(277,-8)]:
            a = pi
            border=[(a,start-6,2.3),(a+.81,start+bank*.6-4,3.6),
                    (a+1,start+bank+6,1.3),(a+.3,start+7,1.8),
                    (a-.77,start-bank*.85+4,1.6),(a-.91,start-bank-4,2.4)]
            shard(p,leg,border,(a,start,4.8),rng,palette=['onyx','obsidian','onyx','obsidian','obsidian','onyx'])
    p.finish()

    p=Part('Caldera • overlapping greaves',s)
    for i,z in enumerate((47,71,96,121,146,172,199,226,250)):
        # Back facing u-shaped calf lames taper into a high recurved spur.
        for shift in (pi,):
            h = z-4
            border=[(shift,h-17,3),(shift+.73,h-8,3.1),(shift+1.56,h+9,3),
                    (shift+1.66,h+22,1),(shift+1.24,h+16,.2),
                    (shift,h+7,.0),(shift-1.23,h+18,.0),(shift-1.6,h+28,3.4),
                    (shift-1.59,h+14,2.3),(shift-.78,h-8,3.4)]
            shard(p,leg,border,(shift,h-5,5.3),rng,fire=(9,) if i in (1,3,6) else (),glint=(2,))
        # Distinct anterior and lateral ridges avoid the look of broad horizontal rings.
        z += (0,2,-1,2,0,1,2,-2,2)[i]
        for j in [-1,1]:
            a = j*1.28
            height = z + 3 + j*3
            tip = 9 if j==1 and i in (1,2,4,6,7) else 4
            border=[(a,height-16,3.4),(a+.57,height,3.7),(a+.62,height+15,3.7),
                    (a+.27*j,height+22+tip,tip),(a-.48,height+13,.6),
                    (a-.66,height+2,1.7),(a-.34,height-8,2.8)]
            shard(p,leg,border,(a,height+4,5.2),rng,fire=(6,) if (i+j*2)%3==0 else (),
                  glint=(1,) if i%2 else (2,))
        # Two overlapping facets make the ascending forked spine.
        twist = .07*sin(i*2.74)
        border=[(twist,z-20,5.2),(.65,z-7,4.6),(1.23,z+10,4.8),
                (1.37,z+23,3.7),(.73,z+12,1.6),(.16,z+6,.9),(-.64,z+15,.8),
                (-1.29,z+25,4.5),(-1.12,z+6,4.1),(-.47,z-11,4.2)]
        fire = [(0,1,9),(0,9,8),(1,8),(0,1,9),(9,8),(1,),(0,9,8),(1,9),(0,1)][i]
        shard(p,leg,border,(twist,z-4,6.1),rng,fire=fire,glint=(2,6),
              cracks=[0] if i in (0,1,3,4,6) else [8])
    # Fragmented quartz facets return across the flanks of the greaves.
    for i,z in enumerate((63,88,110,134,155,178,199,220,241)):
        for side in (-1,1):
            a=1.84*side
            if i%3==1: a+=.11
            h=z-6
            bank=side*6.5
            border=[(a-.15*side,h-15,4.6),(a+.27,h-2+bank,4.7),
                    (a+.48,h+7+bank,3.8),(a+.29*side,h+20,5.4),
                    (a-.42,h+7-bank*.85,3.9),(a-.34,h-4-bank,4)]
            shard(p,leg,border,(a,h+1,6.7),rng,
                  fire=(5,) if i in (0,2,5,7) else (),glint=(3,) if i%2 else ())
    p.finish()

    p=Part('Keystone • split poleyn',s)
    for j in [-1,1]:
        a = j*1.08
        border=[(a,244,2.1),(a+.38,261,4),(a+.47,288,3.3),
                (a+.25,304,6.2),(a,292,1.3),(a-.41,282,3),(a-.46,263,2.7)]
        shard(p,leg,border,(a,272,6.1),rng,fire=(6,5),glint=(2,))
    border=[(0,230,6.9),(.65,251,5),(.97,278,4.5),(.81,295,2.8),(.46,287,2.1),
            (0,279,2.2),(-.57,291,2.2),(-.97,294,3.9),(-.87,270,4.6),(-.69,250,5.1)]
    shard(p,leg,border,(0,261,9.3),rng,fire=(0,9,1,8),cracks=(0,),glint=(3,6))
    border=[(0,248,10.4),(.68,268,8),(.43,277,7.5),
            (0,297,8.7),(-.51,276,7.5),(-.67,265,8.6)]
    shard(p,leg,border,(0,265,15),rng,GREY,glint=(1,2,3,4))
    p.finish()


# March from toe cap to heel. Arch rises just behind the ball of the foot.
# longitudinal position, width, crest height, sole level, medial shift
BOOT = [
    (-59,2.9,8.3,1.7,-2.8),(-58,6.5,10.3,1,-2.6),(-55,10.5,12.8,.5,-2.4),
    (-50,13.8,15.7,0,-2),(-42,15.4,17,0,-1.8),
    (-33,16,19,0,-1.1),(-26,15.7,21,0,-.5),(-18,14,27,1,0),
    (-11,13,34,4,0),(-6,12.5,39,0,0),(4,13.2,42,0,0),(12,12.9,34,0,0),
    (16,11,28,.4,0),(18,8,23,.8,0)
]


def boot(a,q,d=0):
    width,crest,floor,shift = interp(BOOT,q)
    h = floor+5.7
    u = sin(a)*(width+d)+shift
    z = h+(crest-h+d)*cos(a)
    return local(73,6,.45,u,q,z)


def boot_armor(s,rng):
    p=Part('Cinder • arched sabatons',s)
    r=None
    for q,width,crest,floor,shift in BOOT:
        ring=[p.add(boot(i*pi/12,q)) for i in range(-6,7)]
        for side in [1,-1]:
            edge=[(1.01,floor+4),(.985,floor+1),(.91,floor)]
            for mul,z in (edge if side==1 else edge[::-1]):
                ring.append(p.add(local(73,6,.45,side*width*mul+shift,q,z)))
        if r:
            p.join(r,ring,lambda i:'ink' if i in (13,14,15,16,17) else ('obsidian' if i not in (12,18) else 'basalt'))
        else:
            p.face(ring[::-1],'obsidian')
        r = ring
    p.face(r,'onyx')
    p.finish()

    p=Part('Cinder • articulated lames',s)
    for j in [-1,1]:
        a=j*1.2
        for k in range(3):
            q = -39+17*k
            border=[(a,q-10,1.4),(a+.30,q-4,1.5),(a+.33,q+8,1.7),
                    (a+.12,q+11,.4),(a-.4,q+4,.5),(a-.52,q-6,1.2)]
            shard(p,boot,border,(a,q,2.4),rng,fire=(5,4) if k!=1 else (0,1),glint=(1,))
    # Separate toe combs close over the rounded leading edge.
    for k in range(-2,3):
        a=k*.58
        q = -58.7+k*k*.56
        border=[(a,q,1.1),(a+.29,q+3.5,2.0),(a+.26,-48.7,1.6),
                (a,-42,.3),(a-.29,-49,1.1),(a-.26,q+3.6,1.85)]
        shard(p,boot,border,(a,-53.2,3.3),rng,fire=(5,4) if k in (1,-1) else (),
              cracks=(0,) if k==0 else (),glint=(2,3))
    for i,q in enumerate((-46,-37,-29,-20,-12,-3)):
        border=[(-.04,q-6,2),(.68,q-4,2.3),(1.22,q+3,3.1),(1.26,q+7,1.5),
                (.51,q+4,1.3),(0,q+3,1.1),(-.6,q+6,1.4),
                (-1.19,q+10,2.1),(-1.08,q+3,2.6),(-.69,q-3,2.2)]
        shard(p,boot,border,(0,q,4.1),rng,
              fire=(1,8,9) if i in (0,2,4) else (8,),cracks=(0,) if i in (0,1,3) else [],glint=(0,3,6))
    # Stand-off points are rammed down into the ankle by their centre facet.
    for a in (1.45,-1.45,pi):
        border=[(a,10,4),(a+.69,22,3.1),(a+.57,38,2.3),(a,55,6.9),
                (a-.48,40,2.5),(a-.66,22,2.9)]
        shard(p,leg,border,(a,29,5.5),rng,fire=(0,5),glint=(2,3))
    p.finish()


def build():
    trousers()
    for s in [1,-1]:
        rng=Random(8754+s)
        leg_armor(s,rng)
        boot_armor(s,rng)
