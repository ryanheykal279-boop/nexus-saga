"""Vulcan V01 • sculpted head, orbital armour, irides, ears.
Units follow the turnaround grid. The head faces -Y with +Z upward.
"""
from forge import mesh, tube
from math import sin, cos, exp, pi
from random import Random

# Cranium and jaw meridians. Z, transverse radius, front, rear, max-width Y.
PROFILE = [
    (660,1.9,-24,-21,-22), (660.8,4,-25.5,-17,-21),
    (662,6,-26.7,-11,-18), (664,9,-27.7,-5,-16),
    (666,12,-28.0,1,-13),(668,15,-28.1,6,-11),
    (670,18,-29.25,10,-8),(671,19.4,-29.5,12,-7),
    (672,20.6,-29.65,14,-6), (674,23,-29.45,18,-5),
    (676,24.7,-29.8,21,-4), (680,27.4,-30.0,26,-2),
    (684,29.5,-30.7,29,-1),(688,30.8,-31.4,32,0),
    (693,31.6,-33.8,33.5,0),(698,32,-34,34,0),
    (706,31.8,-33,34.2,0), (711,31,-31,34,1),
    (718,29,-29,32,1), (723,26,-26,29,1),
    (727,23,-22.5,25,1), (730,19,-18,21,1),
    (733,14.8,-14,16,1), (735,10,-9,11,1),(736.5,5,-4,6,1)]
# Narrow angle from mandible to chin in the master portrait.
PROFILE=[(z,w*(1.-.14*exp(-((z-671.)/10.)**2)),a,b,c) for z,w,a,b,c in PROFILE]
# A sharp bridge, kicked tip and concave subnasale.
NOSE = [(674,0,2),(675,.5,2),(675.7,1.8,2.5),(676.4,4.7,3.7),
        (677.15,8.2,3.8),(677.7,9.15,3.4),(678.4,8.25,3.15),
        (679.4,7.2,3.05),(681,6.0,3.2),(683.5,4.3,3.6),
        (686,3.1,4.1),(689,2.05,4.3),(692,0,5)]


def sample(rows,z):
    if z <= rows[0][0]:
        return rows[0][1:]
    for a,b in zip(rows, rows[1:]):
        if z <= b[0]:
            f=(z-a[0])/(b[0]-a[0])
            return tuple(i+(j-i)*f for i,j in zip(a[1:],b[1:]))
    return rows[-1][1:]


def front(x,z):
    w,y,_,ym=sample(PROFILE,z)
    d,h=sample(NOSE,z)
    x=abs(x)
    k=min(1.0,x/w)
    # Full cheeks and slightly flattened mid-face carved away below the brow.
    y=ym+(y-ym)*max(0,1-k**2.28)**.5
    y-=.73*d*max(0.,1-(x/h)**1.13)
    y-=.85*exp(-((x-2.9)/1.25)**2-((z-676.8)/1.3)**2)
    y-=1.74*exp(-((x-14)/7.6)**2-((z-681)/5.4)**2)
    y+=.92*exp(-((x-12)/7.8)**2-((z-688.5)/3.)**2)
    y-=1.2*exp(-((x-11)/7.)**2-((z-693.3)/2.)**2)
    y-=.62*exp(-((z-672)/.68)**2-(x/5)**4)
    y-=.72*exp(-((z-670.3)/.72)**2-(x/4.5)**4)
    y+=.35*exp(-((z-669)/.7)**2-(x/5.2)**4)
    return y-2.35*max(0,1.-max(z-663,0)/10.)*max(0.,1.-k**2)**.5


def head():
    levels=sorted(set([a[0] for a in PROFILE]+[a[0] for a in NOSE]+[
        665,667,669,670.35,670.75,671.45,673,682.3,685,687,690.4,694.8,702]))
    # Extra meridians in nose and lip area.
    pos=[.022,.045,.073,.101,.126,.167,.212,.26,.31,.36,.41,.46,
         .51,.56,.61,.66,.71,.76,.81,.85,.89,.924,.95,.973,.988,.997,1.]
    u=[-i for i in reversed(pos)]+[0.]+pos
    vert=[]; faces=[]
    for z in levels:
        w,y,yb,ym=sample(PROFILE,z)
        vert.extend((i*w,front(i*w,z),z) for i in u)
        for i in range(1,25):
            a=pi*i/25
            vert.append((w*cos(a),ym+(yb-ym)*sin(a),z))
    n=len(u)+24
    for i in range(len(levels)-1):
        for j in range(n):
            a=i*n+j;b=i*n+(j+1)%n
            faces.append((a,b,b+n,a+n))
    for k,center,rev in [(0,(0,-24.,659.85),True),
                         (len(vert)-n,(0,1,737),False)]:
        for j in range(n):
            a=k+j;b=k+(j+1)%n
            faces.append((b,a,len(vert)) if rev else (a,b,len(vert)))
        vert.append(center)
    mesh('Vulcan • Jaw / cranium',vert,faces,'skin',True)


