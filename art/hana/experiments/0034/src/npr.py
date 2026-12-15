"""Cycles NPR materials. View-independent pigment with controlled directional accents."""
from math import atan2, degrees
from mathutils import Vector
import bpy
from kit import linear
import locks, bronze, tailor

GROUP='Hana | Light in head space'
SUN={'key':(-.43,-.68,.62),'mirror':(.43,-.68,.62),'rake':(.76,-.24,.62)}


def controls():
    group=bpy.data.node_groups.new(GROUP,'ShaderNodeTree')
    out=group.nodes.new("NodeGroupOutput")
    out.location=(250,0)
    for i,attr in enumerate(('Direction','From right','Side weight','Profile weight','Front fill','Studio')):
        vec=i==0
        group.interface.new_socket(name=attr,in_out='OUTPUT',
                                   socket_type='NodeSocketVector' if vec else 'NodeSocketFloat')
        value=group.nodes.new('ShaderNodeCombineXYZ' if vec else 'ShaderNodeValue')
        value.name=value.label=attr
        value.location=(0,300-i*180)
        group.links.new(value.outputs[0],out.inputs[attr])
    return group


def light(scene,preset):
    direction=Vector(SUN[preset]).normalized()
    scene.objects['Key'].rotation_euler=direction.to_track_quat('Z','Y').to_euler()
    nodes=bpy.data.node_groups[GROUP].nodes
    for axis,value in zip(nodes['Direction'].inputs,direction):
        axis.default_value=value
    nodes['Studio'].outputs[0].default_value=0.
    yaw=abs(degrees(atan2(direction.x,-direction.y)))
    for name,v in [('From right',float(direction.x>0)),('Side weight',(yaw-32)/32),
                   ('Profile weight',(yaw-64)/28),('Front fill',1-yaw/32)]:
        nodes[name].outputs[0].default_value=min(1.,max(0.,v))
    scene['Key preset']=preset


def scale(c, rgb):
    return tuple(min(1,max(0,x*y)) for x,y in zip(c,rgb))+(1,)


class Graph:
    def __init__(self,m):
        self.tree=m.node_tree
        self.tree.nodes.clear()
        self.geom=self.node('NewGeometry').outputs
        group=self.node('Group')
        group.node_tree=bpy.data.node_groups[GROUP]
        self.sun=group.outputs

    def node(self,typ,label=None):
        ob=self.tree.nodes.new('ShaderNode'+typ)
        if label:
            ob.label=label
        return ob

    def feed(self,port,src):
        if isinstance(src,bpy.types.NodeSocket):
            self.tree.links.new(src,port)
        else:
            port.default_value=linear(src) if isinstance(src,str) else src

    def op(self,typ,a,b=0):
        n=self.node('Math')
        n.operation=typ
        self.feed(n.inputs[0],a)
        self.feed(n.inputs[1],b)
        return n.outputs[0]

    def vector(self,typ,a,b):
        n=self.node('VectorMath')
        n.operation=typ
        self.feed(n.inputs[0],a)
        self.feed(n.inputs[1],b)
        return n.outputs[1 if typ=='DOT_PRODUCT' else 0]

    def mix(self,a,b,f,mode='MIX',label=None):
        n=self.node('MixRGB',label)
        n.blend_type=mode
        for i,s in enumerate([f,a,b]):
            self.feed(n.inputs[i],s)
        return n.outputs[0]

    def split(self,p):
        n=self.node('SeparateXYZ')
        self.feed(n.inputs[0],p)
        return n.outputs

    def step(self,value,pivot,blur=.016,label=None):
        n=self.node('MapRange',label)
        n.interpolation_type='SMOOTHSTEP'
        self.feed(n.inputs[0],value)
        n.inputs[1].default_value=pivot-blur
        n.inputs[2].default_value=pivot+blur
        return n.outputs[0]

    def noise(self,scale,label):
        n=self.node('TexNoise',label)
        self.feed(n.inputs['Vector'],self.geom['Position'])
        n.inputs['Scale'].default_value=scale
        n.inputs['Detail'].default_value=2.5
        return n.outputs[0]

    def mask(self,im,mirror):
        uv=self.node('UVMap')
        uv.uv_map='FacePlan'
        coord=uv.outputs[0]
        if mirror:
            flipped=self.vector('ADD',self.vector('MULTIPLY',coord,(-1,1,1)),(1,0,0))
            coord=self.mix(coord,flipped,self.sun['From right'],label='Reflect U only')
        n=self.node('TexImage',im.name)
        n.image=im
        n.extension='EXTEND'
        self.feed(n.inputs[0],coord)
        return self.split(n.outputs[0])

    def end(self,paint,strength=1):
        brush=self.node('Emission')
        self.feed(brush.inputs[0],paint)
        brush.inputs[1].default_value=strength
        out=self.node('OutputMaterial')
        self.feed(out.inputs[0],brush.outputs[0])
        # Lay out only participating nodes in dependency order.
        depth={}
        def visit(n,d):
            if n in depth and depth[n]>=d:
                return
            depth[n]=d
            for socket in n.inputs:
                for link in socket.links:
                    visit(link.from_node,d+1)
        visit(out,0)
        row={}
        for n in list(self.tree.nodes):
            if n not in depth:
                self.tree.nodes.remove(n)
                continue
            d=depth[n]
            n.location=(620-310*d,row.get(d,0))
            row[d]=n.location.y-(510 if n.type in ('TEX_IMAGE','TEX_NOISE','NEW_GEOMETRY') else 340)


