"""Common geometry and shader library. Authoring dimensions follow the master plate."""
import bpy, math
from mathutils import Vector
from math import sin, cos, pi, atan2, sqrt, radians
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
SCALE = .0025
COL = None
MATS = {}
# sRGB, roughness, metal, radiance. Color is applied under the mineral/cloth grain.
SURFACES = {
    'skin':('948094',.59,0,0),'skin_light':('af9cac',.53,0,0),'skin_dark':('68566c',.61,.06,0),
    'obsidian':('403647',.39,.32,0),'basalt':('53485a',.44,.23,0),'onyx':('271f2d',.43,.27,0),
    'edge':('827487',.32,.42,0),'steel':('62586e',.32,.55,0),'ink':('160f20',.64,.04,0),
    'cloth':('393040',.8,0,0),'cloth_light':('554757',.74,0,0),
    'cloth_mid':('473c4e',.78,0,0),'cloth_dark':('241e2a',.82,0,0),
    'hair':('91839e',.48,.16,0),'hair_light':('b1a2bc',.46,.12,0),
    'hair_dark':('6b5c76',.47,.16,0),'hair_shade':('473c54',.52,.18,0),
    'hair_glint':('e0d0ee',.4,.08,0),
    'eye':('c6afaf',.34,0,0),'iris':('ee4713',.31,.05,.87),
    'white':('fff5e9',.24,0,2.4),'ember':('fb360c',.54,0,1.75),
    'lava':('ff5710',.42,0,5.5),'gold':('ffaa37',.4,0,10),
    'core':('ffe08e',.38,0,18),'scoria':('4c3743',.5,.12,0)
}
def linear(hexcode):
    def c(n):
        v=int(n,16)/255
        return v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4
    return tuple(c(hexcode[i:i+2]) for i in (0,2,4))+(1,)

def init():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene
    s.name='V01  |  VULCAN    •    WRATH'
    s.unit_settings.system='METRIC'
    MATS.clear()
    collection('Vulcan')
    for key in SURFACES:
        MATS[key]=surface(key)
    s.render.engine='CYCLES'
    s.cycles.samples=5
    s.cycles.use_denoising=False
    s.cycles.max_bounces=3
    s.cycles.diffuse_bounces=1
    s.cycles.glossy_bounces=1
    s.cycles.sample_clamp_indirect=2
    s.render.image_settings.file_format='PNG'
    s.render.image_settings.color_mode='RGB'
    s.render.resolution_percentage=100
    s.view_settings.view_transform='AgX'
    s.view_settings.look='AgX - Medium High Contrast'
    s.world=bpy.data.worlds.new('Ash | studio')
    s.world.use_nodes=True
    s.world.node_tree.nodes['Background'].inputs[0].default_value=(.47,.4,.58,1)
    s.world.node_tree.nodes['Background'].inputs[1].default_value=.45

def collection(name):
    global COL
    COL=bpy.data.collections.get(name)
    if not COL:
        COL=bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(COL)
    return COL

def surface(key):
    mat=bpy.data.materials.new('V01 • '+key)
    mat.use_nodes=True
    rgb,rough,metal,fire=SURFACES[key]
    color=linear(rgb)
    mat.diffuse_color=color
    mat.roughness=rough
    mat.metallic=metal
    n=mat.node_tree.nodes
    bs=n.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=color
    bs.inputs['Roughness'].default_value=rough
    bs.inputs['Metallic'].default_value=metal
    bs.inputs['Specular IOR Level'].default_value=.28 if key.startswith('cloth') or key.startswith('skin') else .39
    if fire:
        bs.inputs['Emission Color'].default_value=color
        bs.inputs['Emission Strength'].default_value=fire
        if key in ['ember','lava','gold','core']:
            wire_heat(mat,bs,fire)
    return mat

def wire_heat(mat,bs,fire):
    title='V01 • Magma intensity'
    tree=bpy.data.node_groups.get(title)
    if not tree:
        tree=bpy.data.node_groups.new(title,'ShaderNodeTree')
        tree.interface.new_socket(name='Power', in_out='OUTPUT',socket_type='NodeSocketFloat')
        out=tree.nodes.new('NodeGroupOutput')
        dial=tree.nodes.new('ShaderNodeValue')
        dial.name='HEAT'
        dial.label='Global heat  •  1.0 default'
        dial.width=215
        dial.location=(-275,0)
        dial.outputs[0].default_value=1.
        tree.links.new(dial.outputs[0],out.inputs[0])
    nt=mat.node_tree
    group=nt.nodes.new('ShaderNodeGroup')
    group.node_tree=tree
    group.location=(-760,-425)
    group.width=210
    mult=nt.nodes.new('ShaderNodeMath')
    mult.operation='MULTIPLY'
    mult.label='Local intensity'
    mult.location=(-475,-420)
    mult.inputs[1].default_value=fire
    nt.links.new(group.outputs[0],mult.inputs[0])
    nt.links.new(mult.outputs[0],bs.inputs['Emission Strength'])

