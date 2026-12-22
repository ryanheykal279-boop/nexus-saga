"""Vulcan / Wrath • pleated battle wraps and wind-torn mantle tails."""
from forge import mesh
from mathutils import Vector as V
from math import pi, sin, cos
from random import Random


def curve(rows, t):
    u = min(.999999, t)*(len(rows)-1)
    i = int(u)
    s = u-i
    a,b,c,d = [V(rows[min(len(rows)-1,max(0,k))]) for k in (i-1,i,i+1,i+2)]
    return b + .5*s*((c-a) + s*((2*a-5*b+4*c-d)+s*(3*b-3*c+d-a)))


def panel(name, rows, orientation, xsign, seed, cols=7, cuts=18, rise=2.5,
          burn=.5, holes=(), folds=0, noise=1, shade=0):
    """Two boundary splines define a folded panel. Cut the hems on the bias."""
    rng = Random(seed)
    u = rng.random
    verts, faces, mats = [], [], []
    left = [r[:3] for r in rows]
    right = [r[3:] for r in rows]
    drift = u()*6
    n = V(orientation).normalized()
    phases = [u()*1.2 for _ in range(cols+1)]
    def idx(i,j):
        return i*(cols+1)+j

    for i in range(cuts+1):
        t = i/cuts
        a, b = curve(left,t), curve(right,t)
        w = b-a
        nextmid = curve(left,t+.01) + curve(right,t+.01)
        prevmid = curve(left,max(0,t-.01)) + curve(right,max(0,t-.01))
        local = w.cross(nextmid-prevmid).normalized()
        if i == 0:
            flip = local.dot(n)<0
        if flip:
            local.negate()
        width = min(1,w.length/16)
        norm = (n*.67 + local*.33).normalized()
        for j in range(cols+1):
            edge = j in (0,cols)
            v = j/cols
            if edge:
                damage = (.1 + .9*t**.6) * noise
                v += (1 if j==0 else -1) * min(.69, damage * (u()**3 * 1.12 - .46))/cols
            else:
                v += (.14*sin(8*t+phases[j]*4) + .28*(u()-.5))/cols
            p = a + v*w
            mid = max(0,1-abs(2*v-1))
            line = cos(v*pi*4.4+sin(t*5+drift)*1.1) * .62 + (.45 if j%2 else -.45)
            d = rise*width*(line+.7*mid+.33*(u()-.5))
            p += norm*d
            if i and i<cuts:
                p.z += (u()-.5)*min(4,(nextmid-prevmid).length*11/cuts)
            if folds:
                p.z -= mid*width*folds*(1+.17*sin(19*t))
            if i == cuts:
                p.z += u() * noise * w.length*.18
            verts.append(p)
    def face(ids,m):
        faces.append(tuple(reversed(ids)) if flip else ids)
        mats.append(m)

    edgefaces={}
    def tri(a,b,c,mat):
        face([a,b,c],mat)
        for s,e,v in ((a,b,c),(b,c,a),(c,a,b)):
            if (e,s) in edgefaces:
                del edgefaces[(e,s)]
            else:
                edgefaces[(s,e)]=v

    missing = set(holes)
    for i in range(cuts):
        for j in range(cols):
            if (i,j) in missing:
                continue
            a,b,c,d=idx(i,j),idx(i,j+1),idx(i+1,j+1),idx(i+1,j)
            k = (1 if j%2 else -1) * .13 + (i/cuts)*.1 + shade - (.22 if n.y>0 else .07)
            if folds:
                k -= max(0,.5-i/cuts)*.52
            def tone():
                v = u()+k
                if v < .08: return 'cloth_dark'
                if v < .54: return 'cloth'
                if v < 1.01: return 'cloth_mid'
                return 'cloth_light'
            if u() < .48:
                tri(a,b,c,tone())
                tri(c,d,a,tone())
            else:
                tri(a,b,d,tone())
                tri(b,c,d,tone())
    # On an exposed rim, roll back a dark torn hem and inlay only a narrow
    # fleck of hot glass at a time. The broad fabric stays matte.
    for (s,e),k in edgefaces.items():
        if e <= cols and s <= cols: continue
        p,q,r = verts[s],verts[e],verts[k]
        if (p-q).length < .15: continue
        tangent = (p-q).normalized()
        across = r-p
        across -= across.dot(tangent)*tangent
        if across.length < .005: continue
        across.normalize()
        ii = len(verts)
        v = (p+q)*.5 - across*(.23+u()**2*min(1.4,.26*(p-q).length))*noise
        verts.extend([v - n*.25, p-n*.64, q-n*.64])
        f = u()
        shading = ('lava' if f < .08*burn else 'ember') if f < burn*.80 else 'cloth_dark'
        face((e,s,ii),shading)
        face((s,ii+1,ii),'onyx')
        face((ii+2,e,ii),'cloth_dark')
        face((ii+1,ii+2,ii),'cloth')
    # Remove unused points bordering holes.
    used = sorted({v for f in faces for v in f})
    remap = {v:i for i,v in enumerate(used)}
    pts = [(verts[i].x*xsign,verts[i].y,verts[i].z) for i in used]
    polys = [tuple(remap[v] for v in (f if xsign>0 else f[::-1])) for f in faces]
    mesh(name, pts, polys, mats)


