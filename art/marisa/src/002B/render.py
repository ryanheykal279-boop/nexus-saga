"""Separate Blender process. No save or overwriting. Names describe the wearer's visible side."""
from pathlib import Path
import bpy,sys,hashlib
images={'face_front':'Face','face_three_quarter':'Face34','face_three_quarter_left':'Face34Left',
        'face_profile':'Profile','face_profile_right':'ProfileRight','clay':'Face34',
        'front':'Front','profile_left':'Left','profile_right':'Right',
        'three_quarter_left':'ThreeQuarterLeft','three_quarter_right':'ThreeQuarter',
        'silhouette':'Front','wireframe':'Face'}
dest,*only=sys.argv[sys.argv.index('--')+1:]
dest=Path(dest).resolve()
assert dest.is_relative_to(Path(__file__).resolve().parents[2])
dest.mkdir(parents=True,exist_ok=True)
S=bpy.context.scene
assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()=='13847a83a01948e4b04c8ba6b882a0a5e11bed9488512fab36b85ec671129952'
S.render.threads_mode='FIXED';S.render.threads=4
S.render.image_settings.color_mode='RGB'
body=bpy.data.objects['Marisa • continuous anatomy']
def flat(label,rgb):
    m=bpy.data.materials.new(label)
    m.use_nodes=True
    tree=m.node_tree
    e=tree.nodes.new('ShaderNodeEmission');e.inputs[0].default_value=(*rgb,1.)
    tree.links.new(e.outputs[0],tree.nodes.get('Material Output').inputs[0])
    return m
def edge_preview():
    # Render true mesh edges, without the diagonal of each triangulated quad.
    data=bpy.data.curves.new('Review edges','CURVE')
    data.dimensions='3D';data.bevel_depth=.00018;data.bevel_resolution=0
    data.materials.append(flat('Edge ink',(.033,.009,.056)))
    curves=bpy.data.objects.new('Edge overlay',data);S.collection.objects.link(curves)
    for edge in body.data.edges:
        a,b=[body.data.vertices[i].co for i in edge.vertices]
        if min(a.z,b.z)<1.30:continue
        spl=data.splines.new('POLY');spl.points.add(1)
        spl.points[0].co=(*a,1.);spl.points[1].co=(*b,1.)
    return curves
for v,name in images.items():
    if only and v not in only:continue
    out=dest/(v+'.png')
    assert not out.exists(),out
    camera=bpy.data.objects[name]
    S.camera=camera
    face=camera.data.ortho_scale<.4
    S.render.resolution_y=1120 if face else 1512
    S.render.resolution_x=1120 if face else 864
    diagnostic=v in ('clay','wireframe')
    for coll in bpy.data.collections:
        if coll.name[:2] in ('03','04'):coll.hide_render=diagnostic
    S.view_layers[0].material_override=body.data.materials[0] if diagnostic else None
    S.world.color=(.080,.067,.11)
    S.cycles.samples=96 if face else 64
    if v=='silhouette':
        S.view_layers[0].material_override=flat('Silhouette',(.004,.002,.008))
        S.world.color=(1,1,1);S.cycles.samples=12
    if v=='wireframe':
        S.view_layers[0].material_override=None
        body.data.materials[1]=body.data.materials[0]
        edge_preview();S.cycles.samples=24
    S.render.filepath=str(out)
    assert 'FINISHED' in bpy.ops.render.render(write_still=True)
    print('DONE',v,name,S.cycles.samples,flush=True)
