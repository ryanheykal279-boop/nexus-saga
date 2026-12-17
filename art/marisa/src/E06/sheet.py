"""Blender contact sheet for the E06 test renders. Never saved to the model."""
from pathlib import Path
import bpy,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from review import tiles,FACES,POSES,CLIPS
kind=sys.argv[-3]
folder,out=map(lambda s:Path(s).resolve(),sys.argv[-2:])
assert not out.exists()
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
s.render.engine='CYCLES'
s.cycles.samples=4
s.cycles.max_bounces=0
s.cycles.use_denoising=False
s.render.dither_intensity=0
W,H={'clip':(1820,2630),'face':(2020,1012),'poses':(1750,2090)}[kind]
s.render.resolution_x=W
s.render.resolution_y=H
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
c.data.ortho_scale=max(W,H)*.001
def tile(key,x,y,width,height):
    bpy.ops.mesh.primitive_plane_add(size=2,location=((x+width/2-W/2)*.001,(H/2-y-height/2)*.001,0))
    ob=bpy.context.object
    ob.scale=(width*.0005,height*.0005,1)
    material=colour(folder/(key+'.png'))
    if kind=='poses':
        next(n for n in material.node_tree.nodes if n.type=='TEX_IMAGE').interpolation='Linear'
    ob.data.materials.append(material)
title={'clip':'Tujuh klip ujian','poses':'Ujian deformasi','face':'Pandangan dan ekspresi'}[kind]
label('MARISA    /    '+title,32,62,43,light)
label('NEXUS SAGA     /     E06',W-32,59,27,gold,'RIGHT')
if kind=='clip':
    for i,(key,pose,angle) in enumerate(tiles()):
        row,col=divmod(i,6)
        x,y=204+265*col,108+354*row
        clip,f=pose.split('/')
        if not col:
            label('0'+str(row+1),32,y+109,23,lilac)
            label(clip,32,y+150,30,light)
            label(f'{CLIPS[clip]/20:.1f} s',32,y+185,23,gold)
        tile(key,x,y,254,312)
        label('F'+f.zfill(2),x+127,y+336,20,lilac,'CENTER')
elif kind=='face':
    for i,key in enumerate(FACES):
        x,y=32+494*(i%4),102+429*(i//4)
        tile(key,x,y,474,362)
        label(['Neutral','Thinking','Determined','Kelipan separuh','Kiri Marisa','Kanan Marisa','Atas','Bawah'][i],x,y+399,28,gold)
else:
    names=['Neutral','Asimetri','Langkah','Larian','Serangan','Kuasa','Elak','Reaksi','Tolakan','Jatuh','Bahu','Siku','Kaki','Paha dan tabard','Lengan rapat','Putaran','Gabungan','Sasaran IK','Pole IK','Jari']
    for i,key in enumerate(POSES):
        x,y=32+339*(i%5),102+482*(i//5)
        if key=='death_fall':tile(key,x,y+102,320,200)
        else:tile(key,x,y,320,417)
        label(str(i+1).zfill(2),x,y+450,20,lilac)
        label(names[i],x+41,y+450,27,gold)
label('NEOFRAME STUDIO     /     MARISA_001',32,H-25,20,lilac)
label('BLENDER 4.3.2      /      CYCLES     +     20 FPS',W-32,H-25,20,lilac,'RIGHT')
s.render.image_settings.file_format='PNG'
s.render.image_settings.color_mode='RGB'
s.render.filepath=str(out)
bpy.ops.render.render(write_still=True)
