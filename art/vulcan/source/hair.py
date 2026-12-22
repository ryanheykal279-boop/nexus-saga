"""Vulcan's silver mane. The guides are x, depth, height, half-breadth."""
from forge import *
from math import sin, cos, radians, pi
from random import Random
from mathutils import Vector

# Lenticular section. The off-centre crest rolls from root to tip.
BLADE = ((-1,0), (-.80,.46), (-.48,.67), (-.16,.64), (.15,1), (.56,.47),
         (.83,.38), (1,0), (.28,-.48), (-.51,-.39))
WHIP = ((-1,0), (-.28,.65), (.55,.49), (1,0), (0,-.5))
S,D,M,L,H = 'hair_shade','hair_dark','hair','hair_light','hair_glint'
PALETTE = [(S,D,D,D,D,D,S,S,S,S), (D,D,M,D,M,D,D,S,S,S),
           (D,M,M,M,M,M,D,D,S,D), (M,M,L,M,L,M,M,D,D,D),
           (M,L,L,M,L,L,M,D,D,D)]
def _sample(guide,t):
    u = t*(len(guide)-1)
    k = min(int(u),len(guide)-2)
    f = u-k
    a,b,c,d = [guide[max(0,min(len(guide)-1,j))] for j in range(k-1,k+3)]
    return b+(c-a+(2*a-5*b+4*c-d+(3*(b-c)+d-a)*f)*f)*(.5*f)

class Hair:
    def __init__(self, label):
        self.name = label
        self.v, self.f, self.m = [], [], []

    def finish(self):
        return mesh('Silver • '+self.name, self.v, self.f, self.m, smooth=True)

    def point(self,p):
        self.v.append(tuple(p))
        return len(self.v)-1

    def face(self,corners,mat):
        self.f.append(corners)
        self.m.append(mat)

    def lock(self,guide,tone=2,roll=.0,normal=None,depth=.31,accent=None,steps=None):
        # Keep the ribbon cross-section stable through turned-back tips.
        guide = [Vector(p) for p in guide]
        whip = max(v.w for v in guide) < 2.45
        section = WHIP if whip else BLADE
        n = len(section)
        steps = steps or 3*(len(guide)-1)
        pts = [_sample(guide,i/steps) for i in range(steps+1)]
        path = [p.xyz for p in pts]
        tangents = [(path[min(steps,i+1)]-path[max(0,i-1)]).normalized() for i in range(steps+1)]
        direction = [None]*(steps+1)
        mid = steps//2
        for order in (range(mid,steps+1),range(mid,-1,-1)):
            prev = None
            for i in order:
                t = tangents[i]
                surf = path[i] - Vector((0,0,min(702,path[i].z)))
                if normal:
                    surf = surf.normalized().lerp(Vector(normal).normalized(),.55)
                target = (surf - t*surf.dot(t)).normalized()
                if prev is not None:
                    r = tangents[prev].rotation_difference(t) @ direction[prev]
                    target = r.lerp(target,max(0,r.dot(target))*.32).normalized()
                direction[i] = target
                prev = i
        prev = [self.point(path[0])]*n
        rows=[]
        for i in range(1,steps+1):
            f = i/steps
            if i == steps:
                cur = [self.point(path[i])]*n
            else:
                t = tangents[i]
                norm = direction[i]
                angle = roll*(f-.35)
                norm = norm*cos(angle) + t.cross(norm)*sin(angle)
                side = norm.cross(t)
                w = max(.035,pts[i].w)*(.94-.19*max(0,(f-.55)/.45))
                cur = [self.point(path[i] + side*(x*w) + norm*(y*w*depth)) for x,y in section]
                rows.append((cur,norm,w))
            for k in range(n):
                j = (k+1)%n
                corners = [prev[k],cur[k],cur[j],prev[j]]
                mat = PALETTE[tone][k]
                if whip:
                    mat = [S,D,M,L,H][tone] if k<3 else D
                self.face(tuple(dict.fromkeys(corners)),mat)
            prev = cur
        # Silver slivers ride the ridge of selected locks.
        if not whip and tone>=2 and accent is not False:
            k = 1 if roll>0 else 4
            first,last = 1,len(rows)-2
            if accent == 2: first,last = 0,len(rows)-1
            for i in range(first,last+1):
                cur,norm,w = rows[i]
                p = Vector(self.v[cur[k]])
                q = Vector(self.v[cur[k+1]])
                f = (i-first)/(last-first)
                p += norm*.075
                q += norm*.075
                center = .32+.35*f
                d = .115*sin(f*pi)**.7
                if i in (first,last):
                    edge = [self.point(p.lerp(q,center))]*2
                else:
                    edge = [self.point(p.lerp(q,center+c*d)) for c in (-1,1)]
                if i>first:
                    self.face(tuple(dict.fromkeys([old[0],edge[0],edge[1],old[1]])), H if tone>=3 else L)
                old=edge

