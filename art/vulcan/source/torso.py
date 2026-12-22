"""Wrath | parametric anatomical envelope, fluted serratus and branching caldera."""
from forge import *
from math import exp, asin, tau
from random import Random
rng=Random(711)
# Landmark section, transverse diameter/2, sagittal radius, depth shift
sections=[
    (477,47,32,1),(492,44,30,0),(508,40,28,0),(518,40,28,0),(529,42,29,0),
    (546,47,31,0),(558,52,32,0),(575,57,35,0),(587,60,36,0),(599,62,36,1),
    (612,63,33,2),(620,57,29,2),(628,44,24,2),(635,29,21,2),(641,21,19,2),
    (654,18,18,2),(669,19,19,2),(680,22,24,2)]
def section(z):
    for a,b in zip(sections,sections[1:]):
        if z<=b[0]:
            t=(z-a[0])/(b[0]-a[0])
            return [p+(q-p)*t for p,q in zip(a[1:],b[1:])]
    return sections[-1][1:]

def bulge(x,z,front):
    # Sweep the clavicular heads, costal arch, paired abdominal pads and linea alba.
    x=abs(x)
    def g(p): return exp(-p*p)
    if z>635:
        return (2.35*g((x-9-(z-651)*.31)/3.7)+1.1*g((x-4)/3))*g((z-654)/19)
    if not front:
        return (6.5*g((z-593)/26)*g((x-29)/18)+3*g((x-12)/7)*g((z-558)/55)
                -1.9*g(x/2.8)*g((z-572)/68))
    a=0.
    # pec profile is full on top and cut in on the axillary crease
    k=z-586-((x-20)/12)**2
    a+=10.7*g(((x-23)/22)**2)*g(((k-9)/17)**1 if k>=9 else (k-9)/10.9)
    a-=2.3*g((k+1)/2.5)*g((x-23)/20)
    a+=2*g((z-607-.3*x)/3)*g((x-24)/25)
    x0=x-10.5
    a+=2.2*g(x0/10)*g((z-541)/41)
    for y,w,d,h in [(575,9.9,3.8,6.7),(558,11.6,5.4,9.2),(538,10.2,5.2,10.7),(514,10.7,3.4,12.8)]:
        a+=d*g((x0/w)**2)*g((z-y-.24*x0)/h)
        a-=1.4*g((z-y+h+.8-.22*x0)/2)*g(x0/10)
    a-=2.0*g(x/1.7)*g((z-557)/53)
    a-=1.4*g(x/2.5)*g((z-523)/2)
    a+=3.8*g((x-28-.25*(z-542))/5.8)*g((z-546)/31)
    return a

def point(a,z,d=0):
    w,h,y=section(z)
    x=w*sin(a)
    c=cos(a)
    return Vector(((w+d)*sin(a),y-(h+d)*c-max(-1,min(1,c*1.95))*bulge(x,z,c>0),z))

def pos(x,z,back=False,d=0):
    w,_,_=section(z)
    a=asin(max(-.998,min(.998,x/w)))
    return point(pi-a if back else a,z,d)

def base():
    vv=[]; ff=[]; mm=[]
    n=104
    levels=list(range(478,625,2))+[626,630,634,638,642,648,654,660,666,672,679]
    for i,z in enumerate(levels):
        for j in range(n):
            a=tau*j/n
            p=point(a,z)
            vv.append(p)
            if not i: continue
            k=(i-1)*n+j;l=(i-1)*n+(j+1)%n
            ff.append((k,l,l+n,k+n))
            x=abs((point(a-.0001+pi/n,z)).x)
            if z>628: m='obsidian'
            elif cos(a)<0: m='onyx'
            else:
                edge=19+min(18,max(-5,(z-515)*.26))+11*exp(-((z-594)/13)**2)
                h=z-586-((x-20)/12)**2
                d=edge-x+rng.uniform(-1.8,1.8)
                m='skin' if d>4 else 'skin_dark' if d>1 else 'obsidian' if d>-4 else 'onyx'
                if abs(h+0.7)<1.9 and x<39 or x<1.5 or (z>612 and z>609+x*.35): m='skin_dark' if d>3 else 'obsidian'
            mm.append(m)
    ff.extend([tuple(reversed(range(n))),tuple(range(len(vv)-n,len(vv)))])
    mesh('01   |   Anatomical envelope',vv,ff,mm+['onyx','onyx'],True)