class Relief:
    """Group contiguous colour patches as one mesh with outward-facing facets."""
    def __init__(self, side):
        self.s=side
        self.v=[];self.f=[];self.m=[]
        self.index={}

    def point(self,x,z,depth):
        return (self.s*x,front(x,z)-depth,z)

    def poly(self,mat,*pts):
        # x,z,lift triplets; planar winding seen from -Y.
        pts=tuple(dict.fromkeys(pts))
        a=sum(p[0]*q[1]-q[0]*p[1] for p,q in zip(pts,pts[1:]+pts[:1]))
        if abs(a)<.0001:
            return
        if a*self.s<0:
            pts=tuple(reversed(pts))
        face=[]
        for p in pts:
            if p not in self.index:
                self.index[p]=len(self.v)
                self.v.append(self.point(*p))
            face.append(self.index[p])
        self.f.append(tuple(face))
        self.m.append(mat)

    def stripe(self,mat,pts,widths):
        # Tapered line lying flush with the face
        sides=[]
        for i,(x,z,d) in enumerate(pts):
            a,b=pts[max(i-1,0)],pts[min(i+1,len(pts)-1)]
            nx,nz=a[1]-b[1],b[0]-a[0]
            r=widths[i]/max(.00001,(nx*nx+nz*nz)**.5)
            sides.append(((x-nx*r,z-nz*r,d),(x+nx*r,z+nz*r,d)))
        for a,b in zip(sides,sides[1:]):
            self.poly(mat,a[0],b[0],b[1],a[1])

    def finish(self,name):
        mesh(name+('.L' if self.s==1 else '.R'),self.v,self.f,self.m)


def features():
    for s in (1,-1):
        m=Relief(s)
        m.poly('skin_dark',(0,675.0,.18),(0,677.25,.22),(1.1,677,.28))
        m.poly('skin_dark',(0,675.0,.18),(1.1,677,.28),(3.6,676.75,.18))
        m.poly('ink',(2,675.97,.26),(2.9,676.36,.31),(3.55,676.35,.29),(2.85,676.05,.33))
        if s==1:
            m.poly('skin_light',(0,677.8,.23),(.52,678.55,.23),(.07,682,.25))
        # Restrained, stern Cupid's bow.
        m.stripe('ink',[(0,671.38,.2),(1.8,671.49,.2),(4.3,671.45,.19),
                        (6.4,671.23,.2),(7.45,670.94,.16)],
                        [.16,.19,.21,.22,.018])
        m.poly('skin_dark',(5.8,671.4,.16),(7.2,671.39,.25),(7.8,670.65,.2))
        m.poly('skin_dark',(0,668.22,.12),(0,669.2,.19),(2.94,669.12,.16))
        m.poly('skin_light',(0,670.1,.19),(0,670.42,.2),(2.3,670.35,.21))
        m.finish('Lips • nose planes')

EYE_L=4.05
EYE_R=20.7
CX,CZ,R=11.88,689.,2.97


def socket(x):
    t=max(.0,min(1.,(x-EYE_L)/(EYE_R-EYE_L)))
    rise=686.+5.4*t
    f=max(0.,sin(pi*t))
    return rise-2.25*f**.91,rise+1.39*f**.93


def cornea(x,z):
    # Anterior bulge, shallow so the side view follows the brow line.
    return max(1.0,front(x,z)+33.28-.021*(x-7.5)**2-.024*(z-688.4)**2)


