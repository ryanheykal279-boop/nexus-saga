"""Static reproducible tests only. Axis-angle inputs in rig space at rest, degrees."""
import bpy
from math import radians
from mathutils import Matrix
from rig import BODY,RIG
from face import LABELS
POSES={name:({}, {name:1.}) for name in LABELS}
POSES.update({
    'Neutral':({},{}),
    'Shoulders':({'Clavicle_L':('Y',-7),'UpperArm_L':('Y',-29),'Clavicle_R':('Y',-4),'UpperArm_R':('Y',7)},{}),
    'Reverse':({'Clavicle_R':('Y',7),'UpperArm_R':('Y',29),'Clavicle_L':('Y',4),'UpperArm_L':('Y',-7)},{}),
    'Elbow':({'LowerArm_R':('X',-65),'LowerArm_L':('X',-38)},{}),
    'Wrist':({'Hand_R':('X',-22),'Hand_L':('X',18)},{}),
    'Knee':({'UpperLeg_R':('X',-23),'LowerLeg_R':('X',54),'TabardFront':('X',-18)},{}),
    'Ankle':({'Foot_L':('X',14),'Toe_L':('X',-10),'Foot_R':('X',-12)},{}),
    'Head':({'Neck':('Z',7),'Head':('Z',16)},{}),
    'Hair':({'HairFront':('X',-3),'HairBack':('X',3),'HairSide_L':('Y',-4),'HairSide_R':('Y',4),
             'Horn_L':('Y',-2),'Horn_R':('Y',2),'Bell_L':('Y',-11),'Bell_R':('Y',11)},{}),
    'Tabards':({'TabardFront':('X',-9),'TabardBack':('X',8)},{}),
    'JawBone':({'Jaw':('X',3)},{}),
    'GazeReverse':({'Eye_L':('Z',-.4),'Eye_R':('Z',-.4)},{}),
    'SmileJaw':({},{'Smile':1.,'Jaw_Open':.65}),
    'BlinkGaze':({'Eye_L':('Z',.4),'Eye_R':('Z',.4)},{'Blink_L':1.,'Blink_R':1.}),
    'BlinkGazeReverse':({'Eye_L':('Z',-.4),'Eye_R':('Z',-.4)},{'Blink_L':1.,'Blink_R':1.}),
    'KneeLeft':({'UpperLeg_L':('X',-23),'LowerLeg_L':('X',54),'TabardFront':('X',-18)},{}),
    'Torso':({'Spine':('Z',5),'Chest':('Z',5)},{}),
    'Gaze':({'Eye_L':('Z',.4),'Eye_R':('Z',.4)},{}),
    'HalfBlink':({},{'Blink_L':.5,'Blink_R':.5}),
    'BothBlink':({},{'Blink_L':1.,'Blink_R':1.}),
    'Blend':({},{'Smile':.7,'Jaw_Open':.55,'Blink_R':1.}),
    'Combined':({'Neck':('Z',5),'Head':('Z',12),'UpperArm_R':('Y',28),'LowerArm_R':('X',-48),
                 'Hand_R':('X',-11),'LowerArm_L':('X',-18),'UpperLeg_R':('X',-18),'LowerLeg_R':('X',41),
                 'Foot_R':('X',-8),'TabardFront':('X',-13)}, {'Wink_L':.85,'Smile':.15})})
def apply(name):
    rig=bpy.data.objects[RIG]
    bones,sliders=POSES[name]
    for pb in rig.pose.bones:
        pb.matrix_basis=Matrix.Identity(4)
    for key,(axis,deg) in bones.items():
        pb=rig.pose.bones[key]
        local=pb.bone.matrix_local.to_3x3().inverted()@Matrix.Rotation(radians(deg),3,axis)@pb.bone.matrix_local.to_3x3()
        pb.rotation_euler=local.to_euler()
    for k in LABELS:rig[k]=float(sliders.get(k,0.))
    rig.update_tag()
    bpy.context.view_layer.update()
    vals={k.name:round(k.value,4) for k in bpy.data.objects[BODY].data.shape_keys.key_blocks[1:] if k.value}
    assert vals==sliders,(name,vals,sliders)
    return rig
