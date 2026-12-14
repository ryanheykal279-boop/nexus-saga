import sys
sys.path.insert(0,'/workspace/nexus-saga/art/hana/src')
import bpy, math
import kit, face, hair
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
hair.build()
print('hair triangle count', sum(sum(len(p.vertices)-2 for p in ob.data.polygons) for ob in scene.objects))
face.build()
scene.render.engine='CYCLES'
scene.cycles.samples = 3
scene.cycles.use_denoising = False
scene.view_settings.view_transform='Standard'
world = bpy.data.worlds.new('Studio')
world.use_nodes = True
world.node_tree.nodes['Background'].inputs['Color'].default_value = (.7,.7,.7,1)
scene.world=world
d=bpy.data.cameras.new('cam')
d.type='ORTHO'
d.ortho_scale=36
cam=bpy.data.objects.new('cam',d)
scene.collection.objects.link(cam)
scene.camera=cam
scene.render.resolution_x=680
scene.render.resolution_y=640
scene.render.resolution_percentage=100
for view,rot in enumerate([0, 1.57, -0.9, 3.14, 0.62]):
    cam.location = (100*math.sin(rot),-100*math.cos(rot),156.7)
    cam.rotation_euler = (Vector((0,0,156.7))-cam.location).to_track_quat('-Z','Y').to_euler()
    scene.render.filepath=f'/tmp/hr{view}.png'
    bpy.ops.render.render(write_still=True)
