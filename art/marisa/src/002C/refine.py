"""002C. Move selected 002B vertices only, in nominal head units. Blender 4.3.2."""
import bpy, sys, hashlib
from pathlib import Path
import numpy as np

root=Path(__file__).resolve().parents[2]
dest=Path(sys.argv[-1]).resolve()
old=root/'models/MARISA_001_blockout_v002B.blend'
assert dest.is_relative_to(root) and not dest.exists() and dest.suffix=='.blend'
assert hashlib.sha256(old.read_bytes()).hexdigest()=='13847a83a01948e4b04c8ba6b882a0a5e11bed9488512fab36b85ec671129952'
bpy.ops.wm.open_mainfile(filepath=str(old),load_ui=False,use_scripts=False)
scene=bpy.context.scene
scene.name='MARISA_001 • 002C'
scene['baseline']='abfedd298b8147c418e751c6575d39b7c094179c'
scene.render.filepath='//002C-preview.png'

def ramp(a,b,x):
    u=np.clip((x-a)/(b-a),0,1)
    return u*u*(3-2*u)

def orbit(x,z):
    return -.406+.93*x*x+1.36*(np.abs(x)-.153)**2+1.85*(z-.411)**2

def points(o):
    co=np.empty(len(o.data.vertices)*3,dtype=np.float64)
    o.data.vertices.foreach_get('co',co)
    return co.reshape(-1,3)*4

def write(o,p):
    o.data.vertices.foreach_set('co',(p*.25).ravel())
    o.data.update()

def eyes(o,p):
    # Reform the two tapered strokes in their local patch before wrapping.
    if o.name.startswith('Upper line'):
        q=p.reshape(49,4,3)
        t=np.linspace(0,1,49)[:,None,None]
        q[:]=q.mean(axis=1,keepdims=True)+(q-q.mean(axis=1,keepdims=True))*(1-.19*ramp(.35,.85,t))
        p[:,1]=orbit(p[:,0],p[:,2]-5.5)-.0143
    if o.name.startswith('Outer flick'):
        t,u=np.indices((23,4)).reshape(2,-1)/np.array([[22],[3]])
        p[:,0]=np.sign(p[:,0])*(.255+.080*t)
        p[:,2]=5.5+.462-.065*t+.066*t*t+(.5-u)*(.016*(1-t)*(.18+.82*ramp(0,.24,t))+.00055)
        p[:,1]=orbit(p[:,0],p[:,2]-5.5)-.016
    if o.name.startswith('Lash'):
        q=p.reshape(17,3,3)
        q[:,:,2]=q[:,:,2].mean(axis=1,keepdims=True)+.81*(q[:,:,2]-q[:,:,2].mean(axis=1,keepdims=True))
        p[:,1]=orbit(p[:,0],p[:,2]-5.5)-.0151
    x,y,z=p.T.copy()
    z-=5.5
    a=np.abs(x)
    zone=ramp(.025,.065,a)*ramp(.395,.336,a)*ramp(.300,.365,z)*ramp(.576,.501,z)*ramp(-.13,-.22,y)
    # Central upper arc drops most. Keep the lower margin and most of the iris stationary.
    arc=np.clip(1-((a-.187)/.141)**2,0.,1.)
    drop=zone*(.006+.0105*arc)*ramp(.387,.469,z)
    # A gently steeper lateral orbit shortens projected far-eye width at ±37°.
    newx=x-np.sign(x)*.0038*zone*ramp(.135,.305,a)
    if o.name.startswith(('Pupil','Catchlight','Pin light')):
        # Translate the motif as a whole so the lid change does not flatten the pupil.
        drop[:]=.5*(drop.min()+drop.max())
        newx=x+np.mean(newx-x)
    dy=zone*(.016*ramp(.114,.322,a)-.002)+orbit(newx,z-drop)-orbit(x,z)
    p[:,0]=newx
    p[:,1]+=dy
    p[:,2]-=drop

def soften(o,p):
    x,y,z=p.T.copy()
    z-=5.5
    # Selective relaxation. Keep smoothing above the throat, away from eyelid rings.
    nose=ramp(.107,.038,abs(x))*ramp(.205,.254,z)*ramp(.394,.313,z)*ramp(-.34,-.39,y)
    nape=ramp(.144,.233,z)*ramp(.54,.32,z)*ramp(.125,.29,y)
    # Neighbour lists from actual 002B edges. Keep face indices unchanged.
    ii=np.where(nose+nape>0)[0]
    adj={k:[] for k in ii}
    for e in o.data.edges:
        a,b=e.vertices
        if a in adj:adj[a].append(b)
        if b in adj:adj[b].append(a)
    for it in range(14):
        mean=np.array([p[adj[i]].mean(axis=0) for i in ii])
        delta=mean-p[ii]
        p[ii]+=delta*(.50*nape[ii,None])
        if it<4:
            p[ii,1]+=.31*nose[ii]*delta[:,1]
    # Retain the tiny projecting bridge and tip after smoothing.
    p[:,1]-=.005*nose*np.exp(-(x/.036)**2-((z-.283)/.038)**2)
    # Lift the flanks of the chin, preserving the central menton and mouth.
    w=ramp(.13,.038,z)*ramp(-.001,.012,z)*ramp(-.085,-.235,y)*ramp(.305,.162,abs(x))
    p[:,0]-=.061*x*w
    p[:,2]+=.012*w*ramp(.006,.130,abs(x))

for o in scene.objects:
    if o.type!='MESH':continue
    if o.name.startswith('Marisa'):
        p=points(o)
        soften(o,p)
        eyes(o,p)
        write(o,p)
    elif o.users_collection[0].name[:2] in ('02','03'):
        p=points(o)
        eyes(o,p)
        write(o,p)
bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
