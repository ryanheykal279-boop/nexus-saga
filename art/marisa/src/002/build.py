"""Build the first Marisa study from the neutral body field. Run in Blender 4.3.2."""
import bpy, sys, numpy as np, bmesh
from math import sin,cos,sqrt,pi,exp,atan2
from mathutils import Vector
from pathlib import Path
base=Path(__file__).resolve().parents[2]
data,dest=[Path(p).resolve() for p in sys.argv[sys.argv.index('--')+1:]]
assert dest.is_relative_to(base) and not dest.exists()
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene
S.name='MARISA • 002    /    FORM STUDY'
S.unit_settings.system='METRIC'
S['unit_H_m']=.25
S['note']='6.5H • orthographic study only • no costume, hair, rig or final materials'
S['R']='wearer right = -X • violet double curve'
def group(name):
    global C
    C=bpy.data.collections.new(name)
    S.collection.children.link(C)
def color(h):
    return tuple(((int(h[i:i+2],16)/255+.055)/1.055)**2.4 for i in (0,2,4))+(1.,)
def mat(n,h,flat=0):
    m=bpy.data.materials.new(n)
    m.diffuse_color=color(h)
    m.use_nodes=True
    p=m.node_tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value=color(h)
    p.inputs['Roughness'].default_value=.87
    p.inputs['Specular IOR Level'].default_value=.16
    if flat:
        p.inputs['Emission Color'].default_value=color(h)
        p.inputs['Emission Strength'].default_value=flat
    return m
clay=mat('00 • limestone / anatomy','D2CCDB')
ink=mat('01 • eye line','351D3E')
brow=mat('02 • brow','654867')
iris=mat('03 • iris marker','A764D9',.16)
rim=mat('04 • iris rim','542F73')
sclera=mat('05 • sclera','FFF9FF',.11)
glint=mat('06 • position guide','FFFDFD',.95)
accent=mat('07 • lower iris guide','D895EA',.23)
crease=mat('08 • form lines','937287')
curve=mat('09 • right cheek','7A3DA6')
diamond=mat('10 • left cheek','C13A7A')
mouth=mat('11 • mouth line','694356')
def mesh(n,P,F,m=clay,sub=0):
    me=bpy.data.meshes.new(n)
    me.from_pydata((np.asarray(P)*.25).tolist(),[],F)
    me.materials.append(m)
    me.update()
    o=bpy.data.objects.new(n,me)
    C.objects.link(o)
    for poly in me.polygons: poly.use_smooth=True
    if sub:
        mod=o.modifiers.new('Preview smooth','SUBSURF')
        mod.levels=sub;mod.render_levels=sub
    return o
group('01    BODY     /    6.5 H')
with np.load(data) as a:
    body=mesh('BODY • contiguous study volume',a['points'],a['faces'].tolist())
body['geometry']='surface nets • quad sculpt block • not deform topology'
group('02    CRANIUM    /    mandible + pinnae')
# Vertical section from chin to vertex. Absolute Y at forehead, sides and occiput.
sections=np.array([
[.000,.000,-.314,-.314,-.314],
[.014,.056,-.342,-.277,-.235],
[.042,.117,-.361,-.223,-.130],
[.080,.189,-.369,-.153,.020],
[.128,.242,-.375,-.067,.168],
[.175,.292,-.383,-.010,.288],
[.226,.338,-.388,.021,.370],
[.288,.371,-.390,.038,.428],
[.36,.382,-.394,.040,.463],
[.438,.389,-.401,.039,.484],
[.522,.398,-.397,.038,.493],
[.620,.400,-.377,.040,.482],
[.710,.387,-.352,.046,.451],
[.8,.347,-.311,.05,.408],
[.875,.291,-.248,.049,.342],
[.937,.211,-.166,.047,.264],
[.975,.138,-.09,.045,.184],
[.995,.063,-.019,.044,.107],
[1.,0,.041,.041,.041]])
def section(h):
    i=max(0,min(len(sections)-2,np.searchsorted(sections[:,0],h)-1))
    a,b=sections[i:i+2];p=sections[max(0,i-1)];q=sections[min(len(sections)-1,i+2)]
    d=b[0]-a[0];w=(h-a[0])/d
    r=a+(b-a)*w*w*(3-2*w)+d*w*(1-w)*((1-w)*(b-p)/(b[0]-p[0])-w*(q-a)/(q[0]-a[0]))
    return r[1:]
