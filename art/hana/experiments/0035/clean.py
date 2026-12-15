"""Strip wire remnants without moving a single rendered triangle."""
import bpy,bmesh
from pathlib import Path
p=Path(bpy.data.filepath)
assert p.parent.name in ('mechanic','masked') and bpy.context.scene.get('LOD')==p.stem
bpy.context.preferences.filepaths.save_version=0
for o in bpy.context.scene.objects:
    if o.type!='MESH':continue
    m=o.data
    wires=[e for e in m.edges if e.is_loose]
    # Preserve keyed topology and all triangles.
    if not wires:continue
    assert not m.shape_keys
    bm=bmesh.new()
    bm.from_mesh(m)
    bmesh.ops.delete(bm,geom=[e for e in bm.edges if e.is_wire],context='EDGES')
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_edges],context='VERTS')
    bm.to_mesh(m)
    bm.free()
    m.update()
bpy.data.orphans_purge(do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=str(p),compress=True)
