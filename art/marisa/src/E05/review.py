"""Blender Cycles review only. No pose, overlay geometry or override is saved."""
import bpy,sys
from pathlib import Path
from mathutils import Vector
from math import pi,sin,cos
sys.path.insert(0,str(Path(__file__).resolve().parent))
from poses import apply,LABELS

FULL=(864,1440,.866,1.96)
FACE=(1056,876,1.471,.338)
VIEWS={
    'rig_neutral':('Neutral','Front',FULL),
    'rig_front':('Neutral','Front',FULL),
    'rig_side':('Neutral','Right',FULL),
    'face_neutral':('Neutral','Face',FACE),
    'smile':('Smile','Face',FACE),
    'blink_left':('Blink_L','Face',FACE),
    'blink_right':('Blink_R','Face',FACE),
    'jaw_open':('Jaw_Open','Face',FACE),
    'shoulder_test':('Shoulders','Front',(1192,1120,1.208,1.268)),
    'elbow_test':('Elbow','ThreeQuarter',(1056,1112,1.154,1.319)),
    'knee_test':('Knee','ThreeQuarter',(1032,1216,.548,1.244)),
    'hair_control_test':('Hair','Face',(1160,944,1.539,.585)),
    'clay_deformation':('Combined','ThreeQuarter',FULL),
    'wireframe_rig':('Combined','ThreeQuarter',(1152,1680,.866,1.96))}
def override(wire):
    m=bpy.data.materials.new('Review only')
    m.diffuse_color=(.65,.59,.72,1)
    if wire:
        m.use_nodes=True
        t=m.node_tree
        w=t.nodes.new('ShaderNodeWireframe')
        w.use_pixel_size=True
        w.inputs['Size'].default_value=.52
        mix=t.nodes.new('ShaderNodeMixRGB')
        mix.inputs[1].default_value=(.19,.162,.265,1)
        mix.inputs[2].default_value=(.016,.009,.028,1)
        e=t.nodes.new('ShaderNodeEmission')
        t.links.new(w.outputs[0],mix.inputs[0])
        t.links.new(mix.outputs[0],e.inputs[0])
        t.links.new(e.outputs[0],t.nodes.get('Material Output').inputs[0])
    for ob in bpy.context.scene.objects:
        if ob.type=='MESH':
            if ob.users_collection[0].name[:2] in ('03','04'):
                ob.hide_render=True
            for j in range(len(ob.data.materials)):ob.data.materials[j]=m

def xray(rig,camera):
    # Draw the actual evaluated head and tail positions at constant screen depth.
    # Orthographic projection preserves the exact projected joint locations.
    from rig import skeleton
    palette=[(.023,.011,.048),(.98,.92,1.),(.05,.89,.97),(.014,.31,.60),
             (1.,.29,.6),(.62,.041,.25),(1.,.73,.14),(.81,.22,.025)]
    mats=[]
    for rgb in palette:
        m=bpy.data.materials.new('X-ray')
        m.use_nodes=True
        m.cycles.emission_sampling='NONE'
        t=m.node_tree
        e=t.nodes.new('ShaderNodeEmission')
        e.inputs[0].default_value=(*rgb,1)
        t.links.new(e.outputs[0],t.nodes.get('Material Output').inputs[0])
        mats.append(m)
    vs,fs,ids=[],[],[]
    def poly(points,mat,layer):
        fs.append(list(range(len(vs),len(vs)+len(points))))
        vs.extend([(p.x,p.y,-1.+layer*.0002) for p in points])
        ids.append(mat)
    def disk(p,r,m,ld):
        poly([p+Vector((r*cos(i*pi/10),r*sin(i*pi/10))) for i in range(20)],m,ld)
    def perp(d):return Vector((-d.y,d.x))
    def line(a,b,r,m,ld):
        dx=perp((b-a).normalized())*r
        poly([a-dx,b-dx,b+dx,a+dx],m,ld)
    def pt(p):return (camera.matrix_world.inverted()@rig.matrix_world@p).xy
    parts=skeleton()
    for i,b in enumerate(rig.pose.bones):
        a,z=pt(b.head),pt(b.tail)
        d=z-a
        idx={'Body':2,'Face':4,'Secondary':6}[parts[b.name][3]]
        radius=max(.004,min(.012,d.length*.087))
        if b.parent:
            start=pt(b.parent.tail)
            delta=a-start
            if delta.length>.01:
                count=max(1,int(delta.length/.014))
                for j in range(count):
                    line(start+delta*j/count,start+delta*(j+.5)/count,.0016,0,0)
                    line(start+delta*j/count,start+delta*(j+.5)/count,.00085,1,1)
        k=i*5+3
        if d.length>.003:
            side=perp(d.normalized())
            mid=a+d*.25
            poly([a,mid-side*(radius+.0035),z,mid+side*(radius+.0035)],0,k)
            poly([a,mid-side*radius,z],idx,k+1)
            poly([a,z,mid+side*radius],idx+1,k+1)
        for p in [a,z]:
            disk(p,.0067,0,k+2)
            disk(p,.0046,idx,k+3)
            disk(p,.0021,1,k+4)
    mesh=bpy.data.meshes.new('Pose diagram')
    mesh.from_pydata(vs,[],fs)
    for m in mats:mesh.materials.append(m)
    for f,j in zip(mesh.polygons,ids):f.material_index=j
    overlay=bpy.data.objects.new('Camera overlay • review only',mesh)
    bpy.context.scene.collection.objects.link(overlay)
    overlay.matrix_world=camera.matrix_world.copy()
    overlay.visible_shadow=False

def render(file,view,percent,samples):
    pose,cam,(w,h,z,scale)=view
    s=bpy.context.scene
    rig=apply(pose)
    c=s.camera=bpy.data.objects[cam]
    c.data.ortho_scale=scale
    c.location.z=z
    bpy.context.view_layer.update()
    s.render.resolution_x=w
    s.render.resolution_y=h
    s.render.resolution_percentage=percent
    s.render.dither_intensity=0
    s.render.image_settings.file_format='PNG'
    s.render.image_settings.color_mode='RGB'
    s.render.image_settings.compression=65
    s.render.threads_mode='FIXED'
    s.render.threads=4
    s.cycles.seed=37
    s.cycles.samples=samples
    s.cycles.adaptive_threshold=.024
    s.cycles.use_adaptive_sampling=True
    name=file.stem
    if name in ('wireframe_rig','clay_deformation'):
        clay=name=='clay_deformation'
        s.cycles.max_bounces=6 if clay else 1
        s.cycles.samples=samples*2 if clay else min(16,samples)
        override(not clay)
    if name in ('rig_front','rig_side','wireframe_rig'):
        s.world.color=(.042,.035,.075)
        xray(rig,c)
    assert not file.exists()
    s.render.filepath=str(file)
    assert 'FINISHED' in bpy.ops.render.render(write_still=True)
    print('DONE',name,flush=True)

if __name__=='__main__':
    out,pct,samples,*names=sys.argv[sys.argv.index('--')+1:]
    folder=Path(out).resolve()
    folder.mkdir(exist_ok=True,parents=True)
    src=bpy.data.filepath
    if names==['expressions']:
        names=['Neutral']+LABELS
        VIEWS={n:(n,'Face',(408,342,1.46,.284)) for n in names}
    for n in names or VIEWS:
        bpy.ops.wm.open_mainfile(filepath=src,load_ui=False,use_scripts=False)
        render(folder/(n+'.png'),VIEWS[n],int(pct),int(samples))
