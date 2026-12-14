import sys, bpy, bmesh
sys.path.insert(0,'/workspace/nexus-saga/art/hana/src')
from arms import *
from bpy import context as ctx
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
hand(1,False)
sleeve(1,False)
hand(-1,True)
sleeve(-1,True)
scene=ctx.scene
scene.render.engine='CYCLES'
scene.cycles.samples=3
scene.cycles.use_denoising=False
scene.render.resolution_x=960
scene.render.resolution_y=960
scene.render.resolution_percentage=100
scene.view_settings.view_transform='Standard'
scene.world=bpy.data.worlds.new('World')
scene.world.color=(.55,.55,.55)
meshobjects=list(scene.objects)
for obj in meshobjects:
    if obj.name.startswith(('Glove.L','Bare hand','Glove.R')):
        bm=bmesh.new()
        bm.from_mesh(obj.data)
        print(obj.name,len([e for e in bm.edges if not e.is_manifold]),len([e for e in bm.edges if not e.is_contiguous]),bm.calc_volume(signed=True))
        bm.free()
total=0
for ob in meshobjects:
    mesh=ob.evaluated_get(ctx.evaluated_depsgraph_get()).to_mesh()
    total+=len(mesh.loop_triangles)
print('Total triangulation',total)
cam=bpy.data.cameras.new('Cam')
o=bpy.data.objects.new('Cam',cam)
scene.collection.objects.link(o)
scene.camera=o
cam.type='ORTHO'
for left in [True,False]:
    for ob in meshobjects:
        if ob.bound_box[0] and ob.type in ['MESH','CURVE']:
            pass
    for i in ['full','hand','side']:
        s=1 if left else -1
        x,z,dx,scale={'full':(25,108,0,71),'hand':(38,85,0,27),'side':(38,85,120,27)}[i]
        scene.render.resolution_x=640
        scene.render.resolution_y=960
        o.location=Vector(((x+dx)*s,-110,z))
        o.rotation_euler=(Vector((x*s,0,z))-o.location).to_track_quat('-Z','Y').to_euler()
        cam.ortho_scale=scale
        scene.render.filepath='/tmp/armtest-%s-%s.png'%(int(left),i)
        bpy.ops.render.render(write_still=True)
