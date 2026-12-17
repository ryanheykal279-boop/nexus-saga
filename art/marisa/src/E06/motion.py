"""Validation clips only, in rest-oriented axes. Marisa faces -Y."""
import bpy
from mathutils import Matrix,Vector,Euler
from math import radians,cos,sin,pi
RIG='MARISA_001 • E06'
BODY='Marisa • continuous anatomy'
SIDES=[('L',1),('R',-1)]
CHAINS=[('Arm','Hand','Elbow'),('Leg','Foot','Knee')]
LABELS='Smile Laugh Surprised Curious Thinking Wink_L Wink_R Determined Annoyed Sad Blink_L Blink_R Jaw_Open Mouth_Open Mouth_Frown'.split()
def reset(r):
    if r.animation_data:r.animation_data.action=None
    for pb in r.pose.bones:pb.matrix_basis=Matrix.Identity(4)
    for k in r.keys():
        if k in LABELS or k.startswith(('Look_','IK_')):r[k]=0.
    r.update_tag()
    bpy.context.scene.frame_set(1)


def update(r):
    r.update_tag()
    bpy.context.view_layer.update()

def rotate(pb,angles):
    M=pb.bone.matrix_local.to_3x3()
    A=Euler(tuple(map(radians,angles)),'XYZ').to_matrix()
    pb.rotation_euler=(M.inverted()@A@M).to_euler('XYZ')

def move(pb,v):
    pb.location=pb.bone.matrix_local.to_3x3().inverted()@Vector(v)

def set_pose(r,d):
    for n,v in d.items():
        if n in r.keys():r[n]=float(v)
        elif n.startswith('@'):move(r.pose.bones[n[1:]],v)
        elif n=='Curl':
            for s,k in SIDES:
                for j in ('Index','Middle','Ring','Little','Thumb'):
                    pb=r.pose.bones[j+'_'+s]
                    a=(-.72,-.694*k,0) if j!='Thumb' else (.47,-.87*k,0)
                    M=pb.bone.matrix_local.to_3x3()
                    pb.rotation_euler=(M.inverted()@Matrix.Rotation(radians(v),3,a)@M).to_euler()
        else:rotate(r.pose.bones[n],v)
    update(r)

def ik(poles=0,blend=1.,offset=1.):
    d={}
    for s,k in SIDES:
        d['IK_Arm_'+s]=d['IK_Leg_'+s]=blend
        d['@IK_Hand_'+s]=(offset*.09*k,-.19*offset,.13*offset)
        d['@IK_Foot_'+s]=(.015*k*offset,-.02*offset,.025*offset)
        d['@Pole_Elbow_'+s]=(.074*k*poles,0,0)
        d['@Pole_Knee_'+s]=(.048*k*poles,0,0)
    d['TabardFront']=(-12*offset*blend,0,0)
    return d

