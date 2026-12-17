"""Blender contact sheet of the 16 isolated Cycles expression proofs. Never saved to the model."""
from pathlib import Path
import bpy,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from face import LABELS
folder,out=map(lambda s:Path(s).resolve(),sys.argv[-2:])
assert not out.exists()
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
s.render.engine='CYCLES'
s.cycles.samples=4
s.cycles.max_bounces=0
s.cycles.use_denoising=False
s.render.dither_intensity=0
s.render.resolution_x=W=1720
s.render.resolution_y=H=1712
s.render.resolution_percentage=100
s.view_settings.view_transform='Standard'
s.world=bpy.data.worlds.new('Night')
s.world.color=(.019,.011,.038)
def colour(value):
    m=bpy.data.materials.new('proof')
    m.use_nodes=True
    m.cycles.emission_sampling='NONE'
    t=m.node_tree
    e=t.nodes.new('ShaderNodeEmission')
    if isinstance(value,Path):
        tex=t.nodes.new('ShaderNodeTexImage')
        tex.image=bpy.data.images.load(str(value))
        tex.interpolation='Closest'
        t.links.new(tex.outputs[0],e.inputs[0])
    else:e.inputs[0].default_value=(*value,1.)
    t.links.new(e.outputs[0],t.nodes.get('Material Output').inputs[0])
    return m
light=colour((.96,.89,1.))
gold=colour((1.,.62,.27))
lilac=colour((.69,.50,.9))
def label(txt,x,y,sz,m,align='LEFT'):
    bpy.ops.object.text_add(location=((x-W/2)*.001,(H/2-y)*.001,0))
    o=bpy.context.object
    o.data.body=txt
    o.data.size=sz*.001
    o.data.align_x=align
    o.data.materials.append(m)
bpy.ops.object.camera_add(location=(0,0,3))
c=s.camera=bpy.context.object
c.data.type='ORTHO'
c.data.ortho_scale=W*.001
label('MARISA   /   THE TRICKSTER JESTER',26,56,37,light)
label('E05    +    FACIAL KEYS     /     01 - 16',W-26,54,24,gold,'RIGHT')
for i,key in enumerate(['Neutral']+LABELS):
    x,y=26+420*(i%4),86+396*(i//4)
    bpy.ops.mesh.primitive_plane_add(size=2,location=((x+204-W/2)*.001,(H/2-y-171)*.001,0))
    ob=bpy.context.object
    ob.scale=(.204,.171,1)
    ob.data.materials.append(colour(folder/(key+'.png')))
    label(str(i+1).zfill(2),x+4,y+374,19,gold)
    label(key,x+41,y+374,26,light)
label('NEOFRAME STUDIO     /     NEXUS SAGA',26,H-15,17,lilac)
label('MARISA_001      /      BLENDER 4.3.2     +     CYCLES',W-26,H-15,17,lilac,'RIGHT')
s.render.image_settings.file_format='PNG'
s.render.image_settings.color_mode='RGB'
s.render.filepath=str(out)
bpy.ops.render.render(write_still=True)
