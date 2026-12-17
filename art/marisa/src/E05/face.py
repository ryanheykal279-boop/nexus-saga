"""D04 facial cage deltas in mm. Rig sliders feed relative keys via simple expressions."""
import bpy,numpy as np
from rig import BODY,points,smooth

# Width increment, corner arc, opening, inner/outer brow, tilt and chin descent.
PROFILES={
    'Smile':(3.8,4.5,1.8,2.8,1.,1.,.6),
    'Laugh':(4.,5.,13.,4.,1.,0.,4.8),
    'Surprised':(-9.,-2.5,12.,6.,5.,-2.,4.),
    'Curious':(-1.5,.5,3.,3.,1.,2.,1.),
    'Thinking':(-3.,-.9,0.,-2.,1.,-3.,0.),
    'Wink_L':(2.,3.,.7,1.,.6,1.5,0.),
    'Wink_R':(2.,3.,.7,1.,.6,-1.5,0.),
    'Determined':(.3,-1.8,0.,-8.,2.,-2.2,0.),
    'Annoyed':(0.,-5.,3.,-7.,3.,-2.,1.),
    'Sad':(-1.,-6.,.1,3.,-4.,-2.6,0.),
    'Blink_L':(0.,)*7,
    'Blink_R':(0.,)*7,
    'Jaw_Open':(-2.,-1.8,13.5,0.,0.,-1.,6.),
    'Mouth_Open':(-.6,-1.,7.,0.,0.,-.7,1.),
    'Mouth_Frown':(0.,-6.6,0.,0.,0.,-2.55,0.)}
LABELS=list(PROFILES)
def close(name,side):
    return name=='Laugh' or name in ('Blink_'+side,'Wink_'+side)
def bind_driver(key,rig,name):
    d=key.driver_add('value').driver
    d.type='SCRIPTED'
    def var(n):
        v=d.variables.new()
        v.name='k'+str(LABELS.index(n))
        v.type='SINGLE_PROP'
        v.targets[0].id=rig
        v.targets[0].data_path='["'+n+'"]'
        return v.name
    if name.startswith('Blink_'):
        d.expression=var(name)+'*max(0,1-'+var('Laugh')+'-'+var('Wink_'+name[-1])+')'
    elif name in LABELS[12:]:
        terms={n:var(n) for n in LABELS[12:]}
        factor='max(0,1-'+var('Laugh')+'-'+var('Surprised')+')'
        d.expression=terms[name]+'*'+factor+'/max(1,'+'+'.join(terms.values())+')'
    else:
        terms={n:var(n) for n in LABELS[:10]}
        d.expression=terms[name]+'/max(1,'+'+'.join(terms.values())+')'
def keyblock(o,name,q,rig):
    if not o.data.shape_keys:o.shape_key_add(name='Neutral',from_mix=False)
    k=o.shape_key_add(name=name,from_mix=False)
    k.data.foreach_set('co',np.ascontiguousarray(q*.001,dtype=np.float32).ravel())
    bind_driver(k,rig,name)