STATIC={
    'Neutral':{},**{n:{n:1.} for n in LABELS},
    'Look_left':{'Look_X':1},'Look_right':{'Look_X':-1},'Look_up':{'Look_Z':1},'Look_down':{'Look_Z':-1},
    'Gaze_UL':{'Look_X':1,'Look_Z':1},'Gaze_DR':{'Look_X':-1,'Look_Z':-1},
    'Gaze_UR':{'Look_X':-1,'Look_Z':1},'Gaze_DL':{'Look_X':1,'Look_Z':-1},
    'Gaze_blink':{'Look_X':1,'Look_Z':1,'Blink_R':.5,'Blink_L':.5},
    'IK_rest':ik(0,1.,0.),'IK_reach':ik(),'IK_pole':ik(1),'IK_mix':ik(0,.5),'Digits':{'Curl':18},
    'Asymmetric':{'Spine':(0,3,4),'Chest':(0,1,6),'Head':(0,-8,-9),'UpperArm_L':(-16,-10,0),'LowerArm_L':(-47,0,0),'UpperArm_R':(5,5,0),'Smile':.56},
    'Dodge':{'Spine':(9,-9,-10),'Chest':(6,-7,-7),'Head':(-4,6,18),'UpperLeg_L':(-19,-26,0),'LowerLeg_L':(31,0,0),'UpperLeg_R':(-13,12,0),'LowerLeg_R':(23,0,0),'Foot_L':(-12,0,0),'Foot_R':(-10,0,0),'UpperArm_L':(-35,-23,0),'UpperArm_R':(26,50,0),'LowerArm_L':(-48,0,0),'TabardFront':(-18,0,0),'Determined':.85},
    'Knockback':{'Root':(-24,0,0),'Spine':(-6,0,0),'Head':(-7,0,0),'UpperArm_L':(-51,-28,0),'UpperArm_R':(-48,33,0),'LowerArm_L':(-22,0,0),'UpperLeg_R':(-27,0,0),'LowerLeg_R':(37,0,0),'TabardFront':(-23,0,0),'Surprised':1},
    'Shoulder':{'Clavicle_L':(0,-11,0),'UpperArm_L':(-20,-71,0),'Clavicle_R':(0,9,0),'UpperArm_R':(12,53,0),'LowerArm_L':(-23,0,0)},
    'Elbow':{'UpperArm_R':(-21,29,0),'UpperArm_L':(-17,-21,0),'LowerArm_R':(-130,0,0),'LowerArm_L':(-104,0,0),'Curl':16},
    'Leg_extreme':{'UpperLeg_L':(-58,-8,0),'LowerLeg_L':(105,0,0),'Foot_L':(-36,0,0),'Toe_L':(-14,0,0),'TabardFront':(-59,0,0),'UpperArm_L':(0,-12,0)},
    'Thigh':{'UpperLeg_R':(-65,5,0),'LowerLeg_R':(71,0,0),'TabardFront':(-65,0,0),'UpperArm_R':(-12,16,0)},
    'Close':{'Clavicle_R':(0,6,0),'UpperArm_R':(-9,-4,0),'LowerArm_R':(-33,0,0),'Clavicle_L':(0,-6,0),'UpperArm_L':(-9,4,0),'LowerArm_L':(-34,0,0)},
    'Twist':{'Spine':(0,0,-13),'Chest':(0,0,-16),'Neck':(0,0,12),'Head':(0,0,22),'UpperArm_L':(-25,-21,0),'UpperArm_R':(6,18,0),'LowerArm_L':(-28,0,0)},
    'Combo':{'Spine':(4,0,-9),'Chest':(1,0,-13),'Head':(5,0,21),'UpperArm_R':(-12,55,0),'LowerArm_R':(-85,0,0),'UpperArm_L':(-57,-28,0),'LowerArm_L':(-18,0,0),'UpperLeg_R':(-46,5,0),'LowerLeg_R':(74,0,0),'Foot_R':(-20,0,0),'TabardFront':(-42,0,0),'Wink_R':.8,'Smile':.2,'Jaw_Open':.34,'Curl':11},
}

def apply(name):
    r=bpy.data.objects[RIG]
    if '/' in name:
        clip,i=name.split('/')
        a=bpy.data.actions['E06_'+clip]
        if not r.animation_data or r.animation_data.action!=a:
            reset(r)
            r.animation_data_create().action=a
        bpy.context.scene.frame_set(int(i))
    else:
        reset(r)
        set_pose(r,STATIC[name])
    return r
# Number of intervals at 20 fps. The last key is the end sample.
CLIPS={'Idle':40,'Walk':20,'Run':20,'Attack':20,'SkillCast1':30,'Hit':16,'Fall':30}
CYCLIC={'Idle','Walk','Run'}
POSES={'idle_neutral':'Neutral','idle_asymmetrical':'Asymmetric','walk_contact':'Walk/1','run':'Run/4',
       'attack':'Attack/11','skill_cast':'SkillCast1/19','dodge':'Dodge','hit_reaction':'Hit/5',
       'knockback':'Knockback','death_fall':'Fall/31','shoulder_rotation':'Shoulder','elbow_max':'Elbow',
       'hip_knee_ankle':'Leg_extreme','thigh_tabard':'Thigh','arms_close':'Close','torso_head':'Twist',
       'expression_extreme':'Combo','ik_reach':'IK_reach','ik_pole':'IK_pole','finger_curl':'Digits'}
def blend(a,b,t):
    d={}
    for k in a.keys()|b.keys():
        if isinstance(a.get(k,b.get(k)),tuple):
            d[k]=tuple(x*(1-t)+y*t for x,y in zip(a.get(k,(0,0,0)),b.get(k,(0,0,0))))
        else:d[k]=a.get(k,0)*(1-t)+b.get(k,0)*t
    return d

def interpolate(points,t):
    for (m,d),(n,e) in zip(points,points[1:]):
        if t<=n:
            v=(t-m)/(n-m)
            return blend(d,e,v*v*(3-2*v))
    return points[-1][1]