def face(g,style,maps):
    add=lambda a,b:g.op('ADD',a,b)
    mult=lambda a,b:g.op('MULTIPLY',a,b)
    far,side,profile=g.mask(maps[0],True)
    # Linear interpolation of signed distances, not of the final two colors.
    def morph(a,b,t):
        return add(a,mult(g.op('SUBTRACT',b,a),t))
    d=morph(far,side,g.sun['Side weight'])
    d=morph(d,profile,g.sun['Profile weight'])
    d=add(d,mult(g.sun['Front fill'],-.24))
    nose=g.mask(maps[1],True)[0]
    _,fringe,blush=g.mask(maps[1],False)
    left,right,rake=g.mask(maps[3],False)
    cast=morph(morph(left,right,g.sun['From right']),rake,g.sun['Side weight'])
    hatch,upper,cheek=g.mask(maps[2],False)
    dot=g.vector('DOT_PRODUCT',g.geom['Normal'],g.sun['Direction'])
    # The FacePlan projection has two sides. Fade the painted features out
    # before they repeat behind the ear or below the bun in profile.
    y=g.split(g.geom['Position'])[1]
    front=g.op('SUBTRACT',1,g.step(y,-2.9,2.0,'Facial plane'))
    # Neutral planes, with a warm glaze in the central light and red-violet
    # transition where the painted hair meets skin. Keep the blush translucent.
    d=add(d,.029)
    terminator=g.step(d,.50,.0055,'Cheek · SDF')
    plane=g.op('SUBTRACT',1,g.step(dot,-.43,.05,'Turn of jaw'))
    terminator=g.op('MAXIMUM',terminator,plane)
    side_plane=g.mix('DA9D77','B16B55',terminator,label='Primary shadow')
    skin=g.mix(side_plane,'813F3C',g.step(d,.594,.029),label='Second shadow')
    skin=g.mix(skin,'FFD4A0',mult(g.step(dot,.81,.135),.21))
    skin=g.mix(skin,'9F594A',mult(fringe,.46),label='Hairline')
    skin=g.mix(skin,'9E5041',mult(cast,.85),label='Projected locks')
    skin=g.mix(skin,'813D3C',mult(upper,.49))
    skin=g.mix(skin,'E67364',mult(blush,.19))
    skin=g.mix(skin,'813C37',mult(nose,.74),label='Nose plane')
    skin=g.mix(skin,'91443A',mult(cheek,.43))
    skin=g.mix(skin,'A15144',mult(hatch,.51))
    shine,liner,warm=g.mask(maps[5],False)
    skin=g.mix(skin,'DF794E',mult(warm,.16))
    skin=g.mix(skin,'FFE2BD',mult(shine,.47),label='Lid light and lower cheek')
    skin=g.mix(skin,'863935',mult(liner,.49))
    return g.mix(side_plane,skin,front,label='Fade before ear')


def hair(g,style,color,key):
    # A fan of small tapered glints on a larger muted band. Purple in shadow,
    # rose where the top planes catch light. No white specular lobe.
    palette=dict(zip((locks.NAVY,locks.INK,locks.BASE,locks.MID,locks.LIGHT,locks.GLOSS,locks.GLINT),
                 ['211626','130D19','281D31','342440','503553','83537A','DD9C99']))
    base=linear(palette[color])
    if color==locks.INK:
        return base
    shade=scale(base,(.43,.44,.59))
    ink=g.mix(shade,base,g.step(key,.06,.033),label='Lock plane')
    if color in (locks.GLINT,locks.GLOSS,locks.LIGHT):
        return g.mix(ink,scale(base,(1.55,1.48,1.31)),g.step(key,.56,.13))
    x,y,z=g.split(g.geom['Position'])
    height=g.op('ADD',z,g.op('MULTIPLY',g.op('MULTIPLY',x,x),.043))
    height=g.op('ADD',height,g.op('MULTIPLY',g.op('SINE',g.op('MULTIPLY',x,3.5)),.21))
    h=g.op('ADD',height,g.op('MULTIPLY',g.noise(.56,'Brush edge'),1.43))
    sheen=g.op('ABSOLUTE',g.op('SUBTRACT',h,165.65))
    # Vary length and width of reflection along the individual painted clumps.
    band=g.op('SUBTRACT',1,g.step(sheen,1.24,.63))
    core=g.op('SUBTRACT',1,g.step(sheen,.34,.055))
    mask=g.op('ADD',g.op('MULTIPLY',band,.26),g.op('MULTIPLY',core,.39))
    mask=g.op('MULTIPLY',mask,g.step(key,.58,.09))
    ink=g.mix(ink,'94638A',mask,label='Rose reflection')
    return g.mix(ink,g.op('MULTIPLY',g.noise(3.7,'Dry strokes'),2),.16,'MULTIPLY')


