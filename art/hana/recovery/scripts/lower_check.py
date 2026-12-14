import bpy,bmesh,sys
sys.path.insert(0,'/workspace/nexus-saga/art/hana/src')
import lower
bpy.ops.wm.read_factory_settings(use_empty=True)
lower.build(True)
for ob in bpy.context.scene.objects:
 if 'trouser •' in ob.name:
    bm=bmesh.new()
    bm.from_mesh(ob.data)
    print('boundary sample:', [tuple(e.verts[0].co) for e in bm.edges if e.is_boundary and 29< e.verts[0].co.z < 100])
    print('degenerate',sum(f.calc_area() < 0.00001 for f in bm.faces))
    print('non manifold',sum(not e.is_manifold and not e.is_boundary for e in bm.edges))
print('TRI',sum(sum(len(p.vertices)-2 for p in ob.data.polygons) for ob in bpy.context.scene.objects))