def secondary(f):
    return {'HairFront':(-2*f,0,0),'HairBack':(2*f,0,0),'Horn_L':(0,-1.3*f,0),'Horn_R':(0,1.3*f,0),
            'Bell_L':(0,-7*f,0),'Bell_R':(0,7*f,0),'HairSide_L':(0,-2.2*f,0),'HairSide_R':(0,2.2*f,0)}
def stride(t,run):
    phase=2*pi*t
    c=cos(phase)
    pose={'Chest':(7 if run else 3,0,-c*(8 if run else 6)),'Spine':(5 if run else 1,0,-c*3),
          'Head':(-6 if run else -3,0,6*c),'Curl':11 if run else 4,'Determined':.65 if run else 0,
          'Smile':0 if run else .26,**secondary(.58-.39*cos(phase*2))}
    for s,k in SIDES:
        # Swing and support differ. Right lead is exactly half a cycle later.
        u=(t+(0 if k==1 else .5))%1
        keys=([(0,(-31,20,11)),(.15,(-17,33,-16)),(.35,(15,21,-32)),(.50,(25,49,-37)),
              (.63,(3,80,-30)),(.8,(-38,68,-17)),(1,(-31,20,11))] if run else
              [(0,(-21,5,14)),(.13,(-10,14,-4)),(.36,(11,6,-17)),(.5,(18,14,-20)),
              (.68,(-2,46,-20)),(.83,(-23,37,-13)),(1,(-21,5,14))])
        a,b,f=interpolate([(i,{'k':v}) for i,v in keys],u)['k']
        pose.update({'UpperLeg_'+s:(a,0,0),'LowerLeg_'+s:(b,0,0),'Foot_'+s:(f,0,0),
                     'Toe_'+s:(-min(10,max(0,a+b+f)),0,0),
                     'UpperArm_'+s:((34 if run else 22)*k*c+(4 if run else -1),-k*(11 if run else 6),0),
                     'LowerArm_'+s:(-66+14*k*c if run else -20+10*k*c,0,0)})
    a,b=(pose['UpperLeg_'+s][0] for s in 'LR')
    pose['TabardFront']=(min(a,b,0)-3,0,0)
    pose['TabardBack']=(max(a,b,0)+3,0,0)
    return pose
READY={'UpperArm_L':(-9,-11,0),'UpperArm_R':(4,12,0),'LowerArm_L':(-24,0,0),'LowerArm_R':(-32,0,0),
       'UpperLeg_L':(-9,-5,0),'LowerLeg_L':(17,0,0),'Foot_L':(-8,0,0),'TabardFront':(-10,0,0),
       'UpperLeg_R':(-6,6,0),'LowerLeg_R':(11,0,0),'Foot_R':(-5,0,0),'Curl':7}
WIND={**READY,'Spine':(0,0,-8),'Chest':(4,0,-12),'Head':(-4,0,14),'UpperArm_R':(25,29,0),
      'LowerArm_R':(-85,0,0),'UpperArm_L':(-35,-22,0),'Determined':.86,'Curl':16}
STRIKE={**READY,'Spine':(4,0,11),'Chest':(7,0,14),'Head':(-8,0,-20),'UpperArm_R':(-75,10,-6),
        'LowerArm_R':(-9,0,0),'UpperArm_L':(21,-29,0),'LowerArm_L':(-37,0,0),'Determined':1,
        'UpperLeg_L':(-24,-6,0),'LowerLeg_L':(35,0,0),'Foot_L':(-11,0,0),'TabardFront':(-25,0,0),'Curl':17}
CHARGE={**READY,'Spine':(4,0,6),'Chest':(6,0,8),'Head':(0,0,-11),'UpperArm_L':(-19,-15,0),
        'UpperArm_R':(-15,11,0),'LowerArm_L':(-77,0,0),'LowerArm_R':(-64,0,0),'Thinking':.78,'Curl':9}
CAST={**READY,'Spine':(-4,0,-9),'Chest':(-4,0,-9),'Head':(-5,0,14),'UpperArm_L':(-68,-42,0),
      'UpperArm_R':(-9,60,0),'LowerArm_L':(-34,0,0),'LowerArm_R':(-23,0,0),'Clavicle_L':(0,-6,0),
      'Hand_L':(14,0,0),'Smile':.88,'Jaw_Open':.25,'Look_Z':.7,'Look_X':.42,'Curl':0}
HIT={**READY,'Spine':(-9,0,8),'Chest':(-12,0,7),'Head':(-11,0,-9),'UpperArm_L':(16,-27,0),
     'UpperArm_R':(-32,19,0),'LowerArm_R':(-71,0,0),'Blink_L':1,'Blink_R':1,'Mouth_Open':.82}
