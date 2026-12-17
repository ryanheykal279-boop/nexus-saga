"""Build a new E06 from the pinned E05. Blender 4.3.2, no automatic scripts."""
import bpy,sys,hashlib
from pathlib import Path
from mathutils import Vector
from math import pi
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from motion import BODY,RIG,SIDES,CHAINS,add_clips,reset

SOURCE='9ee53b27619ac03a64c5b5417952910f459bb6387f771a7d241cedac0af82675'
def prop(r,name,info,lo=0.):
    r[name]=0.
    r.id_properties_ui(name).update(min=lo,max=1.,default=0.,description=info)
def var(d,r,k,name):
    v=d.variables.new()
    v.type='SINGLE_PROP'
    v.name=name
    v.targets[0].id=r
    v.targets[0].data_path='["'+k+'"]'

def fingers(sign):
    # Inverse of the palm frame used to form the E05 surface.
    def xyz(u,v,h):return Vector((sign*(1.057+.72*u-.694*v),-.076+.694*u+.72*v,h))*.25
    axes={}
    for i,(n,length) in enumerate(zip(('Index','Middle','Ring','Little'),(.223,.254,.233,.187))):
        u=(i-1.5)*.074+.024
        h=3.052+.012*abs(i-1)
        axes[n]=xyz(u,-.043,h+.019),xyz(u+(i-1.32)*.034,-.035+.006*i,h-length)
    axes['Thumb']=xyz(-.086,.008,3.16),xyz(-.179,.043,3.001)
    return axes

def bind_digits(r,side,sign):
    o=bpy.data.objects[BODY]
    axes=fingers(sign)
    hand=o.vertex_groups['Hand_'+side]
    groups=[o.vertex_groups.new(name=k+'_'+side) for k in axes]
    count=[0]*5
    for v in o.data.vertices:
        if sign*v.co.x<.203 or not .66<v.co.z<.81:continue
        w=next((g.weight for g in v.groups if g.group==hand.index),0.)
        if not w:continue
        choices=[]
        for i,(p,q) in enumerate(axes.values()):
            axis=q-p
            t=axis.dot(v.co-p)/axis.length_squared
            dist=(v.co-p-axis*max(0,min(1,t))).length
            choices.append((dist,i,t))
        # Blend in the webbing. Do not let the thumb pivot pull the index root.
        dist=np.array([d for d,i,t in choices])
        mix=np.exp(-((dist-dist.min())/.009)**2)
        mix/=mix.sum()
        a=np.clip((np.array([t for d,i,t in choices])+.15)/.64,0,1)
        wts=a*a*(3-2*a)*mix
        wts[wts<.0001]=0
        if sum(wts)==0:continue
        for i,amt in enumerate(wts):
            if amt:
                groups[i].add([v.index],float(amt*w),'REPLACE')
                count[i]+=1
        if sum(wts)<.999999:hand.add([v.index],(1-sum(wts))*w,'REPLACE')
        else:hand.remove([v.index])
    print('Finger vertices',side,count)
    assert min(count)>10

def cage(r):
    # Correct the narrow pelvis/forearm crossover of the hidden E05 cage.
    o=bpy.data.objects[BODY]
    groups={g.index:g.name for g in o.vertex_groups if g.name in r.data.bones}
    def gradient(amt):
        u=max(0,min(1,amt))
        return u*.68+.32*u*u*(3-2*u)
    for v in o.data.vertices:
        x,y,z=v.co*1000
        side='L' if x>0 else 'R'
        if 937<z<1159 and abs(x)>(164 if z<1005 else 137):
            a=gradient((1159-z)/222)
            u=max(0,min(1,(1159-z)/65))
            u=u*u*(3-2*u)
            trunk={groups[g.group]:(1-u)*g.weight for g in v.groups
                   if g.group in groups and groups[g.group] in ('Chest','Spine')}
            row={**trunk,'UpperArm_'+side:1-a-sum(trunk.values()),'LowerArm_'+side:a}
        elif 274<z<601:
            a=gradient((601-z)/327)
            row={'UpperLeg_'+side:1-a,'LowerLeg_'+side:a}
        else:continue
        for g in list(v.groups):
            key=groups.get(g.group)
            if key and row.get(key,0)<=0:o.vertex_groups[g.group].remove([v.index])
        for key,w in row.items():
            if w>0:o.vertex_groups[key].add([v.index],w,'REPLACE')

