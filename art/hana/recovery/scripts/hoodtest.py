import sys,bpy
sys.path.insert(0, '/workspace/nexus-saga/art/hana/src')
import hood
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.render.engine="CYCLES"
scene.cycles.samples=3
scene.cycles.use_denoising=False
scene.render.resolution_x=scene.render.resolution_y=502
scene.render.resolution_percentage=100
scene.view_settings.view_transform='Standard'
bpy.ops.object.camera_add()
cam=bpy.context.active_object
scene.camera=cam
cam.data.type='ORTHO'
cam.data.ortho_scale=37
scene.world=bpy.data.worlds.new('BG')
scene.world.color=(0.8,0.8,0.8)
hood.build()
for i,(x,y,z) in enumerate([(0,-100,156),(68,-60,156),(99,0,156),(35,95,160),(40,-90,190)]):
    cam.location=(x,y,z)
    cam.rotation_euler=(Vector((0,0,155.5))-cam.location).to_track_quat('-Z','Y').to_euler()
    scene.render.filepath=f'/tmp/hood{i}.png'
    bpy.ops.render.render(write_still=True)
