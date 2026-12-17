"""Orthographic silhouette measurements independent of lighting and material colour."""
import bpy,sys,json
from pathlib import Path
import numpy as np

folder=Path(sys.argv[-1])
folder.mkdir()
s=bpy.context.scene
m=bpy.data.materials.new('Mask in memory only')
m.use_nodes=True
nodes=m.node_tree.nodes
light=nodes.new('ShaderNodeEmission')
light.inputs[0].default_value=(0,0,0,1)
m.node_tree.links.new(light.outputs[0],nodes.get('Material Output').inputs[0])
s.view_layers[0].material_override=m
s.world.color=(1,1,1)
s.cycles.samples=8
s.render.image_settings.file_format='PNG'
for camera in ('Front','ThreeQuarter','ThreeQuarterLeft','Left','Right','Back'):
    c=s.camera=bpy.data.objects[camera]
    assert abs(c.data.ortho_scale-1.96)<1e-5 and abs(c.location.z-.866)<1e-5
    s.render.filepath=str(folder/(camera+'.png'))
    assert 'FINISHED' in bpy.ops.render.render(write_still=True)