def fracture(name,ps,rs,mat='lava',n=5):
    tube(name,ps,rs,mat,n)

def shard(name,outline,apex,palette,thickness=1):
    # Gem-like cut facets. A narrow chamfer catches the studio rim.
    m=len(outline); pts=[Vector(p) for p in outline]; apex=Vector(apex)
    normal=sum(((p-apex).cross(q-apex) for p,q in zip(pts,pts[1:]+pts[:1])), Vector())
    avg=sum(pts,Vector())/m
    if normal.dot(apex-avg)<0: pts.reverse()
    tip=apex-avg
    vs=pts+[p.lerp(apex,.115) for p in pts]+[apex,avg-tip.normalized()*thickness]
    fs=[];ms=[]
    for i in range(m):
        j=(i+1)%m
        fs.extend([(i,j,j+m,i+m),(i+m,j+m,2*m),(j,i,2*m+1)])
        ms.extend([palette[0],palette[1+i%(len(palette)-1)],palette[0]])
    mesh(name,vs,fs,ms)

def scales():
    # A hand-shaped diagonal overlapping lattice on each flank. Align the
    # intercostal plates with the six abdominal grooves and cut around the pecs.
    for s in (1,-1):
        for j in range(8):
            z=504+j*13.25
            a=.43+max(0,z-526)*.0033+(.23 if z>581 else .04)
            for k in range(4):
                c=a+.42*k
                y=z+5.7*k
                if y>615: continue
                def b(da,dz,d):
                    return point(s*(c+da),y+dz,d)
                outline=[b(-.125,-10,.92),b(-.24,-4,.05),b(-.12,3,1),b(.22,12,.6),b(.25,4,1.1),b(.11,-3,1.35)]
                shard('02   |   Serratus • '+str(j+1),outline,b(-.014,0,4.25),
                      ['onyx','basalt' if k<2 else 'obsidian','obsidian','basalt','obsidian','obsidian','onyx'])
                if (j+2*k)%4!=0:
                    q=[b(-.129,-10,1.12),b(-.191,-7,.84),b(-.24,-4,.44),b(-.12,3,1.24),b(.07,8,1)]
                    fracture('Intercostal heat',q,[.08,.31,.21,.12,.008],'ember',4)
        # Diamond scales over the lats.
        for j in range(8):
            for k in range(5):
                y=507+j*14+(k%2)*6
                a=.17+.31*k
                if y>611: continue
                def b(da,dz,d): return point(pi-s*(a+da),y+dz,d)
                outline=[b(0,-11.5,.68),b(-.155,-4,.74),b(-.19,4,.4),b(.012,10,.15),b(.19,4,.58),b(.145,-4,1)]
                shard('03   |   Scapular scale',outline,b(.034,-2,4.65),
                      ['onyx','obsidian','basalt','obsidian','obsidian','onyx','obsidian'])
                if rng.random()<.66:
                    p=[b(-.14,-5,1),b(0,-11,1),b(.145,-4,1.31),b(.18,3,1)]
                    fracture('Scapular fracture',p,[.01,.28,.145,.005],'ember',4)
        for j in range(3):
            z=583+7*j
            def P(x,y,d): return pos(s*x,y,False,d)
            shard('04   |   Clavicle basalt',
                  [P(24+j*3,z,.33),P(33,z+7,.8),P(47,z+13,1.1),P(52,z+11,.28),P(41,z+2,.96)],
                  P(41,z+7,3),['obsidian','skin_dark','basalt','onyx','obsidian'])
        for k in range(3):
            a=.65+k*.47
            ps=[point(s*(a+da),z,.24) for z,da in [(634,-.18),(643,0),(650,-.12),(656,.09),(668,.19),(674,.25)]]
            fracture('Throat • mantle seam',ps,[.04,.44,.24,.4,.18,.01],'ember')

