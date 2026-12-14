import bpy,sys
sys.path.insert(0,'/workspace/nexus-saga/art/hana/src')
import lower
bpy.ops.wm.read_factory_settings(use_empty=True)
lower.build(False)
print("TRIANGLES",sum(sum(len(p.vertices)-2 for p in o.data.polygons) for o in bpy.context.scene.objects))
scene=bpy.context.scene
cam=bpy.data.cameras.new('Test')
cam.type='ORTHO'
camera=bpy.data.objects.new('Camera',cam)
scene.collection.objects.link(camera)
scene.camera=camera
scene.render.engine='CYCLES'
scene.cycles.samples=3
scene.cycles.use_denoising=False
scene.render.resolution_percentage=100
world=bpy.data.worlds.new('sky')
scene.world=world
world.color=(0.7,0.67,0.6)
scene.view_settings.view_transform='Standard'
def shot(name, pos, focus, scale, w, h):
    camera.location=pos
    camera.rotation_euler=(lower.Vector(focus)-camera.location).to_track_quat('-Z','Y').to_euler()
    cam.ortho_scale=scale
    cam.clip_end=500
    scene.render.resolution_x=w
    scene.render.resolution_y=h
    scene.render.filepath='/tmp/lower_'+name+'.png'
    bpy.ops.render.render(write_still=True)
shot('front',(0,-210,54),(0,0,50),110,520,960)
shot('side',(210,-30,54),(0,0,50),110,420,960)
shot('boot',(90,-160,51),(13,-5,14),34,720,740)
