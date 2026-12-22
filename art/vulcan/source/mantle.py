"""Folded volcanic neck wrap and layered torn pauldrons."""
from forge import *
from math import tau
from random import Random
rng=Random(930)

def cowl():
    # Collar flares into four ascending overlapping bands on a pentagonal neck line.
    n=60
    for j in range(4):
        vv=[]; ff=[]; mm=[]
        for k in range(n):
            a=tau*k/n
            side=abs(sin(a))
            c=cos(a)
            h=610+j*7.75+(16+j*3)*side+6*(1-c)+sin(a*5+j*2)*1.2
            w=51-j*6
            b=38-j*4
            h+=max(0, (side-.92)*62) if j==3 else 0
            for i,(dw,dh,dd) in enumerate([(0,0,0),(4,4,3),(7,10,4),(11,15,3),(10,15.7,2),(5,11,-1),(-3,4,-2)]):
                if i==3 or i==4:
                    dh+=rng.uniform(-.5,.5)
                vv.append(((w+dw*(.66+.65*side))*sin(a),3-(b+dd)*c,h+dh))
        for k in range(n):
            for m,color in enumerate(['onyx','obsidian','cloth_mid','basalt','cloth_dark','onyx','ink']):
                a=k*7;b=((k+1)%n)*7
                ff.append((a+m,b+m,b+(m+1)%7,a+(m+1)%7))
                mm.append(color if rng.random()>.11 or m==3 else ('cloth' if m==2 else 'onyx'))
        mesh('Cowl  /  Fold 0'+str(j+1),vv,ff,mm)
        if j>=1:
            for i in [6,22,38,53]:
                ps=[vv[((i+k)%n)*7+3] for k in range(5)]
                tube('Stitch of heat',ps,[.012,.16,.22,.13,.01],'ember',4)

def vane(name,ps,axis,thick=1.0,burn=0,shade=0):
    # Broad chisel facets along the ridge, with a torn trailing edge.
    verts=[]; faces=[]; mats=[]
    profile=[(-.94,-.09),(-.81,.14),(-.1,.54),(.63,.21),(.97,.04),(.7,-.23),(-.41,-.32)]
    count=len(profile)
    for i,row in enumerate(ps):
        q=Vector(row[:3])
        t=(Vector(ps[min(i+1,len(ps)-1)][:3])-Vector(ps[max(i-1,0)][:3])).normalized()
        v=t.cross(Vector(axis)).normalized()
        u=v.cross(t).normalized()
        for k,(x,y) in enumerate(profile):
            dx=rng.uniform(-.2,.11) if k in (0,4) else rng.uniform(-.076,.076)
            verts.append(q+u*(x+dx)*row[3]+v*y*row[3]*thick)
    for i in range(len(ps)-1):
        for j,ma in enumerate(['basalt','obsidian','basalt','obsidian','onyx','cloth','onyx']):
            a=i*count+j
            b=i*count+(j+1)%count
            faces.extend([(a,b,b+count),(b+count,a+count,a)])
            if rng.random()<.16: ma='cloth_mid' if shade==0 else 'obsidian'
            if j==0 and i%2 and shade==0: ma='steel'
            mats.extend([ma,ma if rng.random()<.68 else 'obsidian'])
    faces.extend([tuple(range(count))[::-1],tuple(range(len(verts)-count,len(verts)))])
    mats.extend(['onyx','basalt'])
    mesh(name,verts,faces,mats)
    if burn:
        chain=verts[(0 if burn>0 else 4)::count]
        tube('Mantle  /  fire lace',chain,[.01 if j in (0,len(chain)-1) else rng.uniform(.065,.275) for j in range(len(chain))],'ember',4)

def build():
    rng.seed(930)
    cowl()
    for s in [-1,1]:
        for back in [False, True]:
            d=1 if not back else -1
            # Herringbone wraps crossing the sternum, rising to either shoulder.
            for j in range(3):
                p=[(-7,-38,616,1.3),(5,-41,619,5),(21,-38,625,8),(36,-32,632,8.6),
                  (48,-27,639,6.5),(53,-22,645,3.8),(58,-18,647,.11)]
                pts=[(s*(x-j*5),d*(y+j*4),z+j*7+(s if i<2 else .2),w) for i,(x,y,z,w) in enumerate(p)]
                vane('Mantle  /  chevron',pts,(0,0,s*d),.95,int(j==1))
            for j in range(4):
                # Serrated edges stagger along and around the shoulder.
                p=[(24,-29,626,2),(42,-31,622,9),(54,-32,614,11),(66,-30,604,10),(75,-24,592,6),(81,-20,580,.12)]
                pts=[(s*(x+j*(3+i*1.2)),d*(y+4.4*j),z+j*2+min(i,4)*j*1.4+.8*sin(i*3+j),w*.91) for i,(x,y,z,w) in enumerate(p)]
                if j==3:
                    pts[-2:]=[(s*88,-d*15,613,8),(s*98,-d*12,605,3.5),(s*102,-d*11,601,.13)]
                vane('Mantle  /  outer blades',pts,(0,0,s*d),.9, -1 if j in (0,2) else 0,1)
            for j in range(3):
                p=[(20,-33,618,1),(29,-35,616,4.5),(40,-36,612,5),(49,-33,605,4),(57,-34,599,1.3),(62,-30,597,.1)]
                vane('Mantle  /  lappets',[(s*(x+4*j),d*(y+1*j),z+j*3.5,w) for x,y,z,w in p],(0,0,s*d),.8,int(j==2))
            # Loose shredded barbs on the anterior/posterior sheets.
            for j in range(4):
                x=51+9*j
                z=602+j*4.25
                y=-32+j*4.5
                p=[(x,y,z,1),(x+6,y-1,z-4,4),(x+12,y-2,z-8,5),(x+13,y-1,z-12,2),(x+20,y-2,z-17,.9),(x+25,y,z-24,.11)]
                vane('Mantle  /  splinter',[(s*xx,d*yy,zz,w) for xx,yy,zz,w in p],(0,0,s*d),.71,0,1)
        for j in range(5):
            y=-21+j*10.5
            p=[(35,y*.8,625,3),(49,y,632,10),(64,y,632,10),(79,y*.91,627,9),(93,y*.83,618,7),(98+.5*j,y*.72,610,4),(108,y*.81,605,.09)]
            if j==2:
                p[-3:]=[(92,0,615,10),(102,0,610,6),(111,1,609,4),(119,0,605,2.4),(124,-1,596,1.45),(126,-2,587,.08)]
            vane('Mantle  /  crest',[(s*x,y,z-abs(j-2)*3,w) for x,y,z,w in p],(0,s,.19),1.26,int(j==2))
        vane('Mantle  /  hooked horn',[(s*x,y,z,w) for x,y,z,w in [
          (42,2,626,4),(61,2,631,10.5),(75,4,636,11),(82,5,644,6),(89,5,648,2.6),(98,6,646,.09)]],(0,s,0),1.68,-1)
        for i in range(3):
            p=[(66,-6,627,2),(73,-6,629,4),(80,-9,632,4.5),(86,-6,633,2.4),(91,-5,635,.1)]
            vane('Mantle  /  thorn',[(s*(x-4*i),y+i*10,z-2*i,w) for x,y,z,w in p],(0,s,.3),1)
