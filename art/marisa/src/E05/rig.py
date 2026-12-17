"""E05. Blender 4.3.2. Skeleton and skin binding in millimetres, +X is anatomical left."""
from pathlib import Path
import bpy,sys,hashlib
from math import radians
import numpy as np

D04='2edda2408dc5c082dfbba29d75cd716bd9381ea9b93340d02b9253d534974da3'
BODY='Marisa • continuous anatomy'
RIG='MARISA_001 • E05'
def skeleton():
    bones={}
    def bone(n,p,a,b,section='Body'):
        bones[n]=(p,a,b,section)
    bone('Root',None,(0,0,0),(0,-170,0))
    bone('Pelvis','Root',(0,12,865),(0,8,996))
    bone('Spine','Pelvis',(0,8,996),(0,1,1135))
    bone('Chest','Spine',(0,1,1135),(0,10,1320))
    bone('Neck','Chest',(0,10,1320),(0,10,1395))
    bone('Head','Neck',(0,10,1395),(0,10,1608))
    bone('Jaw','Head',(0,-20,1441),(0,-86,1389),'Face')
    for side,sign in [('L',1),('R',-1)]:
        def pair(n,p,a,b,section='Body'):
            def mirror(x,y,z):return (x*sign,y,z)
            bone(n+'_'+side,p if p in ('Head','Chest','Pelvis') else p+'_'+side,mirror(*a),mirror(*b),section)
        pair('Eye','Head',(25,-55,1474),(25,-99,1474),'Face')
        pair('Clavicle','Chest',(38,6,1293),(152,6,1262))
        pair('UpperArm','Clavicle',(152,6,1262),(205,14,1054))
        pair('LowerArm','UpperArm',(205,14,1054),(262,-17,824))
        pair('Hand','LowerArm',(262,-17,824),(280,-34,730))
        pair('UpperLeg','Pelvis',(79,15,882),(76,-17,438))
        pair('LowerLeg','UpperLeg',(76,-17,438),(80,11,92))
        pair('Foot','LowerLeg',(80,11,92),(98,-80,29))
        pair('Toe','Foot',(98,-80,29),(176,-159,68))
        pair('HairSide','Head',(104,-43,1536),(131,-42,1419),'Secondary')
        pair('Horn','Head',(56,10,1657),(232,5,1500),'Secondary')
        pair('Bell','Horn',(238,5,1488),(241,5,1442),'Secondary')
    bone('HairFront','Head',(0,-106,1568),(0,-126,1493),'Secondary')
    bone('HairBack','Head',(0,104,1544),(0,137,1380),'Secondary')
    bone('TabardFront','Pelvis',(0,-90,976),(0,-148,642),'Secondary')
    bone('TabardBack','Pelvis',(0,101,976),(0,170,689),'Secondary')
    return bones

def points(o):
    a=np.empty(3*len(o.data.vertices),dtype=np.float32)
    o.data.vertices.foreach_get('co',a)
    return a.reshape(-1,3).astype(float)*1000

def create():
    c=bpy.context
    ad=bpy.data.armatures.new('Marisa • FK')
    rig=bpy.data.objects.new(RIG,ad)
    c.scene.collection.objects.link(rig)
    rig.show_in_front=True
    ad.display_type='OCTAHEDRAL'
    ad.show_names=False
    bpy.ops.object.select_all(action='DESELECT')
    rig.select_set(True)
    c.view_layer.objects.active=rig
    bpy.ops.object.mode_set(mode='EDIT')
    bones=skeleton()
    for n,(parent,a,b,section) in bones.items():
        e=ad.edit_bones.new(n)
        e.head=np.array(a)/1000
        e.tail=np.array(b)/1000
        if parent:
            e.parent=ad.edit_bones[parent]
            e.use_connect=(bones[parent][2]==a)
    bpy.ops.object.mode_set(mode='OBJECT')
    for k in ('Body','Face','Secondary'):
        collection=ad.collections.new(k)
        for n,(parent,a,b,section) in bones.items():
            if section!=k:continue
            bone=ad.bones[n]
            collection.assign(bone)
            bone.color.palette={'Body':'THEME04','Face':'THEME02','Secondary':'THEME03'}[section]
            pb=rig.pose.bones[n]
            pb.rotation_mode='XYZ'
            pb.lock_scale=(True,)*3
            pb.lock_location=(n!='Root',)*3
            if n.startswith('Eye_'):
                pb.lock_rotation=(True,True,False)
                cst=pb.constraints.new('LIMIT_ROTATION')
                cst.name='Fitted eye cap • horizontal safety'
                cst.owner_space='LOCAL'
                cst.use_limit_x=cst.use_limit_y=cst.use_limit_z=True
                cst.min_z=-radians(.4)
                cst.max_z=radians(.4)
                cst.use_transform_limit=True
    c.view_layer.update()
    return rig