def mesh(name, verts, faces, mat, smooth=False):
    data=bpy.data.meshes.new(name)
    data.from_pydata([tuple(p) for p in verts],[],faces)
    if isinstance(mat,str):
        data.materials.append(MATS[mat])
    else:
        assert len(mat)==len(faces),(name,len(mat),len(faces))
        keys=list(dict.fromkeys(mat))
        mapping={k:i for i,k in enumerate(keys)}
        for k in keys: data.materials.append(MATS[k])
        data.polygons.foreach_set("material_index",np.asarray([mapping[m] for m in mat],dtype=np.int32))
    if smooth: data.polygons.foreach_set("use_smooth",np.ones(len(faces),dtype=np.bool_))
    data.update()
    ob=bpy.data.objects.new(name,data)
    COL.objects.link(ob)
    return ob

def tube(name, points, radii, mat, n=6, smooth=True):
    p=[Vector(pt) for pt in points]
    if isinstance(radii,(float,int)): radii=[radii]*len(p)
    assert len(p)==len(radii),name
    verts=[]; faces=[]
    for i,pt in enumerate(p):
        t=(p[min(len(p)-1,i+1)]-p[max(0,i-1)]).normalized()
        if not i: u=t.orthogonal().normalized()
        v=t.cross(u).normalized()
        u=v.cross(t).normalized()
        r=max(.004,radii[i])
        for j in range(n):
            a=j*math.tau/n
            verts.append(pt+r*(u*cos(a)+v*sin(a)))
            if i:
                k=(i-1)*n+j; l=(i-1)*n+(j+1)%n
                faces.append((k,l,l+n,k+n))
    faces += [tuple(reversed(range(n))),tuple(range(len(verts)-n,len(verts)))]
    return mesh(name,verts,faces,mat,smooth)

def finish():
    # Convert authored coordinates to metres, including any local transformations.
    from mathutils import Matrix
    for o in bpy.context.scene.objects:
        if o.type=='MESH':
            o.data.transform(Matrix.Scale(SCALE,4))
            o.location*=SCALE
            o.data.update()
    bpy.context.view_layer.update()

def aim(o,at):
    o.rotation_euler=(Vector(at)*SCALE-o.location).to_track_quat('-Z','Y').to_euler()

def rig_studio():
    s=bpy.context.scene
    c=collection('Studio  |  review only')
    def light(name,pos,power,size,rgb):
        data=bpy.data.lights.new(name,'AREA')
        data.energy=power
        data.color=rgb
        data.shape='DISK'
        data.size=size
        ob=bpy.data.objects.new(name,data)
        c.objects.link(ob)
        ob.location=pos
        aim(ob,(0,0,460))
    light('Pearl softbox',(-2.9,-3.6,4.7),310,3,(1.,.88,.85))
    light('Iris fill',(3,-3,2.3),150,3,(.72,.75,1.))
    light('Cool outline',(-1.7,1.6,2.8),238,1.4,(.77,.8,1))
    light('Copper outline',(2.8,1.8,2.9),312,1.65,(1.,.63,.5))
    cam=bpy.data.cameras.new('Plate lens')
    o=bpy.data.objects.new('Review',cam)
    c.objects.link(o)
    s.camera=o
    cam.type='ORTHO'
    # Bright neutral camera rays independent of fill light.
    nw=s.world.node_tree
    bg=nw.nodes['Background']
    mix=nw.nodes.new('ShaderNodeMixShader')
    mix.location=(250,0)
    path=nw.nodes.new('ShaderNodeLightPath')
    path.location=(-250,450)
    flat=nw.nodes.new('ShaderNodeBackground')
    flat.location=(-100,-165)
    flat.inputs[0].default_value=(.69,.62,.64,1)
    nw.nodes['World Output'].location=(500,0)
    nw.links.new(path.outputs['Is Camera Ray'],mix.inputs[0])
    nw.links.new(bg.outputs[0],mix.inputs[1])
    nw.links.new(flat.outputs[0],mix.inputs[2])
    nw.links.new(mix.outputs[0],nw.nodes['World Output'].inputs['Surface'])

def frame(x=0,y=0,z=380,span=820,az=0,elev=0,w=640,h=900):
    s=bpy.context.scene
    o=s.camera
    a,b=radians(az),radians(elev)
    o.location=Vector((x,y,z))*SCALE+Vector((sin(a)*cos(b),-cos(a)*cos(b),sin(b)))*6
    aim(o,(x,y,z))
    o.data.ortho_scale=span*SCALE
    s.render.resolution_x=int(w)
    s.render.resolution_y=int(h)

def render(path,samples):
    s=bpy.context.scene
    s.render.filepath=str(path)
    s.cycles.samples=samples
    bpy.ops.render.render(write_still=True)
