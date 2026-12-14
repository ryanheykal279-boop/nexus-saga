import bpy, math, os, sys
from mathutils import Vector
sys.path.insert(0, "/workspace/nexus-saga/art/hana/src")
bpy.ops.wm.read_factory_settings(use_empty=True)
import face
face.build()
if os.environ.get("HAIR"):
    import hair
    hair.build()
scene=bpy.context.scene
scene.render.engine='CYCLES'
scene.cycles.samples=4
scene.cycles.use_denoising=False
scene.render.resolution_x=600
scene.render.resolution_y=670
scene.render.resolution_percentage=100
scene.world=bpy.data.worlds.new('world')
scene.world.color=(0.71,0.71,0.71)
scene.view_settings.view_transform="Standard"
bpy.ops.object.camera_add()
cam=bpy.context.object
cam.data.type="ORTHO"
cam.data.ortho_scale=29
scene.camera=cam
for ang in [0,45,90]:
    az=math.radians(ang)
    cam.location=(100*math.sin(az),-100*math.cos(az),157)
    cam.rotation_euler=(Vector((0,0,157))-cam.location).to_track_quat('-Z','Y').to_euler()
    scene.render.filepath="/tmp/face-%d.png" % ang
    bpy.ops.render.render(write_still=True)