def gau(x,z,cx,cz,sx,sz):return exp(-((x-cx)/sx)**2-((z-cz)/sz)**2)
def fy(x,z,s=None):
    a,f,c,b=section(z) if s is None else s
    x=abs(x)
    ch=sqrt(max(0,1-(x/a)**2))
    y=c+(f-c)*ch**.79
    # Orbital plane, zygomatic plane and temples
    y+=.026*gau(x,z,.178,.394,.125,.072)
    y-=.017*gau(x,z,.151,.475,.14,.042)
    y-=.024*gau(x,z,.204,.294,.116,.09)
    y+=.008*gau(x,z,.288,.447,.066,.079)
    # Low bridge and nose tip, simplified philtrum and lip shelf
    y-=.019*gau(x,z,0,.342,.036,.083)
    y-=.047*gau(x,z,0,.272,.031,.028)
    y-=.010*gau(x,z,.022,.255,.019,.016)
    y+=.004*gau(x,z,0,.242,.022,.014)
    y-=.012*gau(x,z,0,.164,.094,.047)
    y-=.010*gau(x,z,0,.150,.059,.016)
    y+=.007*gau(x,z,.087,.176,.021,.018)
    return y
N=120
V=[(0,-.314,5.5)];F=[]
for j in range(1,97):
    z=.5-.5*cos(pi*j/97)
    r=section(z);a,f,c,b=r
    for k in range(N):
        t=2*pi*k/N
        x=a*sin(t)
        y=fy(x,z,r) if cos(t)>=0 else c-(b-c)*cos(t)
        V.append((x,y,z+5.5))
        i=1+(j-1)*N+k;l=1+(j-1)*N+(k+1)%N
        F.append((0,l,i) if j==1 else (i-N,l-N,l,i))
for k in range(N):
    F.append((1+95*N+k,1+95*N+(k+1)%N,len(V)))
V.append((0,.041,6.5))
head=mesh('HEAD • face planes and jaw',V,F,clay,1)
# Lobes, helix and recessed concha on a tilted local disc.
for side in (-1,1):
    V=[];F=[]
    for j,(r,d) in enumerate([(.001,-.031),(.37,-.025),(.56,-.014),(.68,.012),(.84,.024),(1,.0),(.88,-.034),(.63,-.061),(.001,-.066)]):
        for k in range(36):
            t=2*pi*k/36;h=r*sin(t);u=r*cos(t)*(.055+.013*h)+.018*h
            V.append((side*(.386+.77*u+.638*d),.012+.638*u-.77*d,5.829+.103*h))
            if j:
                i=j*36+k;l=j*36+(k+1)%36
                F.append((i-36,l-36,l,i)[::side])
    F.extend([tuple(range(36))[::-side],tuple(range(288,324))[::side]])
    mesh('Ear • helix '+('R' if side<0 else 'L'),V,[tuple(reversed(f)) for f in F],clay,1)
# Curved eye markers follow the edited orbital plane. All pieces are removable.
def strip(n,fn,na,nb,m,reverse=False):
    P=[fn(i/na,j/nb) for i in range(na+1) for j in range(nb+1)]
    F=[]
    for i in range(na):
        for j in range(nb):
            k=i*(nb+1)+j
            F.append((k,k+nb+1,k+nb+2,k+1)[::-1 if reverse else 1])
    return mesh(n,P,F,m)
