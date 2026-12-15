"""Blender 4.3.2. Mutate only a working copy. Budget evaluated triangles by feature."""
import bpy,bmesh,json,sys,hashlib,math
from pathlib import Path
from collections import Counter

ROOT=Path(__file__).resolve().parent
src=Path(bpy.data.filepath)
hero=src.stem.split('_')[0]
assert src.resolve()==ROOT.parent/'0034'/f'{hero}_0034.blend'
audit=json.loads(src.with_suffix('.json').read_text())
assert hashlib.sha256(src.read_bytes()).hexdigest()==audit['sha256']
tiers=['showcase','high','medium','low']
level=tiers.index(sys.argv[-1])
limit=[80000,35000,20000,10000][level]
folder=ROOT/hero
folder.mkdir(exist_ok=True)
dest=folder/(tiers[level]+'.blend')
assert not dest.exists()
scene=bpy.context.scene
def step(*values):return values[level]
def drop(o):
    bpy.data.objects.remove(o,do_unlink=True)

def resample_flyaways(o):
    # The master packs five-sided sweeps with paired pentagonal caps.
    # Retain full loops at the flyaway tips and sample four sides around each
    # centreline instead of collapsing arbitrary edges across thin strands.
    m=o.data
    caps=[f for f in m.polygons if len(f.vertices)==5]
    assert len(caps)%2==0 and caps
    pts,faces,slots=[],[],[]
    for j,(a,b) in enumerate(zip(caps[::2],caps[1::2])):
        if j not in (0,1,3,6,8,15,16,17) and j%step(3,10,20,30):continue
        start=min(a.vertices)
        rings=(min(b.vertices)-start)//5
        steps=step(13,9,7,6)
        base=len(pts)
        for i in range(steps+1):
            r=start+5*round(rings*i/steps)
            pts.extend(m.vertices[r+k].co.copy() for k in (0,1,3,4))
            if i:
                for k in range(4):
                    s=base+4*(i-1)
                    x,y=s+k,s+(k+1)%4
                    faces.append((x,y,y+4,x+4))
                    slots.append(a.material_index)
    mesh=bpy.data.meshes.new('Tapered flyaways')
    mesh.from_pydata(pts,[],faces)
    for mat in m.materials:mesh.materials.append(mat)
    for f,slot in zip(mesh.polygons,slots):
        f.material_index=slot
        f.use_smooth=True
    o.data=mesh

def keep(o):
    n=o.name.lower()
    if 'origin_mesh' in o:return False
    if 'saddle stitches' in n or 'loose yarn' in n:return False
    if level>=1 and any(s in n for s in ('stitch','rivet','eyelet','piping','selvedge','seam','yarn','weathered hem','frayed bias','nail','belt hole','glint','dart','crown seam')):return False
    if n.startswith('fold • brush / shawl') and level==2:return True
    if level>=2 and (o.type=='CURVE' or any(s in n for s in ('flyaway','hem','lug','fold •','belt loop','lace facing','rear stay','chevron','pouch pin','reinforcement','gasket'))):return False
    if level==3 and any(s in n for s in ('waxed cross','neck seam','clasp backing','trailing fold.002','leather quarters','clasp seam','upper roll','glove • pad','gathered pleat.002','gathered pleat.003','leather tab','loop','inset','boss','buckle pin','lanyard','binding','inner pleat','gusset')):return False
    return True

def priority(o):
    n=o.name
    if o.data.shape_keys:return 1000
    if n.startswith('Mask | pressed'):return 1000
    if 'facial sculpt' in n:return step(2.1,2.,1.7,1.45)
    if 'expression contours' in n:return step(1.,2.6,2.6,2.5)
    if 'Flyaways' in n:return 1000
    if 'Swept crown' in n:return .53
    if 'Fringe' in n:return .86
    if n.startswith('Hair'):return .64
    if n.startswith(('Cowl | bias','Pauldron • tiger','Brooch','Tiger rib','Buckle','Tool ring')):return 1.65
    if 'torn fall' in n:return .66
    if 'Boot •' in n and not ('upper' in n or 'sole' in n):return .52
    if 'seam' in n or 'piping' in n:return .38
    return 1.

