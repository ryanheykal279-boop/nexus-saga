"""Build Marisa 002B from the verified A02 scene. Run in Blender 4.3.2.
All design coordinates in units of one head. +X is the wearer's left."""
import bpy, numpy as np, bmesh, sys, hashlib
from pathlib import Path
from math import pi, cos, sin, exp, sqrt, atan2, comb
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from collections import Counter,defaultdict
root=Path(__file__).resolve().parents[2]
old=root/'models/002/MARISA_001_blockout_v001.blend'
dest=Path(sys.argv[-1]).resolve()
assert dest.is_relative_to(root) and not dest.exists()
assert hashlib.sha256(old.read_bytes()).hexdigest()=='10c4a27ccc7b3a5f492951e73258e1a9bdeac4603517cf65959803a584526084'
bpy.ops.wm.open_mainfile(filepath=str(old),load_ui=False,use_scripts=False)
prev=bpy.context.scene
imported=[o for o in prev.objects if o.name.startswith(('BODY','Ear','Studio')) or o.type=='CAMERA']
M={int(m.name[:2]):m for m in bpy.data.materials if m.name[:2].isdigit()}
S=bpy.data.scenes.new('MARISA_001 • 002B')
S.world=prev.world
bpy.context.window.scene=S
# Only the new in-memory scene goes into the destination file.
bpy.data.scenes.remove(prev)
for ob in bpy.data.objects:
    if ob not in imported: ob.name='Source '+ob.name
S.unit_settings.system='METRIC'
S['H_m']=.25;S['orientation']='Front -Y / wearer right -X / up Z'
S['baseline']='829dd9fc983b84815396868b7a2ae71bd5433016'
def group(n):
    global C
    C=bpy.data.collections.new(n)
    S.collection.children.link(C)
group('01 • Anatomy')
for o in imported:
    if o.name.startswith('BODY'):body=o
    elif o.name.startswith('Ear'): C.objects.link(o)
def mesh(name,P,F,material):
    me=bpy.data.meshes.new(name)
    me.from_pydata((np.array(P)*.25).tolist(),[],F)
    me.materials.append(M[material])
    me.update()
    obj=bpy.data.objects.new(name,me);C.objects.link(obj)
    for poly in me.polygons:poly.use_smooth=True
    return obj
# Keep original surface nets body through the base of the neck.
coords=np.array([v.co[:] for v in body.data.vertices])*4
quads=np.array([f.vertices[:] for f in body.data.polygons])
cut=quads[coords[quads,2].max(axis=1)<5.39]
used,index=np.unique(cut,return_inverse=True)
P=coords[used].tolist();F=index.reshape(-1,4).tolist()
N=96
bone=defaultdict(list);slots={}
def pt(x,y,z):
    P.append([float(x),float(y),float(z)])
    return len(P)-1
def ring(label,seq):
    ids=[pt(*p) for p in seq]
    if label:bone[label].extend(ids)
    return ids
def bridge(a,b,m=0):
    assert len(a)==len(b)
    for k in range(len(a)):
        if m:slots[len(F)]=m
        F.append((a[k-1],a[k],b[k],b[k-1]))
edges=Counter(tuple(sorted((i,j))) for face in F for i,j in zip(face,face[1:]+face[:1]))
edge={p for e,k in edges.items() if k==1 for p in e}
def polar(i):
    x,y,_=P[i]
    return (atan2(x,.055-y)+2*pi+.018)%(2*pi)
neck=sorted(edge,key=polar)
assert len(neck)==94 and all(edges[tuple(sorted((neck[i-1],neck[i])))]==1 for i in range(len(neck)))
bone['Neck.base']=neck
def neckring(h,w,fore,rear,side,dh,back):
    def sample(k):
        a=k*2*pi/N;u=cos(a)
        return w*sin(a),side+(fore-side)*max(0,u)+(side-rear)*min(0,u),5.5+h+dh*(1-u*u)+back*max(0,-u)
    return ring('Neck.'+str(h),map(sample,range(N)))
# Match unequal boundary valences once at the nape. Continuous skin thereafter.
r=neckring(-.085,.171,-.108,.219,.054,0,0)
def ang(i):return atan2(P[i][0],.055-P[i][1])
for i in range(len(neck)):
    a=2*pi*i/94; p=P[neck[i]]
    p[0]=.181*sin(a);p[1]=.056-.163*cos(a);p[2]=5.382