def waist():
    # Tailored ellipse and diagonal interlacing bands.
    for layer in range(6):
        rng = Random(layer+126)
        verts,faces,mats=[],[],[]
        count = 44
        for i in range(count):
            a = 2*pi*i/count
            xa, ya = sin(a), -cos(a)
            for j in range(5):
                v = j/4
                if layer==0:
                    z = 469 + v*40
                    R,D = 51-v*7,36-v*5
                else:
                    h=(0, 489,498,485,493,491)[layer]
                    ang=(0, 12,-10,-8,8,-4)[layer]
                    z=h + ang*sin(2*a)*.63 + (v-.5)*(20-1.6*layer)
                    if layer==2:
                        z+=abs(xa)**4 * (3+v*9)
                    roll = (0,.9,2.8,2,.5)[j] + rng.uniform(-.45,.45)
                    R,D = 49+roll+layer*.88,34+roll+layer*.82
                    if layer==2: R += 7*v*v
                verts.append((R*xa,D*ya,z))
        for i in range(count):
            for j in range(4):
                a = i*5+j
                b = (i+1)%count*5+j
                faces.extend(((a,b,b+1),(a,b+1,a+1)))
                for _ in range(2):
                    mats.append(rng.choice([('onyx','cloth_dark'),('cloth','cloth_mid'),('cloth_mid','cloth_light','cloth'),('cloth','cloth_dark')][j]))
        mesh('Sash • woven band %02d'%layer,verts,faces,mats)

    # Folded diagonal binding over the woven belt.
    for d in (1,-1):
        for x in (1,-1):
            for j in range(3):
                z = 486+5*j
                a = (14,-7,6)[j]
                panel('Sash • bias knot %s %s %s'%(d,x,j),[
                    (9,d*(41+j),z-5, 10,d*(41+j),z+5),
                    (26,d*(37+j),z-6+a*.44, 25,d*(37+j),z+6+a*.44),
                    (47,d*(26+j),z-4+a*.80, 46,d*(27+j),z+6+a*.8),
                    (54,d*(15+j),z-2+a, 56,d*(15+j),z+3+a)],
                    (.35,d,0),x,309+j,4,8,1.5,0,noise=.24,shade=-.14)
    # A hammered nested lozenge, echoed at the back.
    outline=[(0,14),(9,8),(16,5),(13,-3),(7,-5),(0,-13),(-7,-5),(-13,-3),(-16,5),(-9,8)]
    for sign in (-1,1):
        verts,faces,mats=[],[],[]
        for k,(scale,y) in enumerate(((1,37),(1,44),(.89,45),(.80,44),(.65,45),(.5,47),(.38,46),(.23,48))):
            for x,z in outline:
                verts.append((x*scale,(y+2)*sign,491+z*scale))
            if not k: continue
            for i in range(10):
                a,b=10*(k-1)+i,10*(k-1)+(i+1)%10
                faces.extend(((a,b,b+10),(a,b+10,a+10)))
                pair = [(),('onyx','basalt'),('steel','edge'),('obsidian','onyx'),('basalt','obsidian'),('steel','basalt'),('onyx','edge'),('steel','basalt')][k]
                mats.extend(pair if i not in (0,1,7,8,9) else pair[::-1])
        verts.append((0,52*sign,491))
        for i in range(10):
            faces.append((70+i,70+(i+1)%10,80))
            mats.append(('obsidian','steel','basalt','onyx','basalt')[i%5])
        mesh('Sash • volcanic insignia '+('front' if sign<0 else 'rear'),verts,
             [f[::-1] if sign<0 else f for f in faces],mats)