def _radial(a,r,z,w):
    return (r*sin(radians(a)), -r*1.055*cos(radians(a)), z, w)

def _cap():
    v=[]; faces=[]
    n=40
    # Concealed crown and nape under the top locks.
    for k,(z,r) in enumerate([(0,30),(710,32),(721,29),(730,21),(736,12)]):
        for i in range(n):
            t=2*pi*i/n
            h = z or 707 - 34*min(1,(1-cos(t))**1.65) + 3*cos(t*15)
            v.append((sin(t)*r,-cos(t)*r*1.075,h))
            if k:
                j,jn=(k-1)*n+i,(k-1)*n+(i+1)%n
                faces.append((j,jn,jn+n,j+n))
    top=len(v);v.append((1,0,738))
    low=len(v);v.append((0,0,695))
    for i in range(n):
        j=(i+1)%n
        faces.append((4*n+i,4*n+j,top))
        faces.append((j,i,low))
    mesh('Silver • concealed undercut',v,faces,S,smooth=True)

def _mane():
    rng=Random(88)
    rand=rng.uniform
    for layer,(label,count,start) in enumerate((('Nape',19,97),('Mantle',17,94),
                                                  ('Swept sides',16,62),('Crown',13,50))):
        group=Hair(label)
        for i in range(count):
            a = start + (360-2*start)*i/(count-1) + rand(-3,3)
            side = 1 if a<180 else -1
            back = max(0,-cos(radians(a)))
            sweep = side*(1-.5*back)+rand(-.9,.9)*back
            if layer==3:
                sweep = 1.45*side + sweep*.21
            if layer==2:
                sweep = .95*side + sweep*.34
            w=rand(5.8,8.2)
            high=rand(-4,4)
            roll=rand(-.85,.85)
            if layer==0:
                t=673-6*back+high
                path=[(a-10*sweep,24,710,0),(a,31,699,w),
                      (a+4*sweep,32+2*back,686,w*.85),
                      (a+5*sweep,30,677,w*.55),
                      (a+rand(-16,17),rand(25,33),t,0)]
                tone=rng.choice([0,0,1,1,2])
            elif layer==1:
                t=687-10*back+high
                path=[(a-23*sweep,22,718,0),(a-13*sweep,33,710,w*.85),
                      (a-5*sweep,37,698,w),(a+4*sweep,35,t+9,w*.52),
                      (a+13*sweep,rand(36,42),t,0)]
                tone=rng.choice([1,1,2,2,2])
            elif layer==2:
                t=696-5*back+high
                path=[(a-31*sweep,17,728,0),(a-22*sweep,30,725,w),
                      (a-7*sweep,38,711,w*1.12),(a+6*sweep,39,t+7,w*.54),
                      (a+16*sweep,rand(37,43),t+rand(-6,5),0)]
                tone=rng.choice([2,2,2,3])
            else:
                t=709-5*back+high
                path=[(a-43*sweep,3,734,0),(a-33*sweep,16,738+high*.25,w*.8),
                      (a-11*sweep,31,729,w*1.07),(a+6*sweep,37,t+9,w*.54),
                      (a+21*sweep,rand(40,44),t+rand(-5,4),0)]
                tone=rng.choice([2,3,3,4])
            group.lock([_radial(*p) for p in path],tone,roll,accent=(i%3!=0))
            if i%3==1 and layer>0:
                h,b,z,_=path[-2]
                f,r,t,_=path[-1]
                a0,b0,z0,_=path[-3]
                more=[(a0,b0-3,z0,0),(h,b+2,z+2,1.25),
                      (f,r+1,t,.58),(f+10*side,r+2,t+rand(3,8),0)]
                group.lock([_radial(*p) for p in more],tone,roll*.6,steps=12)
        group.finish()