def dress():
    def ease(t):
        t=min(1,max(0,t))
        return t*t*(3-2*t)
    for o in bpy.context.scene.objects:
        if o.type!='MESH':continue
        if o.name.startswith(('Fitted corsage','Bodice princess seam','Placket')):
            spine=o.vertex_groups['Spine']
            pelvis=o.vertex_groups.get('Pelvis') or o.vertex_groups.new(name='Pelvis')
            for v in o.data.vertices:
                z=v.co.z*1000
                if z>=1086:continue
                w=ease((z-1027)/59)
                pelvis.add([v.index],1-w,'REPLACE')
                if w:spine.add([v.index],w,'REPLACE')
                else:spine.remove([v.index])
        n=o.name
        if not n.startswith(('Gilt ridge','Petal shoulder','Shoulder finial','Puff.','Trousers.','Hip skirt.','Skirt hem','Skirt border','Bishop sleeve.','Shoe ','Curled shoe.','Toe scroll','Sole.','Sole lily')):continue
        sign='L' if o.data.vertices[0].co.x>0 else 'R'
        names={g.index:g.name for g in o.vertex_groups}
        for v in o.data.vertices:
            x,y,z=v.co*1000
            if n.startswith(('Trousers.','Hip skirt.','Skirt hem','Skirt border')):
                leg=ease((975-z)/273)
                shin=ease((696-z)/492)
                foot=ease((145-z)/94)
                row={'Pelvis':1-leg,'UpperLeg_'+sign:leg-shin,'LowerLeg_'+sign:shin-foot,'Foot_'+sign:foot}
            elif n.startswith(('Gilt ridge','Petal shoulder','Shoulder finial','Puff.')):
                # Shared shoulder envelope keeps gold on the outside of the cap.
                gain=ease((abs(x)-121)/112)
                lift=ease((1305-z)/139)
                # Anchor the inner gold seam to its mantle, including neck roll.
                u=(gain*(1-lift)+lift)*(1-ease((z-1215)/50)*(1-ease((abs(x)-105)/52)))
                neck=(1-u)*ease((z-1294)/54)*(1-ease((abs(x)-129)/32))
                row={'Neck':neck,'Chest':1-u-neck,'UpperArm_'+sign:u*(.45+.55*lift),'Clavicle_'+sign:u*.55*(1-lift)}
            elif n.startswith('Bishop'):
                fore=min(1,max(0,(1127-z)/244))
                row={'UpperArm_'+sign:1-fore,'LowerArm_'+sign:fore}
            else:
                toe=ease((-y-47)/69)
                row={'Foot_'+sign:1-toe,'Toe_'+sign:toe}
            for g in list(v.groups):
                if row.get(names[g.group],0)<=0:o.vertex_groups[g.group].remove([v.index])
            for k,w in row.items():
                if w>0:
                    group=o.vertex_groups.get(k) or o.vertex_groups.new(name=k)
                    names[group.index]=k
                    group.add([v.index],w,'REPLACE')

