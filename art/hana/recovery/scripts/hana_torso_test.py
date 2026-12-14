import bpy
from mathutils import Vector
import sys
sys.path.insert(0,'/workspace/nexus-saga/art/hana/src')
import torso
try:
    import lower,arms
except Exception as ex:
    print(ex)
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
s.render.engine='CYCLES'
s.cycles.samples=4
s.cycles.use_denoising=False
s.cycles.max_bounces=0
s.view_settings.view_transform='Standard'
s.world=bpy.data.worlds.new('white')
s.world.color=(.88,.86,.82)
s.render.resolution_x=1220
s.render.resolution_y=706
s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG'
s.render.filepath='/tmp/hana_torso.png'
s.render.use_persistent_data=True
for i in range(2):
    start=set(s.objects)
    torso.build(i)
    print('torso',i,len(s.objects))
    bpy.context.view_layer.update()
    deps=bpy.context.evaluated_depsgraph_get()
    total=0
    for ob in set(s.objects)-start:
        evaluated=ob.evaluated_get(deps)
        if evaluated.type in ('MESH','CURVE'):
            m=evaluated.to_mesh()
            m.calc_loop_triangles()
            total+=len(m.loop_triangles)
            evaluated.to_mesh_clear()
    print('triangles',i,total)
    for mod in [lower,arms]:
        try:
            mod.build(i)
        except Exception as ex:
            print('missing',ex)
    for ob in set(s.objects)-start:
        ob.location.x+=(i-.5)*75
bpy.ops.object.camera_add(location=(0,-310,101),rotation=(1.570796,0,0))
cam=bpy.context.object
cam.data.type='ORTHO'
cam.data.ortho_scale=167
s.camera=cam
bpy.ops.render.render(write_still=True)
