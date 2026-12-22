"""Finish C03, preserve original source checkpoints, save a self-contained model."""
import bpy,sys,bmesh
from pathlib import Path
from math import sin,cos,pi
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
import forge as f
from plates import set_plate
D=bpy.data
s=bpy.context.scene
assert Path(D.filepath).name=='VULCAN_V01_C03.blend'
dst=Path(sys.argv[sys.argv.index('--')+1]).resolve()
if dst.exists(): raise FileExistsError(dst)
U=f.SCALE
# The throat in the recovered study had parallel seams. Seat them on the
# curved neck and let fine offshoots taper away before the base of the jaw.
f.MATS.update({m.name.split(' • ')[1]:m for m in D.materials})
anatomy=next(o for o in D.collections['torso'].objects if o.name.startswith('01 '))
shell=BVHTree.FromPolygons([v.co/U for v in anatomy.data.vertices],[p.vertices[:] for p in anatomy.data.polygons])
def fit(a,z):
    d=Vector((sin(a),-cos(a),0))
    q=shell.ray_cast(Vector((0,2,z))+d*58,-d)[0]
    return q+d*.095
f.collection('torso')
for o in list(D.collections['torso'].objects):
    if 'Throat' not in o.name:continue
    # A sheared fracture running over two planes on either side.
    vv=o.data.vertices
    sign=1 if vv[6].co.x>0 else -1
    a=(.66 if abs(vv[6].co.x/U)<14 else 1.14 if abs(vv[6].co.x/U)<18 else 1.61)
    pts=[fit(sign*(a+da),z) for z,da in [(634,-.1),(643,.08),(650,-.12),(656,.07),(667,.13),(674,.23)]]
    for i,p in enumerate(pts):
        ring=[vv[i*5+k] for k in range(5)]
        center=sum((v.co/U for v in ring),Vector())/5
        for v in ring: v.co=(p+(v.co/U-center)*.74)*U
    o.data.update()
    for branch in [[(650,-.12),(649,-.31),(644,-.46),(643,-.53)],[(656,.07),(658,.23),(657,.35),(663,.42)]]:
        q=f.tube('Throat • spall',[fit(sign*(a+da),z) for z,da in branch],[.19,.13,.088,.008],'ember',4)
        for v in q.data.vertices:v.co*=U
        layer=q.data.uv_layers.new(name='Grain')
        for loop in q.data.loops:
            a0=q.data.vertices[loop.vertex_index].co
            layer.data[loop.index].uv=(a0.x/.2,a0.z/.2)
        q.data.update()
# Correct inward winding on consistently wound closed islands only. Do not
# cap the hair glints, garment layers, eye overlays or emissive inlays.
flips=0
for ob in list(s.objects):
    if ob.type!='MESH': continue
    bm=bmesh.new()
    bm.from_mesh(ob.data)
    todo=set(bm.faces)
    reverse=[]
    while todo:
        part=[];work=[todo.pop()];closed=True
        while work:
            p=work.pop()
            part.append(p)
            for e in p.edges:
                if not e.is_manifold: closed=False
                for q in e.link_faces:
                    if q in todo:
                        todo.remove(q)
                        work.append(q)
        if closed:
            pivot=part[0].verts[0].co.copy()
            vol=sum(p.calc_area()*p.normal.dot(p.calc_center_median()-pivot) for p in part)
            if vol<0:
                reverse+=part
                flips+=1
    if reverse:
        bmesh.ops.reverse_faces(bm,faces=reverse)
        bm.to_mesh(ob.data)
        ob.data.update()
    bm.free()
print("Closed islands reoriented",flips)
# Warm neutral display base confined to the study collection.
c=next(c for c in D.collections if c.name.startswith('Studio'))
def prop(name,pts,fs,col):
    me=D.meshes.new(name)
    me.from_pydata(pts,[],fs)
    mat=D.materials.new(name)
    mat.use_nodes=True
    mat.diffuse_color=col
    bs=mat.node_tree.nodes['Principled BSDF']
    bs.inputs['Base Color'].default_value=col
    bs.inputs['Roughness'].default_value=.86
    me.materials.append(mat)
    o=D.objects.new(name,me)
    c.objects.link(o)
    o.hide_select=True
    return o