def skeleton(r):
    bpy.context.view_layer.objects.active=r
    r.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    bones=r.data.edit_bones
    created={}
    def add(n,parent,a,b,kind):
        e=bones.new(n)
        e.head,e.tail=a,b
        e.parent=bones[parent]
        e.use_deform=kind=='Digits'
        created[n]=kind
    for side,sign in SIDES:
        for limb,tip,pole in CHAINS:
            u=bones['Upper'+limb+'_'+side]
            v=bones['Lower'+limb+'_'+side]
            a,b,c=u.head.copy(),v.head.copy(),v.tail.copy()
            axis=(c-a).normalized()
            d=b+((b-a)-axis*axis.dot(b-a)).normalized()*.29
            add('IK_'+tip+'_'+side,'Root',c,c+Vector((0,-.088,0)),'IK')
            add('Pole_'+pole+'_'+side,'Root',d,d+Vector((0,0,.065)),'Poles')
        for n,(a,b) in fingers(sign).items():add(n+'_'+side,'Hand_'+side,a,b,'Digits')
    bpy.ops.object.mode_set(mode='OBJECT')
    for kind,color in [('IK','THEME03'),('Poles','THEME02'),('Digits','THEME05')]:
        group=r.data.collections.new(kind)
        for n,k in created.items():
            if k!=kind:continue
            b=r.data.bones[n]
            for coll in list(b.collections):coll.unassign(b)
            group.assign(b)
            b.color.palette=color
            pb=r.pose.bones[n]
            pb.rotation_mode='XYZ'
            pb.lock_location=(kind=='Digits',)*3
            pb.lock_rotation=(kind!='Digits',)*3
            pb.lock_scale=(True,)*3
    for side,sign in SIDES:
        bind_digits(r,side,sign)
        for limb,tip,pole in CHAINS:
            name='IK_'+limb+'_'+side
            prop(r,name,'0 = FK | 1 = IK, move IK_'+tip+'_'+side+' and Pole_'+pole+'_'+side)
            pb=r.pose.bones['Lower'+limb+'_'+side]
            c=pb.constraints.new('IK')
            c.name=name
            c.target=r
            c.subtarget='IK_'+tip+'_'+side
            c.pole_target=r
            c.pole_subtarget='Pole_'+pole+'_'+side
            c.chain_count=2
            c.use_stretch=False
            c.iterations=128
            def loss(angle):
                c.pole_angle=(angle+pi)%(2*pi)-pi
                bpy.context.view_layer.update()
                return (pb.head-pb.bone.head_local).length_squared
            angle=0.
            step=pi/8
            for width in (8,4,4,4,4,4,4):
                angle=min((angle+i*step for i in range(-width,width+1)),key=loss)
                step/=5
            print(name,'pole',angle,'joint rest error mm',loss(angle)**.5*1000)
            d=c.driver_add('influence').driver
            d.type='AVERAGE'
            var(d,r,name,'blend')
            r.update_tag()
            bpy.context.view_layer.update()