for i in range(94):
    j=round(i*96/94);k=round((i+1)*96/94)
    F.append((neck[i],neck[(i+1)%94],r[(j+1)%96],r[j]))
    if k==j+2:F.append((neck[(i+1)%94],r[k%96],r[j+1]))
for args in [
 (-.053,.165,-.113,.219,.047,.003,.022),
 (-.027,.161,-.121,.221,.043,.012,.055),
 (.003,.161,-.136,.230,.035,.023,.07),
 (.022,.167,-.166,.253,.028,.024,.076),
 (.019,.176,-.216,.286,.021,.044,.101),
 (.008,.187,-.275,.316,.018,.070,.13),
 (.000,.204,-.322,.340,.014,.093,.151),
 (.012,.221,-.352,.361,.014,.097,.154),
 (.038,.246,-.369,.381,.015,.089,.146),
 (.068,.27,-.382,.397,.017,.078,.135)]:
    q=neckring(*args);bridge(r,q);r=q
# Elevation near the jaw increases toward the ear. Central face remains planar in Z.
def G(x,z,a,b,u,v):
    return exp(-((x-a)/u)**2-((z-b)/v)**2)
def relief(x,z):
    return (.021*G(x,z,.187,.412,.124,.083)-.017*G(x,z,.161,.509,.133,.043)
     -.012*G(x,z,.207,.315,.123,.082)-.017*G(x,z,0,.351,.036,.092)
     -.035*G(x,z,0,.283,.038,.033)-.011*G(x,z,.027,.268,.019,.019)
     +.005*G(x,z,0,.252,.021,.018)-.006*G(x,z,0,.218,.058,.028))
# Absolute levels favour supporting rings at the nose, jaw and crown.
keys=np.array([
 [.09,.284,-.389,.018,.405,.069,.126],
 [.125,.311,-.394,.021,.412,.060,.110],
 [.17,.34,-.393,.022,.423,.046,.081],
 [.22,.366,-.396,.025,.435,.03,.061],
 [.265,.384,-.399,.029,.446,.017,.041],
 [.32,.396,-.401,.033,.459,.006,.023],
 [.405,.403,-.404,.035,.476,0,0],
 [.5,.409,-.406,.033,.489,0,0],
 [.57,.412,-.401,.030,.489,0,0],
 [.655,.403,-.384,.029,.468,0,0],
 [.74,.38,-.354,.027,.434,0,0],
 [.82,.338,-.309,.025,.384,0,0],
 [.88,.286,-.253,.024,.325,0,0],
 [.93,.225,-.194,.023,.255,0,0],
 [.965,.161,-.13,.022,.187,0,0],
 [.984,.11,-.081,.021,.132,0,0],
 [.996,.056,-.031,.021,.076,0,0],
 [1.,0,.021,.021,.021,0,0]])
def section(z):
    i=max(0,min(len(keys)-2,np.searchsorted(keys[:,0],z)-1))
    a,b=keys[i:i+2];p=keys[max(i-1,0)];q=keys[min(i+2,len(keys)-1)]
    h=b[0]-a[0];t=(z-a[0])/h
    return (a+(b-a)*t*t*(3-2*t)+h*t*(1-t)*((1-t)*(b-p)/(b[0]-p[0])-t*(q-a)/(q[0]-a[0])))[1:]
def skull(j,z):
    w,f,c,b,up,back=section(z)
    a=j*2*pi/N;u=cos(a)
    x=w*sin(a)
    # Blend the narrower chin into the orbital plane.
    alpha=min(1,max(0,(z-.068)/.158))
    y=c+(f-c)*max(0,u)**(1-.19*alpha) if u>0 else c-(b-c)*u
    lift=up*(1-u*u)+back*max(0,-u)
    h=z+lift
    if u>0:y+=relief(abs(x),h)
    return x,y,5.5+h