def mouth(p,q,groups,name):
    width,arc,gap,_,_,tilt,chin=PROFILES[name]
    if name.startswith('Blink'):return
    x,y,z=p.T
    region=(z>1368)&(z<1435)&(y<-60)&(np.abs(x)<35)
    a,b,c=p[region].T
    lower=smooth(1417.75,1401,c)*smooth(34,14,np.abs(a))*smooth(61,85,-b)*smooth(1368,1386,c)
    q[region,2]-=chin*lower
    q[region,1]+=chin*.23*lower
    for key in ('Transition','Orbit','Roll','Vermilion','Line','Seal'):
        idx=groups['Mouth.'+key]
        for level,ids in enumerate(np.split(idx,len(idx)//40)):
            t=np.arange(40)*np.pi/20
            u,v=np.cos(t),np.sin(t)
            amp={'Transition':(.18,.4,.62)[level],'Orbit':.80,'Roll':.94,'Vermilion':1.,'Line':1.,'Seal':1.}[key]
            opening=gap*np.where(v>0,.29,.71)*v
            s=np.clip(x[ids]/20.6,-1,1)
            lift=(arc*(s*s-.26)+tilt*s)*smooth(34,22,abs(x[ids]))
            q[ids,0]=x[ids]+width*u*amp
            q[ids,2]=z[ids]+amp*opening+lift*smooth(1434,1424,z[ids])*smooth(1402,1414,z[ids])-chin*.54*np.maximum(-v,0)*(1-amp)
            q[ids,1]=y[ids]+.0038*(q[ids,0]**2-x[ids]**2)+amp*gap*.058*np.maximum(-v,0)
            if key=='Seal':q[ids,1]+=gap*.14*np.abs(v)
def arch(u,name):
    return 1473.89+4.89*u+(1-u*u)*(4.0 if name=='Laugh' or name.startswith('Wink') else -2.6)
def depth(z,old):
    return .0074*((z-1477.75)**2-(old-1477.75)**2)
def lids(p,q,groups,name,side):
    if not close(name,side):return
    sign=1 if side=='L' else -1
    for key,f in [('Socket',.1),('Fold',.29),('Ridge',.69),('Aperture',1.),('Margin',1.),('Return',.61),('Fornix',0.)]:
        ids=groups['Eye.'+side+'.'+key]
        t=np.arange(len(ids))*2*np.pi/len(ids)
        u,v=sign*np.cos(t),np.sin(t)
        x,y,z=p[ids].T
        if key in ('Aperture','Margin'):
            u=(abs(x)-46.275)/29.275
        new=z+f*(arch(u,name)+.38*v-z)
        q[ids,2]=new
        q[ids,1]=y+depth(new,z)-f*np.abs(v)*(1.04 if key in ('Ridge','Aperture') else .91)

def detail(o,p,name,side):
    n=o.name
    q=p.copy()
    x,y,z=p.T
    if n.startswith('Brow'):
        _,_,_,inside,outside,_,_=PROFILES[name]
        if name=='Curious' and side=='R':inside,outside=-5.,1.
        if name=='Thinking' and side=='L':inside,outside=5.,2.
        if name=='Wink_'+side:inside,outside=-3.,-1.
        t=np.repeat(np.linspace(0,1,37),4)
        q[:,2]+=inside*(1-t)+outside*t
        q[:,1]-=np.abs(q[:,2]-z)*.16
        return q
    if not close(name,side):return q
    if n.startswith(('Upper line','Lower line')):
        u=-np.cos(np.repeat(np.linspace(0,np.pi,49),4))
        across=np.tile(np.linspace(0,1,4),49)
        upper=n.startswith('Upper')
        weight=np.sin(np.repeat(np.linspace(0,np.pi,49),4))**.65
        wide=(.6+4.1*weight*(.78+.34*u)) if upper else (.18+.42*weight)
        q[:,0]=np.sign(x)*(46.275+29.275*u)
        q[:,2]=arch(u,name)+(across-.4)*wide*(1 if upper else -1)
        lateral=.00372*(q[:,0]**2-x**2)+.00544*((abs(q[:,0])-38.25)**2-(abs(x)-38.25)**2)
        q[:,1]+=depth(q[:,2],z)+lateral-(1.21 if upper else .55)
    elif n.startswith('Fold'):
        q[:,2]-=6.5
        q[:,1]+=depth(q[:,2],z)-1.35
    else:
        t=np.repeat(np.linspace(0,1,23 if n.startswith('Outer') else 17),4 if n.startswith('Outer') else 3)
        u=(np.abs(x)-46.3)/29.3
        start=arch(np.clip(u,-1.,1.),name)
        if n.startswith('Outer'):
            q[:,2]=start+1.25-1.6*t+5.1*t*t+(np.tile(np.linspace(.5,-.5,4),23))*(3.3-3.15*t)
        else:
            q[:,2]=start+1.65+4.9*t*t+np.tile(np.linspace(.5,-.5,3),17)*(2.15-1.96*t)
        q[:,1]+=depth(q[:,2],z)-1.04
    return q
def setup(rig):
    for name in LABELS:
        rig[name]=0.
        rig.id_properties_ui(name).update(min=0.,max=1.,default=0.,description='E05 • '+name+' | 0 neutral, 1 full')
    body=bpy.data.objects[BODY]
    byindex={g.index:[] for g in body.vertex_groups if g.name.startswith(('Mouth.','Eye.'))}
    for v in body.data.vertices:
        for g in v.groups:
            if g.group in byindex:byindex[g.group].append(v.index)
    groups={body.vertex_groups[k].name:np.array(v) for k,v in byindex.items()}
    p=points(body)
    for name in LABELS:
        q=p.copy()
        mouth(p,q,groups,name)
        for side in 'LR':lids(p,q,groups,name,side)
        assert np.max(np.abs(q-p))>.1,name
        keyblock(body,name,q,rig)
    for o in bpy.context.scene.objects:
        if o.type!='MESH' or not o.name.startswith(('Brow','Upper line','Lower line','Lash','Fold accent','Outer flick')):continue
        p=points(o)
        for name in LABELS:
            q=detail(o,p,name,'L' if '.L' in o.name else 'R')
            if np.max(abs(q-p))>.001:keyblock(o,name,q,rig)
    body['R02']='E05 relative eyelid and lip keys driven by armature custom properties'
    rig.update_tag()