# Sample broad panels directly from the pattern before thickness, use
# two-sided shading. Keep all original bases for keyed Showcase contours.
for o in list(scene.objects):
    if o.type not in {'MESH','CURVE'}:continue
    if not keep(o):
        drop(o)
        continue
    if o.name=='Hair Flyaways':resample_flyaways(o)
    for mod in list(o.modifiers):
        if mod.type=='SUBSURF' or (mod.type=='SOLIDIFY' and (level or o.name.startswith(('Mantle','Shawl','Cowl','Tunic','Battle','Lower','Wrap','Reinforced')))):
            o.modifiers.remove(mod)
    if o.type=='CURVE':
        o.data.resolution_u=1
        o.data.bevel_resolution=0
        for spline in o.data.splines:spline.resolution_u=1
    if level and o.data.shape_keys:o.shape_key_clear()
    if level and o.name.startswith(('Hair Fringe','Hair Coiled','Hair Swept')):
        # Separate painted ribbons from the lock body by topology. Discard
        # only islands made entirely of free boundary vertices.
        bm=bmesh.new()
        bm.from_mesh(o.data)
        bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.is_boundary],context='VERTS')
        bm.to_mesh(o.data)
        bm.free()
bpy.context.view_layer.update()
graph=bpy.context.evaluated_depsgraph_get()
def flatten(o):
    ev=o.evaluated_get(graph)
    m=bpy.data.meshes.new_from_object(ev,preserve_all_data_layers=True,depsgraph=graph)
    if o.type=='CURVE':
        name=o.name
        replacement=bpy.data.objects.new('temp',m)
        o.users_collection[0].objects.link(replacement)
        replacement.matrix_world=o.matrix_world.copy()
        drop(o)
        o=replacement
        o.name=name
    else:
        o.modifiers.clear()
        o.data=m
    return o
def count(m):
    m.calc_loop_triangles()
    return len(m.loop_triangles)
items=[]
for o in list(scene.objects):
    if o.type not in {'MESH','CURVE'}:continue
    if o.modifiers or o.type=='CURVE':o=flatten(o)
    t=count(o.data)
    if not t:drop(o)
    else:items.append((o,t,priority(o)))

def fit(scale):
    return [max(min(8,t),min(t,round(t*scale*weight))) for o,t,weight in items]
lo,hi=0.,2.
for _ in range(30):
    k=(lo+hi)/2
    if sum(fit(k))>limit*step(.96,.977,.97,.975):hi=k
    else:lo=k
for (o,t,w),budget in zip(items,fit(lo)):
    if budget>=t:continue
    mod=o.modifiers.new('Feature budget','DECIMATE')
    mod.ratio=budget/t
    mod.use_collapse_triangulate=True
bpy.context.view_layer.update()
for o,t,w in items:
    if o.modifiers:flatten(o)

# Use a grazing-angle pigment rather than rendering another complete hull.
for m in bpy.data.materials:
    if not m.use_nodes or not m.name.startswith(('Hair ','Skin • face','Cowl • twilight','Mantle •','Field trousers','Wool ·','Pauldron • burnished')):continue
    tr=m.node_tree
    em=next((i for i in tr.nodes if i.type=='EMISSION'),None)
    if not em or not em.inputs[0].links:continue
    edge=tr.nodes.new('ShaderNodeLayerWeight')
    ramp=tr.nodes.new('ShaderNodeMath')
    ramp.operation='GREATER_THAN'
    ramp.inputs[1].default_value=.87
    mix=tr.nodes.new('ShaderNodeMixRGB')
    mix.blend_type='MULTIPLY'
    mix.inputs[2].default_value=(.36,.22,.42,1)
    tr.links.new(edge.outputs['Facing'],ramp.inputs[0])
    tr.links.new(ramp.outputs[0],mix.inputs[0])
    tr.links.new(em.inputs[0].links[0].from_socket,mix.inputs[1])
    tr.links.new(mix.outputs[0],em.inputs[0])
scene['LOD']=tiers[level]
scene['master_sha256']=audit['sha256']
scene['HANA_001 | NPR']='003.5'
bpy.data.orphans_purge(do_recursive=True)
scene.render.filepath='//'
bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