def eye_bounds(t):
    u=max(0,min(1,t))
    a=sin(pi*u)**.72
    return .362+.025*u-.045*a,.362+.025*u+.068*a
def skin(x,h,offset=0,eye=False):
    t=(abs(x)-.061)/.224
    lo,hi=eye_bounds(t)
    bump=max(0,(h-lo)*(hi-h)) if 0<t<1 else 0
    return (x,fy(x,h)-offset-.021*min(1,bump/.0032)*eye,5.5+h)
def ribbon(n,side,path,width,depth,m,eye=False,L=40):
    def sample(t,u):
        x,z=path(t)
        a,b=path(t+.0001);c,d=path(t-.0001)
        dx=a-c;dz=b-d
        k=width(t)*(u-.5)/max(.00000001,sqrt(dx*dx+dz*dz))
        return skin(side*(x-k*dz),z+k*dx,depth,eye)
    return strip(n,sample,L,3,m,side<0)
def disk(n,side,x,z,rx,rz,offset,m):
    # Crop the projected ellipse to the lid aperture, retaining rounded sides.
    def sample(t,u):
        h=-pi*.49+pi*.98*t
        X=x+rx*sin(h); d=rz*cos(h)
        lo,hi=eye_bounds((X-.061)/.224)
        a=max(lo,z-d);b=min(hi,z+d)
        return skin(side*X,a+(b-a)*u,offset,True)
    return strip(n,sample,32 if rx>.02 else 16,10 if rx>.02 else 4,m,side<0)
def taper(t):return .012+.988*sin(pi*t)**.57
for side in (-1,1):
    label='R' if side==-1 else 'L'
    group('03    EYE • '+label+'    /    aperture + landmarks')
    def white(t,u):
        t=.0001+t*.9998
        a,b=eye_bounds(t)
        return skin(side*(.061+.224*t),a+(b-a)*u,.0025,True)
    strip('Sclera.'+label,white,48,16,sclera,side<0)
    for title,x,z,w,h,d,m in [
        ('Limbus',.171,.385,.067,.081,.0045,rim),
        ('Iris',.171,.385,.06,.075,.006,iris),
        ('Lower plane',.171,.352,.047,.025,.008,accent),
        ('Pupil',.171,.395,.021,.036,.010,ink),
        ('Light',.171-side*.027,.416,.014,.014,.012,glint),
        ('Point',.171+side*.036,.36,.0053,.0053,.012,glint)]:
        disk(title+'.'+label,side,x,z,w,h,d,m)
    ribbon('Upper lid.'+label,side,lambda t:(.061+.224*t,eye_bounds(t)[1]+.002),
           lambda t:.002+.019*taper(t)*(.35+1.3*t),.014,ink,True,64)
    ribbon('Lower lid.'+label,side,lambda t:(.084+.198*t,eye_bounds((.023+.198*t)/.224)[0]),
           lambda t:.006*taper(t)*(.28+1.3*t),.012,ink,True)
    ribbon('Wing.'+label,side,lambda t:(.229+.089*t,.424-.062*t+.071*t*t),
           lambda t:.024*(1-t)**.66+.001,.016,ink,True)
    for i in range(2):
        ribbon('Lash.'+label,side,lambda t:(.215+i*.022+.04*t,.437-.010*i+.028*t*t),
               lambda t:.012*(1-t)+.0008,.016,ink,True,16)
    ribbon('Fold.'+label,side,lambda t:(.084+.18*t,.441+.035*sin(t*2.62)+.006*t),
           lambda t:.005*taper(t),.005,crease)
    ribbon('Brow.'+label,side,lambda t:(.073+.21*t,.523+.025*sin(t*3.6)-.012*t+side*.011*(1-t)),
           lambda t:.019*taper(t)*(.98-.61*t),.005,brow)