def _fringe():
    # Individually combed layers around the temples and cheekbones.
    layer=Hair('Temple wisps')
    for s in (-1,1):
        def side(pts,tone,twist):
            layer.lock([(s*x,y,z+(1.2*s if i>1 else 0),w) for i,(x,y,z,w) in enumerate(pts)],
                       tone,s*twist,(.6*s,-1,0))
        side([(11,-11,726,0),(23,-18,715,8),(31,-14,700,7),(29,-14,686,4),(33,-13,676,0)],1,.2)
        side([(20,-15,715,0),(27,-23,705,7),(28,-24,691,4),(24,-26,682,2),(19,-29,678,0)],2,-.65)
        side([(21,-16,709,0),(34,-9,700,6),(34,-11,690,3),(31,-12,681,1.8),(36,-13,677,0)],2,.65)
        side([(26,-12,710,0),(31,-19,699,3),(32,-18,688,1),(28,-20,680,0)],3,-.4)
        side([(21,-21,701,0),(26,-27,696,2),(24,-28,685,1.1),(25,-27,681,0)],2,.6)
        side([(22,-11,727,0),(32,-17,716,7),(36,-10,704,6),(42,-6,698,3),(46,-4,700,0)],2,.23)
        side([(21,-15,724,0),(32,-19,716,4),(39,-15,703,1.6),(45,-14,696,.65),(47,-14,699,0)],3,.2)
        side([(16,-17,727,0),(27,-24,714,7),(32,-23,705,4),(40,-16,702,0)],3,.67)
        side([(21,-25,710,0),(28,-30,699,2),(27,-29,687,1),(22,-30,679,0)],3,.45)
        side([(12,-16,722,0),(26,-28,711,3),(33,-26,701,1.5),(34,-25,693,0)],3,-.81)
        side([(24,-12,713,0),(32,-13,704,5),(38,-11,696,2),(39,-11,689,0)],2,.6)
        side([(16,-17,718,0),(28,-23,708,5),(31,-23,697,3),(37,-19,690,0)],2,-.74)
    layer.finish()
    g=Hair('Fringe')
    def front(pts,tone,twist,depth=.32):
        g.lock(pts,tone,twist,(0,-1,.1),depth)
    front([(5,-16,725,0),(-6,-26,727,8),(-17,-33,713,9),(-24,-31,704,6),(-30,-22,688,0)],1,-.45)
    front([(7,-18,729,0),(12,-27,724,9),(17,-34,711,8),(19,-34,699,4),(22,-33,688,0)],1,.9)
    front([(1,-23,727,0),(-5,-33,717,9),(-8,-37,709,7),(-8,-38,699,4),(-12,-37,694,0)],1,.1)
    front([(7,-15,727,0),(5,-32,728,9),(2,-39,715,7),(2,-40,702,5),(-5,-40,688,0)],2,-.9)
    front([(8,-20,730,0),(18,-28,728,8),(24,-32,712,7),(28,-29,699,5),(26,-27,687,0)],2,.5)
    front([(5,-23,731,0),(-3,-38,718,6),(-1,-41,709,4),(5,-41,699,2),(1,-40,687,0)],3,.95)
    front([(7,-20,729,0),(11,-32,724,6),(11,-39,713,7),(8,-43,706,4),(2,-45,701,0)],3,-.85)
    front([(9,-22,728,0),(18,-34,719,6),(18,-38,706,4),(23,-35,690,0)],3,-.3)
    front([(6,-20,727,0),(-7,-32,725,9),(-16,-39,714,7),(-20,-37,702,5),(-24,-33,693,0)],2,.68)
    front([(5,-21,730,0),(-10,-31,726,7),(-23,-33,713,7),(-34,-26,705,4),(-41,-21,708,0)],3,.75)
    front([(5,-24,728,0),(-5,-37,724,6),(-10,-41,713,4),(-12,-40,701,2),(-9,-38,692,0)],3,-.75)
    front([(3,-26,727,0),(-11,-35,721,5),(-19,-40,715,4),(-29,-37,710,0)],3,.4)
    front([(-6,-35,713,0),(-3,-42,705,1.3),(1,-43,699,.9),(2,-43,694,0)],3,-.2)
    front([(5,-24,727,0),(12,-35,722,3),(16,-42,709,2),(14,-41,701,0)],3,-.6)
    front([(-15,-34,708,0),(-20,-38,703,1.2),(-21,-36,696,.55),(-19,-34,693,0)],3,.42)
    front([(-6,-33,723,0),(-12,-40,710,1.1),(-16,-41,702,.6),(-14,-40,697,0)],3,.45)
    front([(18,-30,715,0),(22,-36,707,1.4),(26,-34,697,.6),(25,-32,690,0)],2,.5)
    front([(7,-30,724,0),(8,-40,714,1.8),(5,-45,705,.9),(-1,-46,702,0)],3,-.45)
    front([(5,-25,727,0),(2,-36,724,1.6),(1,-41,716,.9),(-2,-43,711,0)],1,-.3)
    g.finish()