Z=[.09,.106,.121,.137,.153,.169,.185,.201,.217,.234,.247,.259,.271,.283,.296,.31,.327,.345,.365,.385,.405,.425,.445,.465,.485,.505,.525,.545,.565,.586,.61,.636,.665,.694,.724,.754,.784,.814,.844,.87,.893,.914,.933,.95,.964,.976,.986,.994,.9985]
# Windows in the Cartesian chart of the face. Borders become quad flows.
windows=[(-6,6,.106,.234,'Mouth'),(1,17,.296,.545,'Eye.L'),(-17,-1,.296,.545,'Eye.R')]
rows={}
for zi,z in enumerate(Z):
    q=[]
    for j in range(-48,48):
        if any(l<j<h and lo<z<hi for l,h,lo,hi,n in windows):q.append(None)
        else:q.append(pt(*skull(j,z)))
    q=q[48:]+q[:48]
    for k in range(-48,48):
        if zi and any(l<=k<h and lo<z<=hi for l,h,lo,hi,n in windows):continue
        F.append((r[k],r[(k+1)%N],q[(k+1)%N],q[k]))
    r=q;rows[z]=q
top=pt(0,.021,6.5)
for j in range(N):F.append((r[j-1],r[j],top))
def border(l,h,lo,hi):
    zs=Z[Z.index(lo):Z.index(hi)+1]
    m=(len(zs)-1)//2
    seq=([rows[z][h%N] for z in zs[m:-1]]+
         [rows[hi][k%N] for k in range(h,l,-1)]+
         [rows[z][l%N] for z in zs[:0:-1]]+
         [rows[lo][k%N] for k in range(l,h)]+
         [rows[z][h%N] for z in zs[:m]])
    return seq
def interp(a,b,t):
    return (1-t)*np.asarray(a)+t*np.asarray(b)
def orbital(x,z):
    return -.406+.93*x*x+1.36*(abs(x)-.153)**2+1.85*(z-.411)**2
def eye(sign,t,expand=0,depth=0):
    u=cos(t)*sign
    x=sign*(.187+(.119+expand)*u)
    z=.397+.021*u+(.076+expand*.8 if sin(t)>0 else .061+expand*.8)*sin(t)*(1-.24*u*u)
    return (x,orbital(x,z)-depth,5.5+z)
def lip(t,rad,depth):
    u=cos(t)
    x=(.083+rad)*u
    z=.171+.011*u+.011*u*u+(.0046+.51*rad)*sin(t)
    return x,-.399+.98*x*x-depth,5.5+z