def follow(o,rig,name):
    # Keep Object coordinates in head/eye space for procedural D04 pigments.
    b=rig.data.bones[name]
    rest=b.matrix_local.copy()
    rest.translation=b.tail_local
    o.parent=rig
    o.parent_type='BONE'
    o.parent_bone=name
    o.matrix_parent_inverse=rest.inverted()

def head_space(o,rig):
    # Convert the cage to head-local space before the armature brings it back to rig
    # space for skinning. D04's Object texture coordinates then follow the head.
    follow(o,rig,'Head')
    t=bpy.data.node_groups.new('E05 • head space before skinning','GeometryNodeTree')
    for io in ('INPUT','OUTPUT'):t.interface.new_socket(name='Geometry',in_out=io,socket_type='NodeSocketGeometry')
    start=t.nodes.new('NodeGroupInput')
    start.location=(-480,160)
    end=t.nodes.new('NodeGroupOutput')
    end.location=(230,160)
    ref=t.nodes.new('GeometryNodeObjectInfo')
    ref.location=(-480,-20)
    ref.transform_space='RELATIVE'
    ref.inputs['Object'].default_value=rig
    tx=t.nodes.new('GeometryNodeTransform')
    tx.location=(-100,160)
    for channel in ('Location','Rotation','Scale'):
        t.links.new(ref.outputs[channel],tx.inputs['Translation' if channel=='Location' else channel])
    t.links.new(start.outputs[0],tx.inputs['Geometry'])
    t.links.new(tx.outputs['Geometry'],end.inputs[0])
    o.modifiers.new('E05 • rest space','NODES').node_group=t

def smooth(a,b,x):
    t=np.clip((x-a)/(b-a),0.,1.)
    return t*t*(3-2*t)