def seams():
    def seam(points,width=1,back=False,color='lava',lift=.43):
        # Conform each segment closely to the sculpt.
        ps=[];rs=[]
        for i,((x,z,r),(x1,z1,r1)) in enumerate(zip(points,points[1:])):
            count=max(1,round(math.hypot(x-x1,z-z1)/1.6))
            for j in range(count):
                t=j/count
                ps.append(pos(x+(x1-x)*t,z+(z1-z)*t,back,lift))
                rs.append((r+(r1-r)*t)*width)
        ps.append(pos(x1,z1,back,lift))
        rs.append(r1*width)
        fracture('Pulse • '+color,ps,rs,color)
    seam([(0,501,0),(-.7,522,.23),(.3,529,.08),(-.3,537,.31),(.7,547,.25),(0,554,.11),(0,564,.38),(.3,574,.27),(0,583,.76),(0,593,1.1),(.2,606,.54),(0,623,0)],1,False,'ember',.9)
    seam([(0,562,.01),(0,577,.23),(0,587,1.2),(.1,596,.6),(0,610,.14),(0,620,.03)],1,False,'lava',1.46)
    seam([(0,498,.01),(.5,515,.53),(-.4,522,.38),(.5,540,.65),(-.35,556,.6),(0,570,.88),(.1,584,1.72),(-.39,595,.87),(0,605,1.13),(.25,624,.71),(0,637,.1)],1,True,'lava',1.65)
    for s in [-1,1]:
        for z in [520,547,564,575,589,611]:
            size=2.4 if z!=589 else 8
            def b(dx,dz,d): return pos(s*dx,z+dz,False,d)
            shard('Sternal carapace',[b(0,-size,.8),b(1.25*size,0,.45),b(0,1.28*size,.95)],
                  b(.4*size,.2,2.55),['scoria','basalt','obsidian','skin_dark'])
        for x,z in [(27,540),(23,555),(34,567),(47,594)]:
            seam([(s*(x-6),z-9,.01),(s*(x-4),z-6,.18),(s*(x-4.7),z-3,.1),(s*x,z,.27),(s*(x+3),z+7,.03)],.86,False,'ember')
        for z,x,h in [(585,31,24),(603,24,21),(620,11,8),(556,14,14)]:
            pts=[(0,z-3,1.28),(s*x*.2,z+6,.92),(s*x*.43,z+h*.6,.42),(s*x*.6,z+h*.63,.77),(s*x*.8,z+h*.86,.43),(s*x,z+h,0)]
            seam(pts,1,True,'lava',4.55)
            seam([(s*x*.46,z+h*.62,.48),(s*x*.55,z+h*.87,.37),(s*x*.48,z+h*1.2,.02)],.86,True,'ember',4.08)
        seam([(0,588,.78),(s*4,593,.62),(s*7,596,.23),(s*15,603,.15),(s*18,607,.02)],1,False,'lava',2.35)
        seam([(s*3,587,.42),(s*11,585,.24),(s*18,584,.08),(s*26,587,.01)],1,False,'ember',1)
    for back,zz,dd in [(False,588,4.5),(True,586,5.8),(True,605,5.65)]:
        for layer,(w,h,d,ma) in enumerate([(10,14,dd,'lava'),(7,11,dd+.9,'gold'),(4,6,dd+1.6,'core')]):
            fac=.64 if back else 1
            outline=[pos(x*w*fac,zz+z*h*fac,back,d) for x,z in [(0,1),(.24,.23),(1,0),(.24,-.22),(0,-1),(-.24,-.22),(-1,0),(-.24,.23)]]
            # A cut four-point spark set into the sternum or spine.
            center=pos(0,zz,back,d)
            for p in outline: p.y=center.y
            tip=center+Vector((0,.63 if back else -.63,0))
            shard('Solar heart • '+ma,outline,tip,[ma,ma,ma],.1)

def build():
    rng.seed(711)
    base()
    scales()
    seams()