def finish(g,paint,strength,lit):
    # A small reflected wash at grazing angles in the neutral rig. In studio
    # mode a second, warm backlight rakes the opposite side like a thin pen.
    view=g.vector('DOT_PRODUCT',g.geom['Normal'],g.geom['Incoming'])
    rim=g.op('SUBTRACT',1,g.step(view,.26,.115))
    edge=g.vector('DOT_PRODUCT',g.geom['Normal'],Vector((.78,.33,.54)).normalized())
    edge=g.op('MULTIPLY',g.step(edge,.62,.09),rim)
    edge=g.op('MULTIPLY',edge,strength)
    paint=g.mix(paint,'AD7796',edge,'ADD',label='Plum bounce')
    back=g.vector('DOT_PRODUCT',g.geom['Normal'],Vector((-.72,.48,.61)).normalized())
    pen=g.op('MULTIPLY',g.step(back,.55,.12),g.op('SUBTRACT',1,g.step(view,.34,.13)))
    pen=g.op('MULTIPLY',pen,g.sun['Studio'])
    paint=g.mix(paint,'FFC285',g.op('MULTIPLY',pen,lit),'ADD',label='Copper backlight')
    g.end(paint)


def cloth(g,k,base,key):
    leather=k.startswith(('Leather','Tanned','Brigandine','Glove','Boot','Anchor'))
    plum=k.startswith(('Cowl','Mantle'))
    colors={'Cowl • topstitch':'825966','Cowl • worn edges':'745064',
            'Mantle • aged violet':'4C3452','Mantle • damson':'593B5D',
            'Mantle • deep plum':'3C263F','Cowl • twilight weave':'493051',
            'Cowl • lining':'23192C','Hem • worn binding':'734654'}
    if k in colors:
        base=linear(colors[k])
    # Watercolour-like strokes anchored to the rest pose. Broken boundaries
    # follow long bias cuts on cloth, shorter marks on worn leather.
    pos=g.geom['Position']
    def stroke(scale,angle,label):
        n=g.node('TexNoise',label)
        uv=pos
        axis=g.vector('DOT_PRODUCT',pos,angle)
        vec=g.node('CombineXYZ')
        x,y,z=g.split(uv)
        for i,s in enumerate((x,y,axis)):
            g.feed(vec.inputs[i],s)
        g.feed(n.inputs['Vector'],vec.outputs[0])
        n.inputs['Scale'].default_value=scale
        n.inputs['Detail'].default_value=1.4
        return n.outputs[0]
    wash=stroke(.24 if leather else .13,(-1.63,.34,2.27),'Pigment · bias cut')
    speck=stroke(.89,(-1.02,.5,3.4),'Fibre tips')
    k1=g.op('ADD',key,g.op('MULTIPLY',g.op('SUBTRACT',wash,.5),.33))
    tone=g.mix(scale(base,(.41,.35,.48)),base,g.step(k1,.135,.025),label='Fold')
    tone=g.mix(tone,scale(base,(.21,.18,.28)),g.op('SUBTRACT',1,g.step(k1,-.30,.032)),label='Deep fold')
    tone=g.mix(tone,scale(base,(1.57,1.39,1.43)),g.step(k1,.742,.052),label='Facing light')
    tone=g.mix(tone,g.op('MULTIPLY',wash,2.),.46,'MULTIPLY')
    tone=g.mix(tone,g.op('MULTIPLY',speck,2.),.22,'MULTIPLY')
    # Tapered dry strokes appear only at intermittent high points.
    mark=g.op('MULTIPLY',g.step(speck,.711,.052),g.step(wash,.59,.065))
    tone=g.mix(tone,'F1BBA0' if leather else 'D299AA',g.op('MULTIPLY',mark,.11 if leather else .057))
    if k=='Cowl • twilight weave':
        # Sparse warm abrasions on the exposed rim. A handful of uneven
        # dragged strokes start on that same edge and fade into the pleats.
        uv=g.node('UVMap')
        uv.uv_map='CowlBias'
        u,v,_=g.split(uv.outputs[0])
        mul=lambda a,b:g.op('MULTIPLY',a,b)
        add=lambda a,b:g.op('ADD',a,b)
        mask=mul(g.step(speck,.555,.11),g.op('SUBTRACT',1,g.step(v,.21,.12)))
        tone=g.mix(tone,'EDAF80',mul(mask,.71),label='Weathered brim')
        for start,tilt,width,run in [(18.,.69,.24,3.8),(19.,.59,.09,2.6),
                                     (24.,-.65,.32,5.2),(31.2,-.31,.11,1.4),
                                     (37.8,-.51,.46,3.1),(44.,-.81,.31,4.6)]:
            dist=g.op('ABSOLUTE',add(add(u,-start),mul(v,tilt)))
            cut=add(mul(dist,1/width),mul(v,1/run))
            pressure=mul(g.op('SUBTRACT',1,g.step(cut,1.,.16)),wash)
            tone=g.mix(tone,'C08294',mul(pressure,.34))
        tone=g.mix(tone,'99617C',mul(g.step(wash,.61,.066),.13))
    if leather:
        stripe=g.op('ABSOLUTE',g.op('SUBTRACT',k1,.81))
        tone=g.mix(tone,'C18C71',g.op('MULTIPLY',g.op('SUBTRACT',1,g.step(stripe,.062,.025)),.13))
    ao=g.node('AmbientOcclusion','Pocket and fold contact')
    ao.samples=3
    ao.inputs['Distance'].default_value=3.2
    return g.mix(tone,ao.outputs[0],.48,'MULTIPLY')


