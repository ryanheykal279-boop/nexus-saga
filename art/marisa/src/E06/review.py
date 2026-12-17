"""Render isolated validation poses in Cycles. Camera adjustments stay in memory."""
import bpy,sys
import numpy as np
from pathlib import Path
from mathutils import Vector
from math import sin,cos,radians
sys.path.insert(0,str(Path(__file__).resolve().parent))
from motion import apply,POSES,CLIPS

FACES=['Neutral','Thinking','Determined','Gaze_blink','Look_left','Look_right','Look_up','Look_down']
ANGLES={'dodge':27,'attack':-53,'skill_cast':19,'walk_contact':-52,'run':-57,'hit_reaction':-41,
        'knockback':-56,'death_fall':-61,'shoulder_rotation':-25,'elbow_max':-52,'hip_knee_ankle':54,
        'thigh_tabard':-62,'arms_close':-24,'expression_extreme':-31,'ik_reach':-34,'ik_pole':-34}
CLIP_ANGLES=dict(zip(CLIPS,[0,-52,-52,-53,20,-42,-63]))
def tiles():
    for clip,num in CLIPS.items():
        for i in range(6):
            f={'Idle':[1,9,17,21,28,35],'Walk':[1,4,8,11,14,18],'Run':[1,4,8,11,14,18],
               'Attack':[1,7,9,11,15,21],'SkillCast1':[1,10,14,19,24,31],
               'Hit':[1,3,5,8,11,17],'Fall':[1,7,15,20,24,31]}[clip][i]
            yield f'{clip}_{f:02}',f'{clip}/{f}',CLIP_ANGLES[clip]
def box(angle,elevation):
    a,h=map(radians,(angle,elevation))
    eye=Vector((sin(a)*cos(h),-cos(a)*cos(h),sin(h)))
    rot=(-eye).to_track_quat('-Z','Y')
    dg=bpy.context.evaluated_depsgraph_get()
    A=np.asarray(rot.to_matrix())
    parts=[]
    for o in bpy.context.scene.objects:
        if o.type!='MESH' or o.hide_render:continue
        ev=o.evaluated_get(dg)
        xyz=np.empty(len(ev.data.vertices)*3,np.float32)
        ev.data.vertices.foreach_get('co',xyz)
        B=np.array(ev.matrix_world)
        parts.append((xyz.reshape(-1,3)@B[:3,:3].T+B[:3,3])@A)
    p=np.vstack(parts)
    low,high=p.min(axis=0),p.max(axis=0)
    look=rot@Vector((low+high)/2)
    return rot,look+eye*3,high-low

def render(folder,key,pose,angle,w,h,samples,kind):
    out=folder/(key+'.png')
    assert not out.exists()
    s=bpy.context.scene
    r=apply(pose)
    c=s.camera=bpy.data.objects['Front']
    if kind=='face':
        c.location=(0,-3,1.465)
        c.rotation_euler=(radians(90),0,0)
        c.data.ortho_scale=.273
    elif key=='finger_curl':
        c.location=(-.262,-3,.772)
        c.rotation_euler=(radians(90),0,0)
        c.data.ortho_scale=.205
    else:
        fall=pose.startswith('Fall/')
        q,c.location,extent=box(angle,32 if fall else 6)
        c.rotation_euler=q.to_euler()
        c.data.ortho_scale=1.12*max(extent[0]*max(1,h/w),extent[1]*max(1,w/h))
    bpy.context.view_layer.update()
    s.render.resolution_x=w
    s.render.resolution_y=h
    s.render.resolution_percentage=100
    s.render.dither_intensity=0
    s.render.image_settings.file_format='PNG'
    s.render.image_settings.color_mode='RGB'
    s.render.image_settings.compression=68
    s.cycles.seed=37
    s.cycles.samples=samples
    s.cycles.use_adaptive_sampling=False
    s.render.filepath=str(out)
    assert 'FINISHED' in bpy.ops.render.render(write_still=True)
    print('DONE',key,flush=True)
if __name__=='__main__':
    folder,kind,samples,*names=sys.argv[sys.argv.index('--')+1:]
    folder=Path(folder).resolve()
    folder.mkdir(exist_ok=True,parents=True)
    if kind=='face':jobs=[(n,n,0,474,362) for n in FACES]
    elif kind=='clip':jobs=[(*job,254,312) for job in tiles()]
    else:
        jobs=[(n,v,ANGLES.get(n,0),*( (960,600) if n=='death_fall' else (620,808) )) for n,v in POSES.items()]
    for key,pose,angle,w,h in jobs:
        if names and key not in names:continue
        if kind=='proxy':w,h=w//2,h//2
        render(folder,key,pose,angle,w,h,int(samples),kind)