def eye(side):
    m=Relief(side)
    n=24
    arc=[]
    for i in range(n+1):
        f=i/n
        x=EYE_L+(EYE_R-EYE_L)*f
        lo,hi=socket(x)
        w=.5*(lo+hi)
        h=max(0.,sin(pi*f))
        row=[]
        for z,dd in ((lo-.38*h,.20),(lo,.13),(w+.24*(hi-lo),0),
                     (hi,.09),(hi+1.25*h,.13)):
            row.append((x,z,cornea(x,z)+dd))
        arc.append(row)

    for i,(a,b) in enumerate(zip(arc,arc[1:])):
        for j,col in enumerate(['ink','eye','skin_dark','ink']):
            if j==1 and (i<4 or i>=n-3): col='skin_dark'
            pts=[a[j],b[j],b[j+1],a[j+1]]
            if i==0:
                pts=pts[1:]
            elif i==n-1:
                pts.pop(2)
            m.poly(col,*pts)

    # Knife-shaped lashes cutting across volcanic plates.
    for flip in (-1,1):
        path=[];widths=[]
        for i in range(29):
            f=i/28
            x=EYE_L+(EYE_R-EYE_L)*f
            z=socket(x)[int(flip>0)]
            w=max(0.,sin(pi*f))
            z+=flip*w*(.74 if flip==1 else .20)
            path.append((x,z,cornea(x,z)+.43))
            widths.append((.36+.43*w) if flip==1 else (.03+.22*w))
        m.stripe('ink',path,widths)
    m.poly('ink',(18.3,691,1.95),(20.8,691,1.6),(23.9,693.5,1.45),(19.5,692.1,1.7))
    m.poly('obsidian',(17,688.45,2.08),(21.5,691.25,1.37),(19.,688.55,1.54))
    m.poly('ink',(3.78,685.75,1.26),(5.,687.45,1.56),(6.,686.1,1.65))
    # Incandescent orange iris with limbal ring, corona and vertical pupil.
    # Clip the rings to the actual almond aperture at each angle.
    def pos(a,r,q=0):
        x=CX+cos(a)*R*r
        z=CZ+sin(a)*R*r
        return x,z,cornea(x,z)+.18+q
    rng=Random(8602)
    rings=[]
    for i in range(57):
        a=2*pi*(i%56)/56
        l,h=.0,1.06
        for j in range(15):
            t=(l+h)/2
            xx,zz,dd=pos(a,t)
            lo,hi=socket(xx)
            if lo<=zz<=hi:
                l=t
            else:
                h=t
        rings.append([pos(a,min(r,l)) for r in (0,.35,.49,.74,.91,.95,1.06)])
    for i,(a,b) in enumerate(zip(rings,rings[1:])):
        low=sin(2*pi*(i+.5)/56)<-.12
        for j,c in enumerate(['ink','iris',rng.choice(['lava','iris','ember']) if low else 'scoria',
                              rng.choice(['gold','lava','lava','lava']) if low else 'iris',
                              'ember','ink']):
            pts=[a[j],b[j],b[j+1],a[j+1]]
            if j==0: pts=pts[1:]
            m.poly(c,*pts)
    # Pointed pupil with a pair of reflected light shapes held to camera left.
    for i in range(20):
        pts=[(CX,CZ,cornea(CX,CZ)+.27)]
        for a in (2*pi*i/20,2*pi*((i+1)%20)/20):
            x=CX+.69*cos(a)
            z=CZ+1.31*sin(a)
            pts.append((x,z,cornea(x,z)+.30))
        m.poly('ink',*pts)
    for ox,oz,w in [(-1.27,.13,.27),(-.8,-.07,.105),(1.25,-1.44,.095)]:
        x=CX+side*ox;z=CZ+oz
        m.poly('white',*((x+u*w,z+v*w,cornea(x,z)+.45) for u,v in
            [(-1,0),(-.3,.74),(.8,.68),(1,.15),(.2,-.76),(-.7,-.76)]))
    m.finish('Sunfire • sclera and iris')