def _part():
    g=Hair('Cowlick')
    def swirl(pts,tone,twist,depth=.29):
        g.lock(pts,tone,twist,(0,-.8,.6),depth)
    swirl([(6,-16,729,0),(-6,-20,739,7),(-22,-18,732,8),(-33,-10,724,4),(-42,-6,727,0)],2,-.6)
    swirl([(6,-22,729,0),(-7,-25,735,7),(-22,-26,726,7),(-36,-18,718,4),(-43,-17,722,0)],3,.3)
    swirl([(7,-25,728,0),(-3,-30,733,6),(-16,-34,726,6),(-27,-31,717,2),(-34,-26,717,0)],4,.7)
    swirl([(8,-21,728,0),(18,-25,735,6),(29,-21,727,7),(35,-15,717,4),(42,-13,717,0)],3,.8)
    swirl([(8,-25,726,0),(18,-31,728,5),(25,-33,720,4),(32,-30,713,0)],4,.4)
    swirl([(6,-21,731,0),(9,-14,741,4),(-2,-11,744,5),(-16,-7,741,3),(-24,-3,745,0)],3,-1)
    swirl([(8,-21,731,0),(18,-15,738,4),(25,-10,738,2),(31,-6,741,0)],3,.95)
    swirl([(8,-16,734,0),(11,-10,745,2),(5,-8,752,1.2),(-5,-7,752,.7),(-14,-7,746,0)],3,.2)
    swirl([(5,-13,736,0),(3,-8,746,1.5),(-9,-6,748,.7),(-14,-8,745,0)],3,.2)
    swirl([(4,-17,726,0),(5,-26,733,5),(15,-36,726,3),(18,-38,717,0)],2,.8)
    swirl([(7,-15,724,0),(10,-27,731,4),(22,-34,723,3),(27,-32,714,0)],3,.7)
    swirl([(6,-17,728,0),(2,-29,735,3),(-11,-34,729,2),(-23,-34,720,0)],3,-.1)
    swirl([(5,-19,729,0),(-7,-24,739,2),(-23,-21,733,1),(-33,-19,735,0)],3,-.1)
    swirl([(1,-18,731,0),(16,-16,740,3),(28,-13,737,1),(32,-11,739,0)],3,.7)
    for s in (-1,1):
        def tip(pts,tone):
            swirl([(s*x,y,z+s*1.5,w) for x,y,z,w in pts],tone,s*.4)
        tip([(12,-16,730,0),(25,-10,733,2),(35,-6,735,1),(37,-4,740,.5),(33,-5,744,0)],3)
        tip([(27,-11,717,0),(39,-6,709,2),(47,-4,710,.9),(48,-1,716,0)],2)
        tip([(25,-7,725,0),(37,-7,722,1.5),(43,-6,725,.75),(45,-6,731,0)],3)
        tip([(32,-12,700,0),(40,-13,692,1),(43,-16,685,.65),(40,-18,681,0)],2)
    # Dark V at the parting and narrow sunlit guard hairs.
    swirl([(8,-20,731,0),(6,-30,732,1.5),(3,-36,729,1.4),(1,-40,724,0)],1,.3)
    swirl([(6,-20,733,0),(11,-31,730,1.5),(15,-36,727,.7),(19,-38,722,0)],1,-.4)
    swirl([(5,-20,734,0),(4,-31,734,1.5),(-3,-36,732,.9),(-10,-39,729,0)],2,.6)
    swirl([(9,-20,732,0),(15,-30,735,2.5),(22,-34,730,.9),(27,-36,722,0)],3,.3)
    swirl([(5,-18,729,0),(-6,-28,739,1.2),(-14,-29,739,.7),(-25,-27,735,0)],3,.7)
    swirl([(2,-26,727,0),(-7,-36,725,1.2),(-18,-39,720,.65),(-24,-37,719,0)],2,-.2)
    g.finish()

