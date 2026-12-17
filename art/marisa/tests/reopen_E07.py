"""Independent Blender GLB readback. Never saves to the Blender source."""
import bpy, sys
from pathlib import Path
path=Path(sys.argv[-1])
assert path.suffix=='.glb'
bpy.ops.wm.read_factory_settings(use_empty=True)
assert bpy.ops.import_scene.gltf(disable_bone_shape=True,filepath=str(path.absolute()))=={'FINISHED'}
objects=list(bpy.context.scene.objects)
meshes=[o for o in objects if o.type=='MESH']
rig,=[o for o in objects if o.type=='ARMATURE']
assert len(rig.data.bones)==53 and len(meshes)==236
shapes=sum(len(o.data.shape_keys.key_blocks)-1 for o in meshes if o.data.shape_keys)
assert shapes==119 and len(bpy.data.materials)==28
assert all(o.find_armature()==rig for o in meshes)
assert not bpy.data.images and not bpy.data.libraries
names={track.name for track in rig.animation_data.nla_tracks}
print('Blender readback:',len(meshes),len(rig.data.bones),shapes,len(bpy.data.materials),sorted(names))
assert len(names)==7