def mask(side):
    m=Relief(side); rng=Random(77+side)
    edge=[(0,685.0),(1.7,686.1),(2.2,685.5),(3.6,686.0),(4,684.8),
          (6.8,685.3),(7.6,683.7),(8.2,684.0),(9.1,683.1),(11,684.1),
          (12.5,683.15),(14,684.1),(15.6,683.55),(17.,681.7),(17.8,682.2),
          (18.7,684.4),(21,682.45),(21.5,683.8),(23,682.9),(24.7,685.2),
          (25.65,684.8),(26.6,686.3),(27.4,685.4),(28.,688.1),(29,689.3),
          (29.45,691.8)]
    rows=[]
    for i,(x,z) in enumerate(edge):
        if side<0 and i>3:
            z+=rng.uniform(-.72,.65)
        low,high=socket(x)
        plateau=694.0+.18*x
        top=706.+.25*x+1.1*sin(x*.9)
        if x>23: top=712.-(x-23)*2.2
        v=[z,max(z+.4,low-.82),max(z+.94,low+.35),max(z+1.4,high+.46),
             max(z+1.8,high+1.3),max(z+2.5,plateau-1.45),plateau,plateau+.45*(top-plateau),top]
        row=[]
        for j,h in enumerate(v):
            if j and h<=row[-1][1]+.1:
                h=row[-1][1]+.1
            d=[.23,.54,.54,.53,.64,.62,.55,.55,.6][j]
            row.append((x,h,d+(rng.uniform(-.1,.09) if x else 0)))
        rows.append(row)
    # Broken glass tessellation, reflecting ambient light above the eyes.
    for i,(a,b) in enumerate(zip(rows,rows[1:])):
        for j in range(8):
            if j==0:
                mats=['basalt','obsidian','obsidian','skin_dark']
            elif j<=4:
                mats=['onyx','obsidian','onyx','basalt']
            else:
                mats=['obsidian','basalt','onyx','obsidian']
            m.poly(rng.choice(mats),a[j],b[j],a[j+1])
            m.poly(rng.choice(mats),b[j],b[j+1],a[j+1])
    # Strong frown, thick at inner front, drawn into ash at the tips.
    brow=[(.35,688.45,1.46),(3.3,689.2,1.8),(6.25,690.35,2.14),
          (10.,692.05,2.14),(15.6,694.,2.),(21,695.2,1.71),(25.2,695.1,1.03)]
    m.stripe('ink',brow,[.04,1.1,1.24,1.25,1.01,.62,.03])
    m.stripe('basalt',[(x,z+1.4,d+.06) for x,z,d in brow],
             [.02,.3,.45,.38,.19,.08,.01])
    m.stripe('scoria',[(3.5,688.4,2.08),(7.4,690.,2.35),
                       (12.5,692.04,2.59),(17.9,693.45,2.25)],
             [.005,.14,.16,.006])
    m.stripe('ember',[(6.5,689.6,2.39),(8.7,690.56,2.49),(10.8,691.37,2.65)],
             [.004,.061,.007])
    m.stripe('edge',[(20.,689.57,1.92),(21.,690.68,2.1),(22.3,691.44,1.91)],
             [.003,.15,.012])
    # Central glabella and split ridges.
    m.poly('obsidian',(0,686.8,1.56),(3.15,692.0,1.7),(.0,694.8,1.74))
    m.poly('onyx',(0,694.8,1.74),(3.15,692.,1.7),(5.3,696.4,1.4))
    m.poly('basalt',(0,694.8,1.74),(5.3,696.4,1.4),(0,701.,1.27))
    m.stripe('ink',[(0.,685.42,.62),(1.45,686.8,1.5),(2.28,686.25,1.3),
                     (4.85,687.82,1.34)], [.055,.38,.18,.01])
    # Cheek fragments.
    for i in range(44):
        x0,z0=rng.choice(edge[1:21]); z=z0-rng.random()**2*3.6
        x=x0+rng.uniform(-.33,.33)
        size=rng.uniform(.05,.46)*(1. if i%3 else 1.2)
        m.poly(rng.choice(['onyx','obsidian','skin_dark']),(x-size,z+.31,.3),
               (x+size,z+.67,.31),(x+size*.17,z-size*1.9,.22))
    # Flush chips at temporal margin and small tear-duct shards.
    m.poly('obsidian',(5.1,685.83,.82),(8.,684.84,1.16),(6.5,683.72,.75))
    m.poly('basalt',(18.7,684.4,.97),(20.45,685.61,1.02),(20.15,682.27,.61))
    m.poly('onyx',(17.1,681.75,.33),(18.8,684.43,.94),(18.86,682.31,.37))
    m.poly('obsidian',(17.1,681.75,.33),(18.86,682.31,.37),(17.,680.21,.25))
    m.poly('skin_dark',(23.,683.3,.51),(24.,684.1,.53),(22.4,680.88,.36))
    m.poly('basalt',(21.,681.4,.36),(21.15,682.31,.31),(20.17,681.81,.41))
    m.finish('Ashen mask • volcanic scales')

    veins=Relief(side)
    def vein(pts,r,depth=.91):
        w=[r*(1-rng.random()*.48) for x,z in pts]
        w[0]*=.16; w[-1]*=.085
        p=[(x,z,depth) for x,z in pts]
        veins.stripe('ink',p,[2.1*v for v in w])
        veins.stripe('ember',[(x,z,d+.06) for x,z,d in p],w)
        if r>.11:
            veins.stripe('lava',[(x,z,d+.11) for x,z,d in p],[.53*v for v in w])
    vein([(4.5,684.9),(7.,685.18),(9.,684.5),(11.5,684.9),(13.7,684.38),
          (16.4,685.36),(17.7,684.8),(19.1,686.29),(21.45,686.74),
          (22.17,688.5),(24.6,690.6),(24.78,692.3),(26.,693.15)],.154)
    vein([(13.,686.2),(13.7,684.38),(12.9,683.47),(13.38,682.61),(12.55,681.1)],.09)
    vein([(18.2,686.4),(17.7,684.8),(17.25,683.3),(15.26,681.3),
          (15.45,680.25),(13.4,677.3)],.111,.88)
    vein([(22.,689.1),(22.17,688.5),(23.39,688.35),(25.49,687.02),(26.,685.77)],.107)
    vein([(26.05,692.85),(26.01,694.87),(27.42,696.53),(27.,699.73)],.15)
    vein([(8.1,695.23),(10.,696.8),(10.15,698.99),(11.8,700.21),
          (12.25,701.4),(14.,702.3)],.09)
    vein([(1.8,686.85),(2.35,685.4),(2.18,684.7),(2.8,683.9)],.056)
    veins.finish('Fissure • temples')