group('04    IDENTITY    /    marks + expression')
# Double lobed, open toward the centre of the face on her anatomical right.
def bez(path,t):
    n=len(path)-1
    from math import comb
    return tuple(sum(comb(n,i)*t**i*(1-t)**(n-i)*p[k] for i,p in enumerate(path)) for k in [0,1])
for sg in (-1,1):
    path=[(.169,.229),(.207,.229+sg*.010),(.203,.229+sg*.086),(.145,.229+sg*.062),(.159,.229+sg*.03)]
    ribbon('Double curl.R',-1,lambda t:bez(path,t),lambda t:.007+.015*sin(t*pi)**.68,.005,curve,False,40)
def kite(t,v):
    z=(t-.5)*.130
    return skin(.182+(v-.5)*.071*(1-.997*abs(2*t-1)),.230+z,.005)
strip('Diamond.L',kite,32,10,diamond,True)
def smile(t):
    return (-.092+.184*t,.165+.013*(2*t-1)**2+.006*t-.003*sin(2*pi*t))
ribbon('Knowing smile',1,smile,lambda t:.007*taper(t),.004,mouth)
ribbon('Lower lip',1,lambda t:(-.027+.054*t,.138-.002*sin(pi*t)),lambda t:.003*taper(t),.003,crease)
ribbon('Nose plane',1,lambda t:(-.011+.022*t,.253-.002*sin(t*pi)),lambda t:.0035*taper(t),.004,crease)
# Neutral lamps and orthographic inspection cameras.
group('05    REVIEW    /    fixed views')
def aim(o,t):
    o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
def lamp(name,loc,power,size,target):
    l=bpy.data.lights.new(name,'SUN')
    o=bpy.data.objects.new(name,l);C.objects.link(o)
    o.location=loc;aim(o,target)
    l.angle=size;l.energy=power
lamp('Studio • key',(-1.6,-2.2,2.65),2.05,.45,(0,0,1))
lamp('Studio • fill',(1.6,-1.9,1.55),.82,.62,(0,0,1))
lamp('Studio • back',(1.4,1.4,2.7),2.25,.35,(0,0,1.25))
lamp('Studio • rear fill',(-1.4,1.75,1),1.25,.63,(0,0,.9))
for key,deg,h,span in [('Front',0,3.25,7.22),('Right',-90,3.25,7.22),('Left',90,3.25,7.22),('Back',180,3.25,7.22),('ThreeQuarter',-38,3.25,7.22),('Face',0,5.937,1.36),('Face34',-37,5.937,1.36),('Profile',90,5.937,1.36)]:
    cam=bpy.data.cameras.new(key);cam.type='ORTHO';cam.ortho_scale=span*.25
    o=bpy.data.objects.new(key,cam);C.objects.link(o)
    t=deg*pi/180;o.location=(sin(t)*3,-cos(t)*3,h*.25);aim(o,(0,0,h*.25))
S.camera=bpy.data.objects['Front']
S.world=bpy.data.worlds.new('Soft grey')
S.world.color=(.080,.067,.11)
S.render.engine='CYCLES'
S.cycles.device='CPU';S.cycles.samples=96;S.cycles.use_denoising=False;S.cycles.max_bounces=1;S.cycles.adaptive_threshold=.018;S.cycles.sample_clamp_indirect=1.0
S.render.resolution_x=768;S.render.resolution_y=1344;S.render.resolution_percentage=100
S.render.image_settings.file_format='PNG'
S.render.film_transparent=False
S.view_settings.view_transform='Standard'
S.render.filepath='//study-preview.png'
bpy.context.preferences.filepaths.save_version=0
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            sp=area.spaces.active
            sp.region_3d.view_perspective='CAMERA'
            sp.region_3d.view_camera_zoom=5
            sp.overlay.show_overlays=False
            sp.shading.color_type='MATERIAL'
            sp.shading.light='STUDIO'
            sp.shading.show_specular_highlight=False
bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
