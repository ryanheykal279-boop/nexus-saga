"""Render D04 with Cycles. Use a fresh destination. Review overrides are never saved."""
from pathlib import Path
from mathutils import Vector
import bpy,sys

folder,pct,samples,*requested=sys.argv[sys.argv.index('--')+1:]
folder=Path(folder).resolve()
folder.mkdir(parents=True,exist_ok=True)
s=bpy.context.scene
assert s.get('revision')=='D04 / materials v001' and s.render.engine=='CYCLES'
cameras={'front_material':'Front','three_quarter_material':'ThreeQuarter','side_material':'Right',
         'back_material':'Back','face_material_closeup':'Face','hair_material_closeup':'Face34',
         'costume_material_closeup':'Front','gold_material_closeup':'Face',
         'clay_comparison':'ThreeQuarter','silhouette':'Front','moba_scale':'ThreeQuarter'}
# Width, height, centre Z, orthographic scale, horizontal shift in world units.
crop={'face_material_closeup':(1344,1100,1.474,.352,0),
      'hair_material_closeup':(1320,1210,1.500,.445,0),
      'costume_material_closeup':(1200,1410,.997,.825,0),
      'gold_material_closeup':(1280,1080,1.528,.257,.173),
      'moba_scale':(420,300,.86,2.46,0)}

def technical(view):
    m=bpy.data.materials.new('Review '+view)
    m.diffuse_color=(.71,.65,.77,1)
    if view=='silhouette':
        m.use_nodes=True
        t=m.node_tree
        e=t.nodes.new('ShaderNodeEmission')
        e.inputs[0].default_value=(.004,.002,.008,1)
        t.links.new(e.outputs[0],t.nodes.get('Material Output').inputs[0])
    return m

# A camera matrix round trip between views can change subpixel coverage.
# Re-read the original scene for each view so batch and single runs agree.
source=bpy.data.filepath
for name in requested or cameras:
    bpy.ops.wm.open_mainfile(filepath=source,load_ui=False,use_scripts=False)
    s=bpy.context.scene
    s.render.threads_mode='FIXED'
    s.render.threads=4
    s.render.image_settings.file_format='PNG'
    s.render.image_settings.color_mode='RGB'
    s.render.resolution_percentage=int(pct)
    s.render.film_transparent=False
    s.cycles.use_adaptive_sampling=True
    s.cycles.seed=37
    file=folder/(name+'.png')
    assert not file.exists(),file
    clay=name=='clay_comparison'
    mask=name=='silhouette'
    game=name=='moba_scale'
    s.cycles.samples=min(12,int(samples)) if mask else (2 if clay or game else 1)*int(samples)
    s.cycles.adaptive_threshold=.04 if mask else .019
    s.cycles.max_bounces=12 if clay or mask else 1
    c=s.camera=bpy.data.objects[cameras[name]]
    w,h,z,scale,dx=crop.get(name,(864,1440,.866,1.96,0))
    c.location.z=z
    c.location.x+=dx
    c.data.ortho_scale=scale
    if game:
        target=Vector((0,0,z))
        c.location=target+Vector((-1.1,-1.5,2.35))
        c.rotation_euler=(target-c.location).to_track_quat('-Z','Y').to_euler()
    s.render.resolution_x=w
    s.render.resolution_y=h
    s.render.filepath=str(file)
    bpy.data.collections['11 • Hat / hide for loose hair'].hide_render=name=='hair_material_closeup'
    for coll in bpy.data.collections:
        if coll.name[:2] in ('03','04'):
            coll.hide_render=clay
    s.world.color=(1,1,1) if mask else ((.045,.105,.093) if game else (.145,.128,.196))
    s.view_layers[0].material_override=technical(name) if mask or clay else None
    assert 'FINISHED' in bpy.ops.render.render(write_still=True)
    print('DONE',name,flush=True)