# Cyclopean axes are shared. Independent groups retain asymmetric editing.
lids={}
for l,h,lo,hi,name in windows:
    outer=border(l,h,lo,hi);a=outer
    steps=len(a);angles=np.arange(steps)*2*pi/steps
    mouth=name=='Mouth'
    sign=1 if name=='Eye.L' else -1
    if mouth: anchor=[lip(t,.032,.001) for t in angles]
    else: anchor=[eye(sign,t,.027,.010) for t in angles]
    for w in [.24,.5,.76]:
        layer=[]
        for i,t in enumerate(angles):
            v=interp(P[outer[i]],anchor[i],w)
            if not mouth:
                v[1]+=sin(pi*w)*(.002*max(0,sin(t))-.003*max(0,-sin(t)))
            layer.append(v)
        b=ring(name+'.Transition',layer);bridge(a,b);a=b
    if mouth:
        for n,rad,dp,m in [('Orbit',.032,.001,0),('Roll',.021,.007,0),('Vermilion',.008,.009,0),('Line',0,.005,0),('Seal',-.004,.000,11)]:
            b=ring(name+'.'+n,[lip(t,rad,dp) for t in angles]);bridge(a,b,m);a=b
        for i in range(steps//2):
            corners=list(dict.fromkeys([a[i],a[i+1],a[-i-1],a[-i]]))
            slots[len(F)]=11;F.append(corners)
    else:
        for n,rad,dp in [('Socket',.027,.010),('Fold',.019,.009),('Ridge',.010,.012),('Aperture',0,.009),('Margin',-.0005,.005),('Return',.010,.004),('Fornix',.020,.0028)]:
            b=ring(name+'.'+n,[eye(sign,t,rad,dp) for t in angles]);bridge(a,b);a=b
            if n=='Aperture':lids[sign]=b
        # Wrap around the scleral cap with a blind socket in the cranium.
        for n,rad,dp in [('Rim',.023,-.017),('Back',.014,-.053),('Floor',-.029,-.075),('Core',-.057,-.082)]:
            b=ring(name+'.'+n,[eye(sign,t,rad,dp) for t in angles]);bridge(a,b);a=b
        ctr=pt(.187*sign,-.296,5.9)
        for i in range(steps):F.append((a[i-1],a[i],ctr))
# Relax the outer cheek, lip transition and cranial shell, preserving aperture and seal.
adj=defaultdict(set)
for face in F:
    for i,j in zip(face,face[1:]+face[:1]):
        adj[i].add(j);adj[j].add(i)
preserve=set(i for k,ids in bone.items() if not k.endswith('.Transition') and not k.startswith('Neck.') for i in ids)
smooth=[i for i,(x,y,z) in enumerate(P) if i not in preserve and 5.34<z<6.29 and (abs(x)>.065 or y>-.27 or z<5.73 or z>5.99)]
for step in range(6):
    changes={i:np.mean([P[v] for v in adj[i]],axis=0) for i in smooth}
    for i,m in changes.items():
        P[i]=interp(P[i],m,.42).tolist()
# Anchor the menton after smoothing, taper gently to the mandibular angle.
shift=min(z for x,y,z in P if abs(x)<.004 and y<-.28 and z>5.4)-5.5
for co in P:
    x,y,z=co
    if z>5.39 and y<-.12:
        co[2]-=shift*exp(-(x/.119)**2-((y+.315)/.112)**2-((z-5.51)/.067)**2)
        co[0]*=1-.05*exp(-((z-5.606)/.091)**2-((y+.24)/.18)**2)
skin=mesh('Marisa • continuous anatomy',P,F,0)
skin.data.materials.append(M[11])
for f in slots:skin.data.polygons[f].material_index=1
for k,ids in bone.items():
    skin.vertex_groups.new(name=k).add(list(map(int,ids)),1.,'REPLACE')
skin['R02']='Eyelid rings around a fitted eye insert. No expression keys yet.'
skin['A02']='Original geometry preserved below first neck boundary.'
tree=BVHTree.FromPolygons(P,F)
def seat(x,z,d):
    hit,_,_,_=tree.ray_cast((x,-1.,5.5+z),(0,1,0))
    assert hit is not None
    return (x,hit.y-d,5.5+z)
def strip(n,fn,U,V,m,flip=1):
    vs=[fn(i/U,j/V) for i in range(U+1) for j in range(V+1)]
    fs=[]
    for i in range(U):
        for j in range(V):
            k=i*(V+1)+j
            fs.append((k,k+V+1,k+V+2,k+1)[::flip])
    return mesh(n,vs,fs,m)
def line(n,fn,w,d,m,L=36):
    def sample(t,u):
        x,z=fn(t);a,b=fn(t+.0001);c,e=fn(t-.0001)
        dx=a-c;dz=b-e
        s=(u-.5)*w(t)/sqrt(dx*dx+dz*dz)
        return seat(x-s*dz,z+s*dx,d)
    return strip(n,sample,L,3,m)
def taper(t):return .025+.975*sin(pi*t)**.6
group('02 • Sclera')
for sign in [-1,1]:
    suffix='.R' if sign<0 else '.L'
    v=[];f=[]
    for i,(q,dy) in enumerate([(.18,0),(.35,0),(.5,0),(.65,0),(.78,0),(.9,0),(.98,0),(1,-.0),(1,.013),(.8,.03),(.41,.043)]):
        for k in range(64):
            t=k*pi/32
            X,_,Z1=eye(sign,t,.012)
            x=.187*sign+q*(X-.187*sign)
            z=.403+q*(Z1-5.903)
            v.append((x,orbital(x,z)+dy,5.5+z))
            if i:
                j=i*64+k;l=i*64+(k+1)%64
                f.append((j-64,j,l,l-64))
    for i,dy in [(0,0),(10,.047)]:
        ctr=len(v);v.append((.187*sign,orbital(.187,.403)+dy,5.903))
        for k in range(64):f.append((i*64+k,i*64+(k+1)%64,ctr)[::1 if i==0 else -1])
    mesh('Eye insert'+suffix,v,f,5)
group('03 • Eyes and brows')
for sign in [-1,1]:
    suffix='.R' if sign<0 else '.L'
    for key,x,z,rx,rz,d,m in [
        ('Iris rim',.177,.405,.068,.075,.0006,4),('Iris',.177,.402,.061,.070,.001,3),
        ('Lower arc',.177,.367,.047,.024,.0014,7),('Pupil',.177,.409,.020,.034,.0019,1),
        ('Catchlight',.177-sign*.026,.441,.012,.012,.0022,6),('Pin light',.177+sign*.043,.383,.0048,.0048,.0024,6)]:
        def disk(t,u):
            a=(t-.5)*.975*pi
            X=sign*x+rx*sin(a);Z=z+rz*cos(a)*(2*u-1)
            return X,orbital(X,Z)-d,5.5+Z
        strip(key+suffix,disk,34 if rx>.03 else 16,12 if rx>.03 else 6,m)
    def eyelid(t,u,up):
        a=(pi*(1-t) if sign>0 else pi*t)*(1 if up else -1)
        r=(.003+.021*taper(t)*(.33+1.06*t) if up else .0008+.0045*taper(t)*(.25+1.18*t))
        x,y,z=eye(sign,a,(u-.24)*r,.0143 if up else .0137)
        return x,y,z
    for upper in [True,False]:
        strip(('Upper line' if upper else 'Lower line')+suffix,lambda t,u:eyelid(t,u,upper),48,3,1,sign if upper else -sign)
    def wing(t,u):
        x=sign*(.260+.077*t)
        z=.458-.069*t+.072*t*t+(.5-u)*(.024*(1-t)+.00065)
        return x,orbital(x,z)-.016,5.5+z
    strip('Outer flick'+suffix,wing,22,3,1,-sign)
    for i in [0,1]:
        def lash(t,u):
            x=sign*(.236+i*.024+.039*t)
            z=.474-.012*i+.026*t*t+(.5-u)*(.011*(1-t)+.0008)
            return x,orbital(x,z)-.0151,5.5+z
        strip('Lash'+suffix,lash,16,2,1,-sign)
    line('Fold accent'+suffix,lambda t:(sign*(.102+.169*t),.463+.031*sin(t*2.95)+.014*t),lambda t:.004*taper(t),.0019,11)
    line('Brow'+suffix,lambda t:(sign*(.077+.205*t),.535+.026*sin(t*3.61)-.008*t+sign*.016*(1-t)),lambda t:.018*taper(t)*(.99-.6*t),.0022,2)
group('04 • Cheek marks')
def bez(path,t):
    n=len(path)-1
    return tuple(sum(comb(n,i)*t**i*(1-t)**(n-i)*p[k] for i,p in enumerate(path)) for k in (0,1))
for sg in [-1,1]:
    path=[(-.169,.239),(-.218,.239+sg*.017),(-.195,.239+sg*.087),(-.143,.239+sg*.061),(-.156,.239+sg*.032)]
    line('Double curl.R',lambda t:bez(path,t),lambda t:.007+.014*sin(t*pi)**.7,.0027,9,42)
strip('Diamond.L',lambda t,u:seat(.183+(u-.5)*.066*(1-.993*abs(2*t-1)),.241+(t-.5)*.121,.0025),28,8,10,-1)
group('05 • Fixed A02 cameras and lights')
for o in imported:
    if o.type in ('LIGHT','CAMERA'): C.objects.link(o)
for key in ['Face34','ThreeQuarter','Profile']:
    a=C.objects[key];o=a.copy();o.name=key+('Right' if key=='Profile' else 'Left')
    o.location.x=-a.location.x;o.rotation_euler.z=-a.rotation_euler.z
    C.objects.link(o)
S.camera=C.objects['Face']
S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.samples=96;S.cycles.use_denoising=False
S.cycles.max_bounces=1;S.cycles.adaptive_threshold=.018;S.cycles.sample_clamp_indirect=1.0
S.render.resolution_x=S.render.resolution_y=1120;S.render.resolution_percentage=100
S.render.image_settings.file_format='PNG';S.view_settings.view_transform='Standard'
S.render.filepath='//002B-preview.png'
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            sp=area.spaces.active;sp.region_3d.view_perspective='CAMERA'
            sp.region_3d.view_camera_zoom=4;sp.overlay.show_overlays=False
            sp.shading.color_type='MATERIAL';sp.shading.light='STUDIO';sp.shading.show_specular_highlight=False
bpy.data.orphans_purge(do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