def weights(o,p):
    x,y,z=p.T
    u=np.abs(x)
    side='_L' if np.mean(x)>0 else '_R'
    n=o.name
    fam=o.users_collection[0].name.split(' •')[0]
    w={}
    def assign(k,v,paired=False):
        if paired:
            for s,mask in [('_L',x>=0),('_R',x<0)]:
                w[k+s]=v*mask
        else:w[k]=v
    def blend(a,b,r):
        assign(a,1-r)
        assign(b,r)
    def trunk(factor):
        tosp=smooth(979,1086,z)
        toch=smooth(1089,1198,z)
        toneck=smooth(1294,1348,z)
        head=smooth(1345,1395,z)
        # Keep the chin and markings fixed relative to the head until Jaw moves.
        head=np.maximum(head,smooth(1346,1374,z)*smooth(36,64,-y))
        jaw=smooth(1418,1390,z)*smooth(1360,1378,z)*smooth(34,75,-y)*smooth(58,28,u)
        for k,v in [('Pelvis',1-tosp),('Spine',tosp-toch),('Chest',toch-toneck),
                    ('Neck',toneck*(1-head)),('Head',toneck*head*(1-jaw)),('Jaw',toneck*head*jaw)]:
            assign(k,factor*v)
    def arm(factor):
        fore=smooth(1121,988,z)
        hand=smooth(854,798,z)
        for k,v in [('UpperArm',1-fore),('LowerArm',fore-hand),('Hand',hand)]:
            assign(k,factor*v,True)
    def leg(factor,garment=False):
        thigh=smooth(973,779,z)
        if not garment:
            # Keep the medial saddle with the pelvis, releasing it below the leg split.
            thigh*=1-smooth(691,806,z)*smooth(57,0,u)
        shin=smooth(565,318,z) if garment else smooth(516,357,z)
        foot=smooth(145,51,z)
        toe=smooth(47,116,-y)
        assign('Pelvis',factor*(1-thigh))
        for k,v in [('UpperLeg',thigh-shin),('LowerLeg',shin-foot),('Foot',foot*(1-toe)),('Toe',toe*foot)]:
            assign(k,factor*v,True)
    if n==BODY:
        shoulder=smooth(108,182,u)*smooth(1330,1235,z)
        f=np.maximum(shoulder,smooth(156,182,u)*smooth(1210,1120,z))
        f=np.where(z<998,smooth(165,200,u),f)
        low=smooth(998,977,z)*(1-f)
        trunk(1-f-low)
        pelvis=w['Pelvis']
        leg(low)
        w['Pelvis']+=pelvis
        arm(f)
    elif fam.startswith('10'):
        if n.startswith(('Fringe','Flick')):
            blend('Head','HairFront',smooth(1558,1505,z))
        elif n.startswith(('Temple','Flyaway')):
            blend('Head','HairSide'+side,smooth(1542,1450,z))
        elif n.startswith(('Nape','Crown petal')):
            blend('Head','HairBack',smooth(1530,1415,z)*smooth(-31,70,y))
        else:assign('Head',1.)
    elif fam=='11':
        if n.startswith('Horn'):blend('Head','Horn'+side,smooth(90,215,u))
        elif n.startswith(('Bell cap','Hook')):assign('Horn'+side,1.)
        elif n.startswith('Hat '):assign('Bell'+side,1.)
        else:assign('Head',1.)
    elif fam=='20 / 01' or n.startswith('Collar inset'):blend('Chest','Neck',smooth(1294,1348,z))
    elif fam=='20 / 02':trunk(1.)
    elif fam=='20 / 03':
        s=smooth(92,224,u)
        assign('Chest',1-s)
        assign('Clavicle'+side,s*.48)
        assign('UpperArm'+side,s*.52)
    elif fam=='20 / 04' or n.startswith('Sleeve inset'):
        if n.startswith('Puff.'):blend('Chest','UpperArm'+side,smooth(101,184,u)*smooth(1340,1230,z))
        elif n.startswith('Wrist ruffle'):blend('LowerArm'+side,'Hand'+side,.35*smooth(852,817,z))
        else:arm(1.)
    elif fam=='20 / 05':assign('Pelvis',1.)
    elif fam=='20 / 06':
        if n.startswith(('Tabard','Bias braid')):
            blend('Pelvis','TabardFront' if np.mean(y)<0 else 'TabardBack',smooth(978,909,z))
        else:blend('Pelvis','UpperLeg'+side,smooth(912,732,z))
    elif n.startswith('Hip bridge'):
        a=smooth(912,732,z)
        left=smooth(-49,49,x)
        assign('Pelvis',1-a)
        assign('UpperLeg_L',a*left)
        assign('UpperLeg_R',a*(1-left))
    elif fam in ('20 / 07','20 / 08'):leg(1.,True)
    else:raise ValueError((n,fam))
    return w

def bind(o,rig):
    fam=o.users_collection[0].name[:2]
    if fam<'10' and o.name!=BODY:
        ocular=o.name.startswith(('Iris','Catchlight','Pin light','Pupil','Lower arc','Eye insert'))
        follow(o,rig,'Eye_'+o.name[-1] if ocular else 'Head')
        return
    if o.name==BODY:head_space(o,rig)
    p=points(o)
    w=weights(o,p)
    a=np.array([np.broadcast_to(v,(len(p),)) for v in w.values()])
    assert a.min()>-1.e-6 and np.max(abs(a.sum(axis=0)-1))<1e-6,o.name
    for k,values in zip(w,a):
        if not np.any(values>0):continue
        g=o.vertex_groups.new(name=k)
        if np.all(values==1):
            g.add(list(range(len(p))),1.,'REPLACE')
        else:
            for i in np.flatnonzero(values>0):g.add([int(i)],float(values[i]),'REPLACE')
    m=o.modifiers.new('E05 • FK skin','ARMATURE')
    m.object=rig
    m.use_deform_preserve_volume=True

if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    dest=Path(args[0]).resolve()
    assert not dest.exists() and dest.suffix=='.blend'
    assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()==D04
    scene=bpy.context.scene
    rig=create()
    for ob in list(scene.objects):
        if ob.type=='MESH':bind(ob,rig)
    if 'skin-only' not in args:
        sys.path.insert(0,str(Path(__file__).resolve().parent))
        from face import setup
        setup(rig)
    scene.name='MARISA_001 • E05'
    scene['baseline']='3017ca1de132b3f3a9c4e67c9de902ccebc380e4'
    scene['revision']='E05 / FK v001'
    scene['note']='Select MARISA_001 • E05. Pose Mode for FK. Object > Custom Properties for expressions. Neutral = sliders at 0.'
    scene.render.filepath='//E05_preview.png'
    bpy.context.view_layer.update()
    bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
