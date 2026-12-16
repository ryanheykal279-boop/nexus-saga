"""Reopen existing scene with --disable-autoexec, render to a fresh directory."""
from pathlib import Path
import bpy,sys
root,px,samples,*views=sys.argv[sys.argv.index('--')+1:]
d=Path(root).resolve()
d.mkdir(parents=True,exist_ok=True)
scale=int(px)
S=bpy.context.scene
S.cycles.samples=int(samples)
S.render.threads_mode='FIXED'
S.render.threads=4
for v in views:
    name={'Silhouette':'Front','Wire':'ThreeQuarter','Clay':'Face34'}.get(v,v)
    for coll in bpy.data.collections:
        if coll.name[:2] in ['03','04']:
            coll.hide_render=v in ['Clay','Wire']
    S.camera=bpy.data.objects[name]
    S.render.resolution_y=scale
    S.render.resolution_x=scale if name in ['Face','Face34','Profile'] else round(scale*4/7)
    S.view_layers[0].material_override=None
    S.world.color=(.080,.067,.11)
    if v=='Wire':
        wire=bpy.data.materials.new('Technical preview')
        wire.use_nodes=True
        tree=wire.node_tree
        edge=tree.nodes.new('ShaderNodeWireframe')
        edge.use_pixel_size=True
        edge.inputs['Size'].default_value=.38
        mix=tree.nodes.new('ShaderNodeMixRGB')
        mix.inputs[1].default_value=(.82,.78,.86,1)
        mix.inputs[2].default_value=(.04,.016,.058,1)
        e=tree.nodes.new('ShaderNodeEmission')
        tree.links.new(edge.outputs[0],mix.inputs[0])
        tree.links.new(mix.outputs[0],e.inputs[0])
        tree.links.new(e.outputs[0],tree.nodes.get('Material Output').inputs[0])
        S.view_layers[0].material_override=wire
    if v=='Silhouette':
        black=bpy.data.materials.new('Matte')
        black.use_nodes=True
        tree=black.node_tree
        node=tree.nodes.new('ShaderNodeEmission');node.inputs[0].default_value=(.004,.002,.008,1)
        tree.links.new(node.outputs[0],tree.nodes.get('Material Output').inputs[0])
        S.view_layers[0].material_override=black
        S.world.color=(1,1,1)
    out=d/(v+'.png')
    assert not out.exists(),out
    S.render.filepath=str(out)
    assert 'FINISHED' in bpy.ops.render.render(write_still=True)
    print('DONE',v,flush=True)
