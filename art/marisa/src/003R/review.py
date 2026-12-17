"""Headless Cycles inspection. Overrides exist only for the lifetime of this process."""
import bpy,sys
from pathlib import Path
dest, percent, samples, *views=sys.argv[sys.argv.index('--')+1:]
dest=Path(dest)
dest.mkdir(exist_ok=True,parents=True)
s=bpy.context.scene
s.render.threads_mode='FIXED'
s.render.threads=4
s.render.image_settings.file_format='PNG'
s.render.image_settings.color_mode='RGB'
s.render.resolution_percentage=int(percent)
s.render.film_transparent=False
s.cycles.samples=int(samples)
s.cycles.use_adaptive_sampling=True
s.cycles.adaptive_threshold=.04
s.cycles.seed=37
cams={'front':'Front','three_quarter_right':'ThreeQuarter','three_quarter_left':'ThreeQuarterLeft',
      'side_right':'Right','side_left':'Left','back':'Back','face_hair_hat':'Face','costume_detail':'Front',
      'clay':'ThreeQuarter','silhouette':'Front','wireframe':'ThreeQuarterLeft',
      'no_hat':'Face34','hair_back':'Back','face_side':'Left','shoes':'ThreeQuarter','collar':'ThreeQuarterLeft'}
details={'face_hair_hat':(1440,1224,1.536,.552),'hair_back':(1440,1224,1.536,.552),
         'no_hat':(1200,1100,1.50,.423),'face_side':(1200,1100,1.53,.48),
         'costume_detail':(1200,1410,.997,.825),'shoes':(1240,640,.065,.58),
         'collar':(1200,800,1.194,.57)}
def technical(view):
    m=bpy.data.materials.new('Review '+view)
    m.diffuse_color=(.71,.65,.77,1)
    if view=='clay':
        return m
    m.use_nodes=True
    tree=m.node_tree
    e=tree.nodes.new('ShaderNodeEmission')
    e.inputs[0].default_value=(.004,.002,.008,1)
    if view=='wireframe':
        w=tree.nodes.new('ShaderNodeWireframe')
        w.use_pixel_size=True
        w.inputs['Size'].default_value=.52
        mix=tree.nodes.new('ShaderNodeMixRGB')
        mix.inputs[1].default_value=(.82,.79,.9,1)
        mix.inputs[2].default_value=(.032,.01,.068,1)
        tree.links.new(w.outputs[0],mix.inputs[0])
        tree.links.new(mix.outputs[0],e.inputs[0])
    tree.links.new(e.outputs[0],tree.nodes.get('Material Output').inputs[0])
    return m

for view in views or list(cams)[:11]:
    s.cycles.samples=min(12,int(samples)) if view in ('wireframe','silhouette') else int(samples)
    path=dest/(view+'.png')
    assert not path.exists()
    c=s.camera=bpy.data.objects[cams[view]]
    x,y,z,scale=details.get(view,(1080,1800,.866,1.96) if view=='wireframe' else (864,1440,.866,1.96))
    c.location.z=z
    c.data.ortho_scale=scale
    s.render.resolution_x=x
    s.render.resolution_y=y
    s.render.filepath=str(path)
    bpy.data.collections['11 • Hat / hide for loose hair'].hide_render=view=='no_hat'
    for coll in bpy.data.collections:
        if coll.name[:2] in ['03','04']:
            coll.hide_render=view in ('clay','wireframe')
    s.world.color=(1,1,1) if view=='silhouette' else (.128,.109,.165)
    s.view_layers[0].material_override=technical(view) if view in ('silhouette','wireframe','clay') else None
    assert 'FINISHED' in bpy.ops.render.render(write_still=True)
    print('DONE',view,flush=True)
