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
graph=bpy.context.evaluated_depsgraph_get()
from collections import Counter
counts=Counter()
for ob in bpy.context.scene.objects:
    if ob.type not in ('MESH','CURVE'): continue
    ob=ob.evaluated_get(graph)
    data=ob.to_mesh()
    data.calc_loop_triangles()
    counts[ob.name.split('.')[0]]+=len(data.loop_triangles)
print(counts, 'tris', sum(counts.values()), 'materials',len(bpy.data.materials))
