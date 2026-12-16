"""Marisa • H-space mannequin. Python with NumPy and SciPy, no Blender needed.
Closed cross-sections blended before sampling. Half domain mirrored along X.
One head = 1 here. Bake metres only in Blender.
"""
from pathlib import Path
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter
import sys

def axis(segments):
    return np.r_[tuple(np.linspace(a,b,n,endpoint=False) for a,b,n in segments)].astype('f')
ax=axis([(0,.85,43),(.85,1.43,63)])
ay=axis([(-.74,-.25,23),(-.25,.21,40),(.21,.66,22)])
az=axis([(-.08,.35,29),(.35,2.6,105),(2.6,3.53,93),(3.53,5.95,122)])
x,y,z=np.ix_(ax,ay,az)
def feather(a,b,k):
    return np.minimum(a,b)-.25/k*np.maximum(k-np.abs(a-b),0)**2
def g(v,m,s):
    return np.exp(-((v-m)/s)**2)
def stack(rings,exp=2.0):
    """(height, x, y, half-width, front radius, [rear radius])."""
    R=np.array([r if len(r)==6 else (*r,r[-1]) for r in rings])
    h=np.clip(az,R[0,0],R[-1,0])
    mx,my,rx,f,b=PchipInterpolator(R[:,0],R[:,1:])(h).astype('f').T
    dy=y-my
    ry=np.where(dy<0,f,b)
    length=(np.abs((x-mx)/rx)**exp+np.abs(dy/ry)**exp)**(1/exp)
    return np.maximum((length-1)*np.minimum(rx,ry),np.maximum(R[0,0]-az,az-R[-1,0]))

# Shoulder girdle, torso, pelvis and neck. Smooth opaque study surface.
body=stack([
 (3.225,0,.042,.075,.065),(3.27,0,.04,.255,.177),
 (3.385,0,.05,.438,.246,.327),(3.545,0,.055,.551,.31,.38),
 (3.68,0,.055,.565,.335,.345),(3.83,0,.038,.523,.327,.298),
 (4.06,0,.02,.432,.284,.237),(4.18,0,0,.407,.267,.235),
 (4.32,0,-.008,.425,.276,.251),(4.54,0,-.012,.491,.302,.285),
 (4.74,0,-.006,.523,.363,.305),(4.83,0,.001,.526,.355,.304),
 (5.01,0,.015,.547,.277,.286),(5.13,0,.026,.578,.239,.254),
 (5.20,0,.035,.556,.192,.222),(5.258,0,.046,.418,.173,.196),
 (5.325,0,.052,.246,.162,.181),(5.4,0,.051,.185,.156,.175),
 (5.5,0,.042,.169,.158,.177),(5.66,0,.029,.18,.17,.2),
 (5.77,0,.027,.195,.174,.207),(5.8,0,.025,.072,.086)
],2.12)
body+=.018*g(x,0,.059)*g(z,4.75,.63)*np.clip(y*6,0,1)
body-=.015*g(z,5.14+.041*x+.038*np.sin(3*x),.033)*g(x,.309,.215)*np.clip(-y*6,0,1)
body+=.019*g(x,0,.068)*g(z,5.187,.086)*np.clip(-y*6,0,1)
body-=.014*g(x,.136-.18*(z-5.29),.026)*g(z,5.383,.153)*np.clip(-y*7,0,1)

leg=stack([
 (.08,.321,.014,.083,.078),(.18,.321,.037,.114,.133),
 (.285,.321,.043,.112,.131),(.42,.32,.052,.105,.122),
 (.58,.319,.053,.114,.13),(.88,.328,.064,.166,.164,.185),
 (1.13,.335,.062,.191,.185,.226),(1.26,.337,.046,.194,.18,.216),
 (1.48,.324,-.007,.163,.166,.17),(1.62,.31,-.052,.156,.145,.155),
 (1.75,.303,-.068,.175,.178,.165),(1.84,.305,-.06,.181,.182,.17),
 (1.94,.309,-.036,.185,.182,.183),(2.18,.316,-.009,.208,.221,.223),
 (2.47,.327,.012,.241,.257,.237),(2.84,.338,.041,.278,.303,.282),
 (3.10,.338,.061,.296,.318,.305),(3.34,.329,.069,.304,.31,.344),
 (3.5,.31,.065,.303,.3,.315),(3.66,.304,.065,.254,.226,.238),
 (3.78,.308,.052,.13,.141)
])
leg-=.013*g(z,1.762,.094)*g(x,.295,.096)*np.clip(-y*7,0,1)
leg-=.016*g(z,.275+.1*(x-.32),.048)*g(y,.03,.065)
body=feather(body,leg,.105)
del leg
# Bare foot proxy. Narrow arch, asymmetric forefoot, flattened ground contact.
s=.036-y
t=(x-.323)-.13*s
def ell(dx,dy,dz,a,b,c):
    return (((dx/a)**2+(dy/b)**2+(dz/c)**2)**.5-1)*min(a,b,c)
foot=ell(t,s+.03,z-.123,.124,.165,.144)
foot=feather(foot,ell(t,s-.159,z-.126+.24*(s-.159),.124,.263,.123),.057)
foot=feather(foot,ell(t,s-.345,z-.084,.155,.197,.101),.048)
foot=feather(foot,ell(t+.027,s-.464-.18*(-t),z-.068,.13,.148,.072),.047)
body=feather(body,foot,.052)
body=-feather(-body,z,.026)
del foot

