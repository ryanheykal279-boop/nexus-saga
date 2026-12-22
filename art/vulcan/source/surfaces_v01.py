"""Render materials. Creates four original repeatable tiling maps in Blender."""
import bpy, numpy as np, sys
from pathlib import Path
from math import pi
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
import forge as f
D=bpy.data
scene=bpy.context.scene
assert Path(D.filepath).name=='VULCAN_V01_C02.blend'
dest=f.ROOT/'checkpoints/VULCAN_V01_C03.blend'
if dest.exists(): raise FileExistsError(dest)
target=f.ROOT/'textures'
target.mkdir(exist_ok=True)
size=512
rng=np.random.default_rng(401)
y,x=np.mgrid[:size,:size]/size
def field(nx,ny):
    a=rng.standard_normal((ny,nx))
    u=x*nx
    v=y*ny
    i=u.astype(int)
    j=v.astype(int)
    u-=i
    v-=j
    u=u*u*(3-2*u)
    v=v*v*(3-2*v)
    return ((1-u)*a[j,i]+u*a[j,(i+1)%nx])*(1-v)+((1-u)*a[(j+1)%ny,i]+u*a[(j+1)%ny,(i+1)%nx])*v

def tile(key,tone):
    name='Wrath_'+key+'.png'
    path=target/name
    v=np.clip(tone,.19,1)
    if not path.exists():
        # Use Blender's color transform on save. Reopen the exact PNG bytes for packing.
        t=D.images.new('Tile • '+key,size,size,alpha=False,float_buffer=True)
        rgba=np.ones((size,size,4),np.float32)
        rgba[:,:,:3]=v[:,:,None]
        t.pixels.foreach_set(rgba.ravel())
        t.filepath_raw=str(path)
        t.file_format='PNG'
        t.save()
        D.images.remove(t)
    img=D.images.load(str(path))
    img.pack()
    img.filepath='//../textures/'+name
    return img

noise=rng.standard_normal((size,size))
cloud=.45*field(5,5)+.25*field(14,14)+.18*field(30,30)+.12*field(64,64)
fault=field(8,8)+.21*field(32,32)+.034*field(96,96)
weft=np.sin((x*95+y*25)*2*pi)*np.cos((y*95-x*25)*2*pi)
yarn=np.sin((x*13+y*133)*2*pi)
grain=np.sin(2*pi*(x*68+y*11+field(6,5)*.15))
images={
'glass':tile('Vesicular_glass',.8+.15*cloud+.045*noise-.15*np.exp(-(fault/.05)**2)+.035*np.sign(fault)),
'ash':tile('Ash_twill',.855+.076*cloud+.065*noise+.11*weft+.04*yarn),
'silver':tile('Silver_filament',.855+.066*field(124,6)+.034*grain+.023*noise),
'skin':tile('Cinder_skin',.87+.061*cloud+.025*noise)}
# Tri-planar box projection stored on the mesh for GLB and Blender. This is a
# repeating detail UV, not a unique bake atlas. Keep the same texel scale in metres.
for o in bpy.context.scene.objects:
    if o.type!='MESH':continue
    me=o.data
    coords=np.empty(len(me.vertices)*3,np.float32)
    me.vertices.foreach_get('co',coords)
    coords=coords.reshape(-1,3)
    ids=np.empty(len(me.loops),np.int32)
    me.loops.foreach_get('vertex_index',ids)
    N=np.empty(len(me.polygons)*3,np.float32)
    me.polygons.foreach_get('normal',N)
    N=N.reshape(-1,3)
    cnt=np.empty(len(me.polygons),np.int32)
    me.polygons.foreach_get('loop_total',cnt)
    face_axis=np.repeat(np.abs(N).argmax(axis=1),cnt)
    points=coords[ids]
    uv=np.empty((len(ids),2),np.float32)
    uv[:,0]=np.where(face_axis==0,points[:,1],points[:,0])
    uv[:,1]=np.where(face_axis==2,points[:,1],points[:,2])
    uv/=.125 if 'hair' in [c.name for c in o.users_collection] else .1875
    layer=me.uv_layers.new(name='Grain')
    layer.data.foreach_set('uv',uv.ravel())
    me.update()

for m in D.materials:
    key=m.name.split(' • ')[1]
    bs=m.node_tree.nodes.get('Principled BSDF')
    if key in ['iris','ember','lava','gold','core','white']:
        # Retain independent eye values and the shared magma group.
        m.cycles.emission_sampling='NONE'
        if key in ['ember','lava','gold','core','iris']:
            col=f.linear({'ember':'ff3c0b','lava':'ff5608','gold':'ff9c22','core':'ffdf8a','iris':'ff4e12'}[key])
            bs.inputs['Emission Color'].default_value=col
        continue
    if key=='ink':continue
    if key=='eye':
        bs.inputs['Base Color'].default_value=f.linear('90808c')
        continue
    if key.startswith('cloth'):family='ash'
    elif key.startswith('skin'):family='skin'
    elif key.startswith('hair'):family='silver'
    else:family='glass'
    nt=m.node_tree
    rgb=tuple(bs.inputs['Base Color'].default_value)
    if family=='silver':
        rgb=tuple(v*.83 for v in rgb[:3])+(1,)
        bs.inputs['Roughness'].default_value=.55
    if family=='glass':
        bs.inputs['Specular IOR Level'].default_value=.29
        bs.inputs['Roughness'].default_value+=.058
    m.diffuse_color=rgb
    bs.location=(220,310)
    nt.nodes.get('Material Output').location=(615,300)
    tex=nt.nodes.new('ShaderNodeTexImage')
    tex.name='V01 • Microstructure'
    tex.location=(-680,310)
    tex.image=images[family]
    mult=nt.nodes.new('ShaderNodeMixRGB')
    mult.location=(-250,310)
    mult.label='Pigment × surface'
    mult.blend_type='MULTIPLY'
    mult.inputs[0].default_value=1
    mult.inputs[1].default_value=rgb
    nt.links.new(tex.outputs[0],mult.inputs[2])
    nt.links.new(mult.outputs[0],bs.inputs['Base Color'])
    if family in ('glass','ash'):
        bump=nt.nodes.new('ShaderNodeBump')
        bump.location=(-245,-10)
        bump.inputs['Distance'].default_value=.00018
        bump.inputs['Strength'].default_value=.22 if family=='glass' else .31
        nt.links.new(tex.outputs[0],bump.inputs['Height'])
        nt.links.new(bump.outputs[0],bs.inputs['Normal'])
for o in scene.objects:
    if o.type=='LIGHT':
        if o.name in ('Copper outline','Cool outline'):
            o.data.energy*=.64
            o.data.size=2.15
        if o.name=='Iris fill':o.data.energy=107
scene.world.node_tree.nodes['Background'].inputs[1].default_value=.38
scene.cycles.max_bounces=3
scene.cycles.samples=48
scene.cycles.adaptive_threshold=.022
scene.cycles.adaptive_min_samples=8
scene.cycles.sample_clamp_indirect=1.25
scene['Checkpoint']='C03 • shaders, heat controls, packed microstructure'
scene['Material control']='V01 • Magma intensity  /  HEAT. Default 1, eyes independent.'
scene['Scale']='The top flyaway is at 1.883 m. Model faces -Y, up +Z.'
scene.render.filepath='//../review/'
bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,relative_remap=False)
