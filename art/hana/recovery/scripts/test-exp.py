exec(open('/tmp/test_face.py').read().split('for ang in')[0])
cam.location=(0,-100,154.6)
cam.rotation_euler=(Vector((0,0,154.6))-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.ortho_scale=20
keys = bpy.data.objects["Hana • expression contours"].data.shape_keys.key_blocks
for key in keys[1:]:
    key.value=1
    scene.render.filepath="/tmp/exph-%s.png" % key.name
    bpy.ops.render.render(write_still=True)
    key.value=0
