import bpy, sys
from mathutils import Vector
from math import pi
sys.path.insert(0,'/workspace/nexus-saga/art/hana/src')
import torso, lower, arms
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
s.render.engine='CYCLES'
s.cycles.samples=2
s.cycles.use_denoising=False
s.cycles.max_bounces=0
s.view_settings.view_transform='Standard'
s.world=bpy.data.worlds.new('white')
s.world.color=(.88,.86,.82)
s.render.resolution_x=1340
s.render.resolution_y=970
s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG'
s.render.filepath='/tmp/hana_torso_check.png'
for row in range(2):
    start=set(s.objects)
    torso.build(row)
    pass
    if '--witharms' in sys.argv:
        arms.build(row)
    group=list(set(s.objects)-start)
    for i,angle in enumerate([0,1.12,3.1415,-.83]):
        pivot=bpy.data.objects.new('Pivot',None)
        s.collection.objects.link(pivot)
        for obj in group:
            copy=obj if i==3 else obj.copy()
            if i!=3:
                s.collection.objects.link(copy)
            copy.parent=pivot
        pivot.location=((i-1.5)*69,0,(.5-row)*108)
        pivot.rotation_euler.z=angle
bpy.ops.object.camera_add(location=(0,-310,101),rotation=(1.570796,0,0))
cam=bpy.context.object
cam.data.type='ORTHO'
cam.data.ortho_scale=302
s.camera=cam
bpy.ops.render.render(write_still=True)