def build():
    waist()
    # Cascaded front folds, ending in the isolated scorched central tongue.
    panel('Tabard • front fall',[
        (-27,-32,482, 26,-32,482),(-29,-40,451, 29,-40,451),
        (-24,-43,408, 25,-43,408),(-24,-48,365, 21,-48,365),
        (-20,-49,347, 19,-49,346),(-13,-48,331, 9,-49,330),
        (-2,-45,304, 2,-46,304)],(0,-1,0),1,38,10,31,2.3,.45,
        ((22,1),(23,1),(24,1),(22,7),(24,8),(25,8),(26,8),(27,2)),folds=15)
    for i in range(3):
        z=484-i*11
        y=-44-i*2
        w=25-i*2
        panel('Tabard • chevron %02d'%i, [
            (-w,y,z, w,y,z),(-w+1,y-3,z-8,w-1,y-3,z-8),
            (-w+3,y-2,z-13,w-3,y-2,z-13)],(0,-1,0),1,132+i,8,3,1,.035,folds=22,noise=.2,shade=-.16)

    panel('Tabard • rear fall',[
        (-39,27,484,36,29,484),(-49,40,407,49,41,407),
        (-42,50,317,49,55,317),(-26,63,240,40,68,242),
        (-28,77,190,26,73,186),(-17,83,151,20,86,146),
        (-2,90,115,2,92,116)],(0,1,0),1,888,11,34,3,.12,
        ((21,1),(22,1),(24,2),(25,2),(26,2),(27,2),(27,8),(28,8),(29,8),(30,8),(25,9),
        (28,3),(29,3),(30,3),(30,2),(31,2),(31,3),(31,1),(31,0),(32,0),(32,1),(32,2),
        (33,0),(33,1),(33,2),(30,9),(30,10),(29,9),(31,9),(31,10),(32,9),(32,10),
        (33,9),(33,10),(31,8),(32,8),(33,8)),noise=2,shade=-.15)
    for sign in (1,-1):
        def drape(title, guid, orient, seed, *args, **kw):
            panel(title+(' • L' if sign==1 else ' • R'), guid, orient, sign, seed*33+sign, *args, **kw)
        # Each principal side flare takes a different arc in profile, so the
        # silhouette reads even when viewed edge-on.
        drape('Tails • trailing flame',[
            (23,31,481,49,9,482),(41,43,410,75,15,417),
            (62,51,340,96,24,353),(76,71,287,114,40,302),
            (88,86,252,130,65,240),(96,102,196,136,88,181),
            (109,120,150,153,105,155),(118,121,123,144,113,122),
            (124,119,100,135,116,95),(121,104,84-4*sign,123,102,85-4*sign)],
            (.55,.8,0),1,8,34,3.5,.35,((18,1),(19,1),(21,5),(22,5),(22,6),(23,6),(24,6),(25,1),(26,1),(27,1),(27,5),(28,5),(31,1),(23,1),(23,2),(24,2),(25,2),(26,2),
            (28,1),(29,1),(30,1),(30,0),(31,0),(32,0),(33,0),(33,1),(32,1)),noise=1.93)
        drape('Tails • inner split',[
            (27,38,475,53,13,475),(30,42,399,73,20,393),
            (45,56,329,87,34,331),(53,75,255,105,49,265),
            (66,85,212,102,61,213),(68,82,183,89,69,177),
            (85,89,150,89,88,151)],
            (.3,.97,0),2,6,25,2.8,.2,((16,1),(17,1),(17,2),(18,2),(18,4),(19,4),(20,1),(21,1)),noise=1.55,shade=-.15)
        drape('Tails • split crescent',[
            (54,-11,475,50,15,474),(68,-15,408,76,16,411),
            (75,-25,345,101,28,366),(87,-13,302,122,35,317),
            (98,-2,263,129,23,250),(120,12,230,151,45,227),
            (141,34,217,158,53,206),(149,53,201,157,63,190),
            (146,70,171+5*sign,147,72,170+5*sign)],
            (1,-.35,0),3,7,29,3,.27,((15,5),(16,5),(17,1),(18,1),(18,2),(19,1),(18,5),(19,5),(20,5),(21,4),(21,5),(22,4),(23,4),(23,2),(24,2),(24,1),
            (17,3),(18,3),(19,2),(19,3),(20,2),(20,1),(21,1)),noise=1.88)
        drape('Tails • outer barb',[
            (45,-18,478,54,3,475),(63,-31,382,84,-1,391),
            (85,-23,341,111,-2,352),(118,-11,313,142,13,324),
            (145,12,291,158,34,299),(150,31,271,160,47,277),
            (149,49,250+3*sign,150,50,249+3*sign)],
            (1,-.5,0),4,5,23,2.25,.21,((15,1),(16,1),(17,1),(18,3),(19,3),(20,3)),noise=1.33)

        drape('Wrap • long front',[
            (9,-40,483,39,-30,480),(21,-45,439,56,-35,446),
            (34,-49,392,75,-31,410),(46,-43,358,83,-29,373),
            (77,-40,338,94,-24,357),(103,-32,320,107,-20,329),
            (122,-16,305,123,-15,306)],
            (.27,-1,0),5,7,21,3,.59,((11,5),(12,5),(16,1),(17,1)),noise=1.2)
        drape('Wrap • front mantle',[
            (6,-43,482,47,-27,485),(15,-48,462,62,-32,466),
            (34,-53,426,73,-33,435),(54,-51,407,83,-29,412),
            (78,-45,396,90,-27,409),(95,-33,388,97,-26,392)],
            (.45,-1,0),6,7,18,2.7,.5,((13,1),(14,1)),noise=1.11)
        drape('Wrap • hook',[
            (46,-30,480,54,5,476),(70,-29,444,76,7,451),
            (89,-20,417,88,1,425),(96,-10,399,98,-1,398),
            (90,-5,388,92,-3,390)],(1,-.5,0),7,4,16,1.6,.15,noise=1.5)
        # Rear overlaps alternate in depth, sweeping across the spine.
        y = 0 if sign>0 else 9
        drape('Wrap • rear scar',[
            (-25,39+y,485,43,31+y,479),(-1,42+y,437,62,37+y,439),
            (23,53+y,384,79,38+y,397),(51,64+y,350,88,41+y,364),
            (75,65+y,327,106,40+y,343),(105,61+y,293,126,50+y,300),
            (125,62+y,271,129,57+y,273)],
            (.38,1,0),8,8,24,3.1,.39,((15,1),(16,1),(18,6),(19,6)),noise=1.23)
        drape('Wrap • rear mantle',[
            (-9,45+y,482,38,36+y,486),(12,56+y,449,61,43+y,453),
            (28,64+y,406,84,46+y,428),(54,62+y,387,87,38+y,404),
            (86,53+y,370,98,36+y,380),(105,38+y,357,107,35+y,358)],
            (.32,1,0),9,7,19,2.9,.42,((12,1),(13,1)),noise=1.2)
        if sign==1:
            drape('Wrap • diagonal train',[
                (-41,39,476,-10,46,467),(-42,58,416,13,67,428),
                (-15,79,353,54,74,375),(6,85,326,79,68,340),
                (39,95,288,97,78,312),(76,97,264,116,80,291),
                (100,105,242,123,92,266),(130,107,213,131,108,216)],
                (.05,1,0),21,9,30,3,.39,((14,1),(15,1),(24,7),(25,7),(26,7),(23,1),(24,1)),
                noise=1.29,shade=-.11)
            drape('Wrap • rear crossing',[
                (-43,41,477,-8,46,479),(-57,58,447,5,65,460),
                (-39,86,402,22,78,443),(-15,90,368,46,80,407),
                (32,97,342,73,81,381),(69,93,311,108,76,347),
                (94,85,287,119,79,312),(118,88,270,120,86,271)],
                (.13,1,0),14,9,25,3,.55,((13,1),(14,1),(15,1),(19,7),(20,7)),noise=1.34)
            drape('Wrap • rear sweep',[
                (-8,55,479,42,41,481),(-35,65,455,48,54,437),
                (-60,69,424,4,95,383),(-74,59,388,-33,96,343),
                (-92,59,363,-62,91,319),(-114,59,339,-88,78,307),
                (-126,53,320,-116,72,294),(-128,53,289,-126,57,287)],
                (-.23,1,0),15,8,26,3,.49,((13,6),(14,6),(15,6),(20,1),(21,1)),noise=1.23)
        for d in (-1,1):
            drape('Sash • flared leaf',[
                (11,42*d,488,49,24*d,491),(24,46*d,474,57,30*d,480),
                (42,46*d,459,69,24*d,471),(65,36*d,449,73,25*d,461),
                (79,23*d,441,80,22*d,442)],
                (.35,d,0),10+d,5,11,1.75,.12,noise=1.1,shade=-.18)