def pinna(s):
    # Swept helix, conchal bowl and lobe.
    def p(u,v,d):
        return (s*(30.25+.68*u+.73*d),.1+.73*u-.68*d,684.35+v)
    pts=[(0,0,1.4),(.64,-1,.94),(.77,-.05,.89),(.87,.77,1.),
          (1.0,-.64,1.),(.84,-1.45,1.),(.0,-2.,1.)]
    n=26;verts=[];faces=[];mats=[]
    for k,(r,depth,scale) in enumerate(pts):
        for j in range(n if r else 1):
            t=2*pi*j/n
            x=6*r*cos(t)*(1+.21*sin(t))+r*sin(t)*3.25
            z=9.45*r*sin(t)*scale
            d=depth+1.32-.36*r*sin(t)
            if not r: d= .4 if k==0 else -2.34
            verts.append(p(x,z,d))
    for j in range(n):
        a=j+1; b=(j+1)%n+1
        faces.append((0,a,b));mats.append('skin_dark')
        for k in range(4):
            faces.append((a,a+n,b+n,b))
            mats.append(['skin_dark','skin_light','skin','skin'][k])
            a+=n;b+=n
        faces.append((a,len(verts)-1,b));mats.append('skin')
    mesh('Ear • concha'+('.L' if s==1 else '.R'),verts,
          faces if s==1 else [f[::-1] for f in faces],mats,True)
    for name,col,row in [
        ('Inner helix','skin',[(.15,-5.5,1.46,.14),(.9,-4.,1.64,.8),
                (1.58,-1.8,1.55,.98),(1.,.7,1.52,.79),(-.15,2.28,1.7,.78),
                (-1.16,3.78,1.77,.17)]),
        ('Ear fork','skin',[(1.,.7,1.44,.46),(2.22,2.25,1.35,.59),(3.62,3.32,1.29,.24),
                       (4.16,4.22,1.54,.05)]),
        ('Tragus','skin',[(-2.45,-3.9,1.64,.26),(-1.19,-2.76,1.84,.82),(-2.,-.66,1.58,1.),
                     (-2.6,.43,1.62,.27)])]:
        tube(name+('.L' if s==1 else '.R'),[p(*q[:3]) for q in row],[q[3] for q in row],col,8)


def build():
    head()
    features()
    for side in (-1,1):
        mask(side)
        eye(side)
        pinna(side)