def face(r):
    prop(r,'Look_X','Gaze toward character left (+) or right (-)',-1.)
    prop(r,'Look_Z','Gaze upward (+) or downward (-)',-1.)
    for keys in bpy.data.shape_keys:
        for f in keys.animation_data.drivers:
            if 'Blink_' not in f.data_path:continue
            d=f.driver
            var(d,r,'Thinking','think')
            var(d,r,'Determined','focus')
            L='Blink_L' in f.data_path
            d.expression=d.expression.replace('k10' if L else 'k11',
                'min(1,'+('k10+0.46' if L else 'k11+0.06')+'*think+0.24*focus)')
    # Same coordinate field on both eyes. Offset along the 002C fitted orbital
    # surface, in metres. Axes are independent and the fitted sclera stays put.
    t=bpy.data.node_groups.new('E06 • Gaze on fitted orbit','GeometryNodeTree')
    for io in ('INPUT','OUTPUT'):t.interface.new_socket(name='Geometry',in_out=io,socket_type='NodeSocketGeometry')
    def node(kind,x,y,label=''):
        n=t.nodes.new(kind)
        n.location=(x,y)
        n.label=label
        return n
    def link(sock,value):
        if isinstance(value,(int,float)):sock.default_value=value
        else:t.links.new(value,sock)
    def op(fn,a,b,x,y,label=''):
        n=node('ShaderNodeMath',x,y,label)
        n.operation=fn
        link(n.inputs[0],a)
        link(n.inputs[1],b)
        return n.outputs[0]
    pos=node('GeometryNodeInputPosition',-1280,150)
    sep=node('ShaderNodeSeparateXYZ',-1090,150)
    link(sep.inputs[0],pos.outputs[0])
    def channel(key,y,expr):
        v=node('ShaderNodeValue',-1100,y,key).outputs[0]
        d=v.driver_add('default_value').driver
        d.type='SCRIPTED'
        for k,short in [(key,'g'),('Thinking','t'),('Blink_L','l'),('Blink_R','b'),('Laugh','h'),('Wink_L','w'),('Wink_R','u')]:
            var(d,r,k,short)
        var(d,r,'Look_Z' if key=='Look_X' else 'Look_X','other')
        d.expression='('+expr+')*max(0,1-max(l,b,h,w,u))/max(1,abs(g)+abs(other)+t)'
        return v
    dx=channel('Look_X',530,'g*0.0038+t*0.0026')
    dz=channel('Look_Z',-490,'g*0.0019+t*0.00085')
    def orbit(x,z,offset):
        def calc(fn,a,b,i,j,label=''):return op(fn,a,b,i*190-640,offset+j*205,label)
        u=calc('ABSOLUTE',x,0,0,1)
        v=calc('SUBTRACT',u,.03825,1,1)
        h=calc('SUBTRACT',z,1.47775,1,-1)
        def square(a,c,j):
            return calc('MULTIPLY',calc('MULTIPLY',a,a,2,j),c,3,j)
        q=calc('ADD',square(u,3.72,2),square(v,5.44,1),4,1)
        ramp=node('ShaderNodeMapRange',-270,offset+5,'Temple')
        ramp.interpolation_type='SMOOTHSTEP'
        link(ramp.inputs[0],u)
        for i,val in enumerate((.0285,.0805,0.,.004),1):link(ramp.inputs[i],val)
        # Keep the two branches aligned so their difference vanishes at rest.
        return calc('ADD',q,calc('ADD',square(h,7.4,-2),ramp.outputs[0],4,-1),5,0)
    x,z=sep.outputs[0],sep.outputs[2]
    # Protect the thin return on the lid. The central pupil moves as a unit.
    def falloff(v,lo,hi,x,y):
        n=node('ShaderNodeMapRange',x,y,'Lid guard')
        link(n.inputs[0],v)
        for i,val in enumerate((lo,hi,1.,0.),1):link(n.inputs[i],val)
        return n.outputs[0]
    radius=op('ABSOLUTE',op('SUBTRACT',z,1.4755,-1810,-250),0,-1620,-250)
    safe=falloff(radius,.0088,.015,-1430,-250)
    dx=op('MULTIPLY',dx,safe,-1090,780)
    dz=op('MULTIPLY',dz,safe,-1090,-760)
    base=orbit(x,z,550)
    new=orbit(op('ADD',x,dx,-860,-250),op('ADD',z,dz,-860,-470),-550)
    diff=op('SUBTRACT',new,base,530,0,'Depth on orbit')
    shift=node('ShaderNodeCombineXYZ',730,180)
    for i,a in enumerate((dx,diff,dz)):link(shift.inputs[i],a)
    start=node('NodeGroupInput',730,380)
    end=node('NodeGroupOutput',1140,380)
    n=node('GeometryNodeSetPosition',930,380)
    link(n.inputs['Geometry'],start.outputs[0])
    link(n.inputs['Offset'],shift.outputs[0])
    link(end.inputs[0],n.outputs[0])
    count=0
    for o in bpy.context.scene.objects:
        if o.parent_bone.startswith('Eye_') and not o.name.startswith('Eye insert'):
            o.modifiers.new('E06 • pupil tracking','NODES').node_group=t
            count+=1
    assert count==12
    r.update_tag()

if __name__=='__main__':
    dest=Path(sys.argv[-1]).resolve()
    assert not dest.exists() and dest.suffix=='.blend'
    assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()==SOURCE
    assert bpy.app.version[:3]==(4,3,2)
    s=bpy.context.scene
    r=s.objects['MARISA_001 • E05']
    r.name=RIG
    r.data.name='Marisa • FK + IK'
    skeleton(r)
    cage(r)
    dress()
    face(r)
    s.name=RIG
    s['baseline']='d4c3da64083849353f08311421b4f20b8377e685'
    s['revision']='E06 / v001'
    s['note']='Object custom properties: IK_Arm/Leg_L/R 0 FK to 1 IK, Look_X/Z, E05 expressions. Choose one Action at 20 fps for validation only.'
    s.render.filepath='//E06_preview.png'
    s.render.fps=20
    s.render.fps_base=1
    s.frame_start,s.frame_end=1,41
    add_clips(r)
    reset(r)
    bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