DROP={**READY,'Root':(-34,0,0),'Spine':(-8,0,0),'Head':(-5,0,0),'UpperArm_L':(-43,-28,0),
      'UpperArm_R':(-49,30,0),'UpperLeg_L':(-24,-5,0),'LowerLeg_L':(44,0,0),'TabardFront':(-25,0,0),'Surprised':.8}
REST={'Root':(-89,0,0),'UpperArm_L':(-4,-21,0),'UpperArm_R':(-8,34,0),'LowerArm_L':(-6,0,0),
      'LowerArm_R':(-16,0,0),'Head':(0,0,21),'UpperLeg_L':(-13,-4,0),'LowerLeg_L':(17,0,0),
      'UpperLeg_R':(-4,5,0),'LowerLeg_R':(6,0,0),'TabardFront':(-14,0,0),'Blink_L':1,'Blink_R':1,'Mouth_Frown':.33}
BEATS={
    'Attack':[(0,READY),(6,WIND),(10,STRIKE),(13,{**STRIKE,'LowerArm_R':(-20,0,0)}),(20,READY)],
    'SkillCast1':[(0,READY),(9,CHARGE),(18,CAST),(22,{**CAST,'LowerArm_L':(-20,0,0)}),(30,READY)],
    'Hit':[(0,READY),(4,HIT),(10,CHARGE),(16,READY)],
    'Fall':[(0,READY),(6,HIT),(14,DROP),(23,{**REST,'Root':(-92,0,0),'UpperArm_L':(-18,-26,0)}),
            (26,{**REST,'Root':(-84,0,0)}),(30,REST)]}
def sample(clip,i):
    t=i/CLIPS[clip]
    if clip=='Idle':
        f=.5-.5*cos(t*2*pi)
        blink=max(0.,1-abs(i-27)/2)
        return {'Chest':(-2*f,0,2*f),'Head':(0,2*f,-5*f),'UpperArm_R':(-3*f,2*f,0),
                'LowerArm_L':(-9*f,0,0),'Smile':.28*f,'Blink_L':blink,'Blink_R':blink,**secondary(f)}
    if clip in ('Walk','Run'):return stride(t,clip=='Run')
    return {**interpolate(BEATS[clip],i),**secondary(sin(t*pi)**2)}

def ground(r,clip,t):
    dg=bpy.context.evaluated_depsgraph_get()
    objects=(o for o in bpy.context.scene.objects if o.type=='MESH' and (clip=='Fall' or o.name.startswith('Sole')))
    low=10.
    import numpy as np
    for o in objects:
        ev=o.evaluated_get(dg)
        a=np.empty(3*len(ev.data.vertices),np.float32)
        ev.data.vertices.foreach_get('co',a)
        z=a.reshape(-1,3)@np.asarray(ev.matrix_world)[2,:3]+ev.matrix_world[2][3]
        low=min(low,z.min())
    lift=.032*max(0.,-cos(4*pi*t+.5))**2 if clip=='Run' else 0.
    move(r.pose.bones['Root'],(0,0,float(lift-low)))

def add_clips(r):
    for clip,num in CLIPS.items():
        curves={}
        for i in range(num+1):
            reset(r)
            set_pose(r,sample(clip,i))
            ground(r,clip,i/num)
            for pb in r.pose.bones:
                if not pb.bone.use_deform:continue
                for attr in (['location','rotation_euler'] if pb.name=='Root' else ['rotation_euler']):
                    for j,v in enumerate(getattr(pb,attr)):
                        curves.setdefault((pb.path_from_id(attr),j,pb.name),[]).append(v)
            for k in LABELS+['Look_X','Look_Z']:
                curves.setdefault(('["'+k+'"]',0,'Face'),[]).append(r[k])
        a=bpy.data.actions.new('E06_'+clip)
        a.use_fake_user=True
        a.use_frame_range=True
        a.frame_start=1
        a.frame_end=num+1
        a.use_cyclic=clip in CYCLIC
        for (path,j,group),values in curves.items():
            if group.startswith(('Eye_','Jaw')):continue
            f=a.fcurves.new(path,index=j,action_group=group)
            f.keyframe_points.add(num+1)
            for frame,(p,value) in enumerate(zip(f.keyframe_points,values),1):
                p.co=(frame,value)
                p.interpolation='LINEAR'
            f.update()
        print(a.name,len(a.fcurves),a.frame_range[:],flush=True)