arm=stack([
 (3.19,1.074,-.109,.063,.061),(3.27,1.054,-.073,.082,.088),
 (3.39,1.027,-.045,.079,.083),(3.56,.992,-.008,.101,.105),
 (3.83,.928,.024,.133,.134),(3.99,.885,.045,.143,.151),
 (4.14,.841,.061,.124,.137),(4.225,.821,.058,.125,.142),
 (4.38,.788,.045,.132,.142),(4.66,.718,.023,.146,.153),
 (4.84,.686,.022,.146,.154),(5.015,.635,.022,.176,.186),
 (5.092,.603,.024,.181,.184),(5.167,.577,.022,.153,.142),
 (5.213,.566,.025,.11,.095),(5.236,.554,.025,.043,.045)
])
body=feather(body,arm,.084)
del arm
# Relaxed hands. Local coordinates across the palm and toward the back.
u=.72*(x-1.057)+.694*(y+.076)
v=.72*(y+.076)-.694*(x-1.057)
def capsule(a,b,ra,rb):
    U,V,Z=a
    f,h,j=np.subtract(b,a)
    q=np.clip(((u-U)*f+(v-V)*h+(z-Z)*j)/(f*f+h*h+j*j),0,1)
    return np.sqrt((u-U-f*q)**2+(v-V-h*q)**2+(z-Z-j*q)**2)-(ra+(rb-ra)*q)
hand=capsule((0,0,3.29),(.023,-.045,3.108),.078,.074)
for k in range(4):
    a=(k-1.5)*.064+.025
    hand=feather(hand,capsule((.012,-.014,3.223),(a,-.045,3.064+.011*abs(k-1)),.055,.042),.024)
body=feather(body,hand,.036)
del hand
for k,(ln,rr) in enumerate([(.223,.032),(.254,.033),(.233,.031),(.187,.0275)]):
    a=(k-1.5)*.074+.024
    d=(k-1.32)*.034
    h=3.052+.012*abs(k-1)
    p0=(a,-.043,h+.019)
    p1=(a+d*.5,-.065,h-ln*.45)
    p2=(a+d*.86,-.059+.003*k,h-ln*.77)
    p3=(a+d,-.035+.006*k,h-ln)
    digit=np.minimum(capsule(p0,p1,rr*1.08,rr),capsule(p1,p2,rr,rr*.88))
    digit=np.minimum(digit,capsule(p2,p3,rr*.88,rr*.81))
    body=feather(body,digit,.015)
body=feather(body,capsule((-.057,0,3.194),(-.142,.016,3.091),.056,.039),.027)
body=feather(body,capsule((-.142,.016,3.091),(-.179,.043,3.001),.038,.031),.011)
body=gaussian_filter(body,.72,mode='nearest')
# Surface nets. Interpolate the crossing points in physical coordinates.
field=np.concatenate((body[:0:-1],body),axis=0)
axes=[np.r_[-ax[:0:-1],ax],ay,az]
del body
# A saddle face with four sign changes has ambiguous connectivity.
# Separate adjacent fingers at sub-cell contacts. Do not join the two sheets.
for _ in range(16):
    inside=field<0
    edits=0
    for i,j in ((0,1),(1,2),(2,0)):
        b=np.roll(inside,-1,i)
        four=(inside!=b)&(inside!=np.roll(inside,-1,j))&(inside==np.roll(b,-1,j))
        cell=np.array(np.nonzero(four)).T
        if len(cell)==0:continue
        e=np.eye(3,dtype=int)
        nodes=cell[:,None,:]+np.array([e[0]*0,e[i],e[j],e[i]+e[j]])
        val=field[tuple(nodes.transpose(2,0,1))]
        idx=nodes[np.arange(len(nodes)),np.where(val<0,-val,1e9).argmin(axis=1)]
        field[tuple(idx.T)]=.001
        edits+=len(idx)
    if not edits:break
assert not edits
inside=field<0
shape=field.shape
edges=[]
sums=np.zeros((*shape,4),np.float32)
for i in range(3):
    mask=inside!=np.roll(inside,-1,axis=i)
    start=np.array(np.nonzero(mask)).T
    end=start.copy();end[:,i]+=1
    f=field[tuple(start.T)];h=field[tuple(end.T)]
    p=np.array([a[idx] for a,idx in zip(axes,start.T)]).T
    p[:,i]+=(axes[i][end[:,i]]-p[:,i])*f/(f-h)
    j,k=(i+1)%3,(i+2)%3
    q=np.eye(3,dtype=int)
    cells=start[:,None,:]+np.array([-q[j]-q[k],-q[k],q[0]*0,-q[j]])
    cells[f>0]=cells[f>0,::-1]
    for cell in cells.transpose(1,0,2):
        sums[tuple(cell.T)]+=np.c_[p,np.ones(len(p))]
    edges.append(cells)
used=sums[:,:,:,3]>0
ids=np.full(shape,-1,np.int32)
ids[used]=np.arange(used.sum())
verts=sums[used]
verts=verts[:,:3]/verts[:,3:]
quads=np.concatenate([ids[tuple(e.transpose(2,0,1))] for e in edges])
assert quads.min()>=0
# Light fairing to even out sampling at muscles and finger junctions.
a=quads.ravel();b=np.roll(quads,1,axis=1).ravel()
n=np.bincount(a)
for w in (.42,.38,.33):
    avg=np.stack([np.bincount(a,weights=col[b])/n for col in verts.T],axis=1)
    verts+=w*(avg-verts)
verts[:,2]-=verts[:,2].min()
e,count=np.unique(np.sort(np.stack([a,b],1),1),axis=0,return_counts=True)
print('Euler',len(verts)-len(e)+len(quads),'bad edges',np.sum(count!=2))
assert np.all(count==2)
path=Path(sys.argv[1])
with path.open('xb') as f:np.savez_compressed(f,points=verts,faces=quads)
print(verts.min(axis=0),verts.max(axis=0),len(quads))