def material(m,style,maps):
    k=m.name
    base=tuple(m.diffuse_color)
    g=Graph(m)
    m.cycles.emission_sampling='NONE'
    key=g.vector('DOT_PRODUCT',g.geom['Normal'],g.sun['Direction'])
    if bronze.apply(g,m,key):
        return
    if k.startswith(('Eye •','Fold •','Visor •')) or (k.startswith('Skin •') and k not in ('Skin • face','Skin • neck')):
        if k.startswith('Visor'):
            g.end(base,m.get('emission_strength',1))
            return
        colors={'Skin • concha':'844636','Skin • socket accent':'B97556','Skin • nostril':'713735',
                'Skin • upper vermilion':'91493D','Skin • lower vermilion':'D48069',
                'Skin • labial shadow':'80433B','Skin • parted lips':'442027',
                'Eye • warm porcelain':'FFF0DF','Eye • fire rim':'FFD566',
                'Eye • antique gold':'CF8124','Eye • kohl':'1A0E1A','Eye • violet brows':'281623'}
        colors.update({'Eye • violet brows':'231425','Skin • lower vermilion':'D88065',
                       'Fold • ink':'231329','Fold • light':'795371','Eye • kohl':'160C18',
                       'Eye • antique gold':'D58A24','Eye • fire rim':'FFD066'})
        if k.startswith('Eye •') and k.endswith(('gold','fire rim','umber','warm porcelain')):
            dye=colors.get(k,base)
            shade=scale(linear(dye) if isinstance(dye,str) else dye,(.48,.32,.32))
            z=g.split(g.geom['Position'])[2]
            dye=g.mix(dye,shade,g.step(z,156.32,.25))
            if not k.endswith('porcelain'):
                dye=g.mix(dye,'4C1F28',g.step(z,156.68,.2))
            g.end(dye)
            return
        g.end(colors.get(k,base))
        return
    if k=='Skin • face':
        finish(g,face(g,style,maps),.17,.58)
        return
    skin=k in ('Skin','Skin • neck')
    if k.startswith('Hair '):
        paint=hair(g,style,k[5:],key)
    elif skin:
        paint=g.mix('AB624B','D99C77',g.step(key,.16,.08))
        paint=g.mix(paint,'EBAF80',g.step(key,.81,.158))
        if k=='Skin • neck':
            lines,_,tendon=g.mask(maps[4],False)
            _,jaw,_=g.mask(maps[4],True)
            facing=g.op('SUBTRACT',1,g.step(g.split(g.geom['Position'])[1],0,1.5))
            lines=g.op('MULTIPLY',lines,facing)
            tendon=g.op('MULTIPLY',tendon,facing)
            jaw=g.mix((.55,.55,.55,1),jaw,facing)
            jaw=g.split(jaw)[0]
            paint=g.mix(paint,'B87353',g.op('MULTIPLY',tendon,.76))
            paint=g.mix(paint,'804033',g.op('MULTIPLY',lines,.78),label='Tendon and collarbone')
            paint=g.mix(paint,'AD5F47',g.step(jaw,.39,.03),label='Occlusion')
            paint=g.mix(paint,'783C36',g.step(jaw,.56,.044),label='Jaw cast shadow')
    else:
        paint=tailor.apply_ink(g,k,cloth(g,k,base,key))
    finish(g,paint,.15 if skin else .105,.79 if skin else 1.46)