p=[(-100,-100,-.018),(100,-100,-.018),(100,100,-.018),(-100,100,-.018)]
plane=prop('Studio • sweep',p,[(0,1,2,3)],(.56,.48,.49,1))
bs=plane.data.materials[0].node_tree.nodes['Principled BSDF']
bs.inputs['Emission Color'].default_value=(.52,.435,.45,1)
bs.inputs['Emission Strength'].default_value=.36
n=128
vs=[];fs=[]
for j,(radius,z) in enumerate([(.61,-.0179),(.61,-.008),(.604,-.00015)]):
    for i in range(n):
        t=2*pi*i/n
        vs.append((cos(t)*radius,sin(t)*radius,z))
        if j:
            a=(j-1)*n+i;b=(j-1)*n+(i+1)%n
            fs.append((a,b,b+n,a+n))
fs.extend([tuple(reversed(range(n))),tuple(range(2*n,3*n))])
disc=prop('Studio • turntable',vs,fs,(.295,.255,.28,1))
# Make the light board neutral and retain the cool silver key. Use the same
# lighting at all azimuths. Keep the noncharacter studio out of the viewport.
for o in c.objects:
    if o.type!='CAMERA':o.hide_set(True)
    if o.type=='CAMERA':o.hide_set(True)
for o in s.objects:o.select_set(False)
# Camera-ray gradient does not modify the light reaching the sculpt.
nw=s.world.node_tree
flat=next(n for n in nw.nodes if n.type=='BACKGROUND' and n.name!='Background')
flat.location=(-100,-420)
coords=nw.nodes.new('ShaderNodeTexCoord');coords.location=(-1050,-420)
distance=nw.nodes.new('ShaderNodeVectorMath');distance.operation='DISTANCE';distance.location=(-790,-420)
distance.inputs[1].default_value=(.46,.63,0)
nw.links.new(coords.outputs['Window'],distance.inputs[0])
ramp=nw.nodes.new('ShaderNodeValToRGB');ramp.location=(-530,-420)
ramp.color_ramp.elements[0].color=(.91,.835,.825,1)
ramp.color_ramp.elements[1].color=(.41,.35,.39,1)
ramp.color_ramp.elements[1].position=.91
nw.links.new(distance.outputs['Value'],ramp.inputs[0])
nw.links.new(ramp.outputs[0],flat.inputs[0])
# Subtle optical glow applied to highlights only, never exported as mesh.
s.use_nodes=True
nt=s.node_tree
nt.nodes.clear()
src=nt.nodes.new('CompositorNodeRLayers')
src.location=(-650,100)
glow=nt.nodes.new('CompositorNodeGlare')
glow.location=(-350,100)
glow.glare_type='FOG_GLOW'
glow.quality='HIGH'
glow.size=7
glow.threshold=1.26
glow.mix=-.54
output=nt.nodes.new('CompositorNodeComposite')
output.location=(90,100)
nt.links.new(src.outputs['Image'],glow.inputs[0])
nt.links.new(glow.outputs[0],output.inputs[0])
s.render.image_settings.color_mode='RGB'
s.render.image_settings.color_depth='8'
s.render.image_settings.compression=60
s.render.filepath='//../review/'
s['Checkpoint']='V01 • Founder review | static sculpt'
s['Review']='F12 • three-quarter study. Hero faces -Y, Z up. All texture sources packed.'
s['Oriented disconnected islands']=flips
set_plate('three_quarter')
for screen in D.screens:
    for area in screen.areas:
        if area.type!='VIEW_3D':continue
        v=area.spaces.active
        v.region_3d.view_distance=3.24
        v.region_3d.view_location=(0,0,.945)
        v.region_3d.view_rotation=s.camera.rotation_euler.to_quaternion()
        v.region_3d.view_perspective='ORTHO'
        v.overlay.show_overlays=False
        v.shading.color_type='MATERIAL'
        v.shading.show_cavity=True
        v.shading.cavity_type='WORLD'
        v.shading.light='STUDIO'
bpy.ops.wm.save_as_mainfile(filepath=str(dst),compress=True,relative_remap=False)