def _wind():
    h=Hair('Wind comb')
    for s in (-1,1):
        def sweep(pts,k=2,twist=.35):
            h.lock([(x*s,y,z+1.65*s,w) for x,y,z,w in pts],k,twist*s,(s,.2,.4))
        sweep([(17,-12,724,0),(30,-11,730,5),(38,3,718,6),(39,18,715,3),(35,30,719,0)],3,-.2)
        sweep([(18,-4,727,0),(34,-5,726,6),(42,9,710,6),(41,26,703,3),(36,36,704,0)],2,-.2)
        sweep([(18,-8,723,0),(33,-11,716,5),(42,-3,705,5),(45,12,699,2),(43,22,703,0)],3,.4)
        sweep([(30,2,708,0),(36,13,706,4),(37,25,694,5),(33,35,688,2),(30,42,693,0)],2,.4)
        sweep([(23,5,705,0),(32,15,700,5),(37,26,686,3),(36,34,683,1),(32,40,686,0)],2,.4)
        sweep([(15,5,734,0),(28,6,733,4),(34,17,724,4),(31,32,721,2),(25,40,726,0)],3,.56)
        sweep([(25,5,729,0),(36,12,725,2),(37,23,721,1),(36,30,720,.5),(31,37,727,0)],3,.69)
        sweep([(33,7,705,0),(44,14,705,2),(43,25,700,1),(41,33,702,.6),(37,36,709,0)],3,.55)
        sweep([(23,15,691,0),(33,18,686,3),(36,21,678,2),(34,23,670,0)],1,.4)
    def back(pts,k=2,twist=.4):
        h.lock(pts,k,twist,(0,.93,.35))
    back([(14,9,725,0),(18,24,735,6),(5,34,728,8),(-11,37,715,4),(-27,32,711,0)],3)
    back([(14,14,722,0),(8,31,730,6),(-7,40,717,7),(-12,43,702,4),(-9,42,695,0)],2)
    back([(8,15,727,0),(7,30,730,4),(-12,36,725,3),(-22,36,724,1),(-30,28,727,0)],3)
    back([(20,13,724,0),(23,29,720,6),(15,39,708,8),(8,42,702,5),(-4,44,698,0)],3)
    back([(11,34,719,0),(4,40,711,6),(3,45,698,4),(8,45,689,0)],2)
    back([(-25,15,719,0),(-18,33,715,6),(-9,42,704,4),(-5,43,690,0)],2)
    back([(-19,11,729,0),(-14,16,739,6),(2,26,738,6),(15,30,732,4),(31,24,731,0)],3)
    back([(2,3,730,0),(10,13,738,4),(18,23,733,3),(26,26,731,1.5),(34,21,736,0)],3)
    h.finish()

def _spiral():
    # Roots follow an off-centre spiral over the top, readable from above.
    whorl=Hair('Whorl')
    def arc(pts,k=2,twist=.3):
        whorl.lock(pts,k,twist,(0,0,1),.31)
    arc([(4,-18,729,0),(-10,-8,737,6),(-18,7,737,8),(-19,20,735,5),(-27,31,730,0)],2,.42)
    arc([(6,-17,730,0),(4,-5,739,7),(-3,8,743,9),(-6,21,738,7),(-18,33,733,0)],2,-.49)
    arc([(10,-15,731,0),(19,0,736,8),(18,12,736,9),(16,27,732,6),(21,38,720,0)],2,.5)
    arc([(5,-20,731,0),(10,-5,740,6),(7,9,742,8),(1,25,736,6),(5,32,728,0)],3,.32)
    arc([(1,-15,731,0),(-8,-5,741,6),(-17,6,740,6),(-15,22,737,4),(-19,30,735,0)],3,-.12)
    arc([(5,-11,731,0),(-4,-1,743,4),(-10,11,743,4),(-8,22,742,1),(-13,30,740,0)],3,-.32)
    arc([(6,-17,730,0),(4,-9,741,5),(0,4,745,4),(0,15,743,3),(-4,23,742,0)],3,.1)
    arc([(8,-13,733,0),(13,-4,741,4),(12,11,741,6),(7,22,738,3),(5,30,736,0)],3,.3)
    arc([(9,-18,734,0),(15,-9,739,1.2),(15,1,741,.9),(14,15,740,1.1),(17,27,738,0)],3,.7)
    arc([(4,-10,737,0),(6,-1,744,1.3),(5,10,746,1),(2,19,743,.4),(0,25,742,0)],3,.1)
    whorl.finish()
    n=Hair('Nape feathers')
    for i in range(11):
        a = 110+i*14
        k = 1 if a<180 else -1
        t = 669+(i*5%7)-abs(sin(radians(a)))*2
        path=[(a+14*k,30,704,0),(a+11*k,37,693,4),
              (a+6*k,38,687,5.8),(a-3*k,35,t+8,3.6),
              (a-8*k,36,t,0)]
        n.lock([_radial(*p) for p in path], 1+i%2,.45*k)
    n.finish()

def build():
    _cap()
    _mane()
    _fringe()
    _part()
    _wind()
    _spiral()
