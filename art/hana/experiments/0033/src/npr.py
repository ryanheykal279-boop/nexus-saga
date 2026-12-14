"""Cycles NPR materials. View-independent pigment with controlled directional accents."""
from math import atan2, degrees, sin, cos, radians
from mathutils import Vector
import bpy
from kit import linear
import locks

GROUP='Hana | Light in head space'
SUN={'key':(-.43,-.68,.62),'mirror':(.43,-.68,.62),'rake':(.76,-.24,.62)}


def controls():
    group=bpy.data.node_groups.new(GROUP,'ShaderNodeTree')
    out=group.nodes.new("NodeGroupOutput")
    out.location=(250,0)
    for i,attr in enumerate(('Direction','From right','Side weight','Profile weight','Front fill')):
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
    light,shadow,deep={
        'A':('DDA17A','B87558','975045'),
        'B':('DEA276','B36A50','813F37'),
        'C':('CE946A','A56149','733E39')}[style]
    offset={'A':.007,'B':.061,'C':.035}[style]
    d=add(d,offset)
    terminator=g.step(d,.50,{'A':.0028,'B':.008,'C':.0038}[style],'Cheek · SDF')
    plane=g.op('SUBTRACT',1,g.step(dot,-.43,.05,'Turn of jaw'))
    terminator=g.op('MAXIMUM',terminator,plane)
    skin=g.mix(light,shadow,terminator,label='Primary shadow')
    side_plane=skin
    if style=='B':
        skin=g.mix(skin,deep,g.step(d,.585,.022),label='Second shadow')
        skin=g.mix(skin,'FFD698',mult(g.step(dot,.84,.08),.15))
    skin=g.mix(skin,shadow,mult(fringe,.40),label='Hairline')
    shade=mult(cast,{'A':.65,'B':.81,'C':.97}[style])
    skin=g.mix(skin,'A35645' if style=='B' else shadow,shade,label='Projected locks')
    if style=='B':
        skin=g.mix(skin,'8F4945',mult(blush,.115))
        skin=g.mix(skin,'AA4F44',mult(upper,.14))
    skin=g.mix(skin,deep,mult(upper,.25 if style!='C' else .36))
    skin=g.mix(skin,'D46452',mult(blush,.065 if style=='A' else .19))
    skin=g.mix(skin,deep,mult(nose,.62 if style!='C' else .83),label='Nose plane')
    skin=g.mix(skin,'91443A',mult(cheek,.48))
    if style=='C':
        skin=g.mix(skin,'7E3936',mult(hatch,.63))
        skin=g.mix(skin,mult(g.noise(12,'Pigment'),2),.14,'MULTIPLY')
    return g.mix(side_plane,skin,front,label='Fade before ear')


def hair(g,style,color,key):
    # Painted stroke polygons (locks.py) are locked to their own curved strand.
    pigments={
        'A':['17111E','100D17','271C30','36253F','4F3556','79537D','A67CA2'],
        'B':['171220','0E0A15','22192E','32203F','593A64','855B95','BF92C5'],
        'C':['1C1524','130D18','302337','392B46','513958','674967','93678B']}
    palette=dict(zip((locks.NAVY,locks.INK,locks.BASE,locks.MID,locks.LIGHT,locks.GLOSS,locks.GLINT),
                     pigments[style]))
    base=linear(palette.get(color,color))
    if color in (locks.INK,locks.LIGHT,locks.GLOSS,locks.GLINT):
        return base
    shadow=scale(base,(.42,.38,.51))
    ink=g.mix(shadow,base,g.step(key,.14,.025),label='Lock plane')
    if style=='A':
        return ink
    x,y,z=g.split(g.geom['Position'])
    # Deliberately broken arc across multiple locks, following the crown.
    height=g.op('ADD',z,g.op('MULTIPLY',g.op('MULTIPLY',x,x),.043))
    height=g.op('ADD',height,g.op('MULTIPLY',g.op('SINE',g.op('MULTIPLY',x,3.5)),.29))
    height=g.op('ADD',height,g.op('MULTIPLY',g.noise(.55,'Break up brush edge'),1.8))
    sheen=g.op('ABSOLUTE',g.op('SUBTRACT',height,165.35))
    mask=g.op('SUBTRACT',1,g.step(sheen,.68,.11,'Calligraphic shine mask'))
    mask=g.op('MULTIPLY',mask,g.step(key,.52,.075))
    ink=g.mix(ink,'96689D' if style=='B' else '875E7F',g.op('MULTIPLY',mask,.43 if style=='B' else .18))
    if style=='C':
        return g.mix(ink,g.op('MULTIPLY',g.noise(5.,'Dry strokes'),2),.29,'MULTIPLY')
    return ink


def material(m,style,maps):
    k=m.name
    base=tuple(m.diffuse_color)
    g=Graph(m)
    m.cycles.emission_sampling='NONE'
    key=g.vector('DOT_PRODUCT',g.geom['Normal'],g.sun['Direction'])
    if k.startswith(('Eye •','Fold •','Visor •')) or (k.startswith('Skin •') and k not in ('Skin • face','Skin • neck')):
        if k.startswith('Visor'):
            g.end(base,m.get('emission_strength',1))
            return
        colors={'Skin • concha':'844636','Skin • socket accent':'B97556','Skin • nostril':'713735',
                'Skin • upper vermilion':'91493D','Skin • lower vermilion':'D48069',
                'Skin • labial shadow':'80433B','Skin • parted lips':'442027',
                'Eye • warm porcelain':'FFF0DF','Eye • fire rim':'FFD566',
                'Eye • antique gold':'CF8124','Eye • kohl':'1A0E1A','Eye • violet brows':'281623'}
        if style=='C':
            colors.update({'Eye • violet brows':'20131E','Skin • lower vermilion':'C77462',
                           'Fold • ink':'150D18','Eye • kohl':'170D14'})
        if k.startswith('Eye •') and k.endswith(('gold','fire rim','umber','warm porcelain')):
            dye=colors.get(k,base)
            shade=scale(linear(dye) if isinstance(dye,str) else dye,(.48,.32,.32))
            z=g.split(g.geom['Position'])[2]
            if style!='A':
                dye=g.mix(dye,shade,g.step(z,156.37,.35 if style=='B' else .075))
            g.end(dye)
            return
        g.end(colors.get(k,base))
        return
    if k=='Skin • face':
        g.end(face(g,style,maps))
        return
    skin=k in ('Skin','Skin • neck')
    metal=m.metallic>.22
    fabric=k.startswith(('Mantle','Cowl','Wool','Sleeve','Field','Mask'))
    if k.startswith(('Brooch','Pauldron','Trim','Burnished')):
        base=scale(base,(.63,.57,.56))
    if k.startswith(('Cowl','Mantle')):
        base=scale(base,(.71,.68,.69))
    if k.startswith('Hair '):
        paint=hair(g,style,k[5:],key)
    elif skin:
        paint=g.mix('AF654D','DD9E72',g.step(key,.23,.028))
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
            paint=g.mix(paint,'77372D',g.step(jaw,.54,.02 if style!='B' else .075),label='Jaw cast shadow')
    else:
        if k.startswith('Fold '):
            base=linear('4F3544')
        if style=='C' and fabric:
            key=g.op('ADD',key,g.op('MULTIPLY',g.op('SUBTRACT',g.noise(1.8,'Pigment breakup'),.5),.23))
        shadow=scale(base,(.37,.31,.45))
        lit=scale(base,(1.16,1.11,1.14))
        paint=g.mix(shadow,lit,g.step(key,.17,.014 if style=='A' else .035),label='Two tones')
        if style!='A':
            paint=g.mix(paint,scale(base,(.235,.21,.34)),g.op('SUBTRACT',1,g.step(key,-.24,.036)),
                        label='Deep fold')
            paint=g.mix(paint,scale(base,(1.54,1.42,1.48)),g.step(key,.74,.032))
        if metal:
            # A narrow band, plus a muted horizon reflected by bronze plates.
            band=g.op('ABSOLUTE',g.op('SUBTRACT',key,.685))
            spot=g.op('SUBTRACT',1,g.step(band,.065,.011))
            sheen=scale(base,(2.4,2.35,1.94))
            paint=g.mix(paint,sheen,spot,label='Metal highlight')
            if style!='A':
                # A dark reflection broken at the lip of each convex plate.
                line=g.op('ABSOLUTE',g.op('SUBTRACT',key,.49))
                paint=g.mix(paint,scale(base,(.43,.39,.51)),g.op('SUBTRACT',1,g.step(line,.069,.021)))
                paint=g.mix(paint,scale(base,(2.1,1.97,1.64)),g.step(key,.931,.026))
            if k.startswith('Pauldron'):
                # Warm reflection that breaks across the three shoulder plates.
                x,_,z=g.split(g.geom['Position'])
                center=g.op('ADD',x,g.op('MULTIPLY',g.op('SUBTRACT',z,138.),.38))
                center=g.op('ADD',center,g.op('MULTIPLY',g.noise(.78,'Worked copper'),1.28))
                band=g.op('ABSOLUTE',g.op('ADD',center,17.9))
                stripe=g.op('SUBTRACT',1,g.step(band,.96,.22))
                stripe=g.op('MULTIPLY',stripe,g.step(key,.26,.1))
                paint=g.mix(paint,'FFD098',g.op('MULTIPLY',stripe,.22 if style=='A' else .42))
        if style!='A' and (fabric or metal):
            ao=g.node('AmbientOcclusion','Local seams only')
            ao.samples=3
            ao.inputs['Distance'].default_value=2.65
            paint=g.mix(paint,ao.outputs[0],.32 if style=='B' else .21,'MULTIPLY')
            dye=g.op('MULTIPLY',g.noise(.85,'Dyed fabric'),2.)
            paint=g.mix(paint,dye,.15 if style=='B' else .34,'MULTIPLY')
            if style=='C':
                paint=g.mix(paint,g.op('MULTIPLY',g.noise(10.,'Gouache'),2),.38,'MULTIPLY')
                scratch=g.vector('DOT_PRODUCT',g.geom['Position'],(17.,4.,32.))
                fleck=g.op('ADD',scratch,g.op('MULTIPLY',g.noise(1.4,'Hatch jitter'),3.))
                dark=g.op('SUBTRACT',1,g.step(key,.31,.22))
                coverage=g.op('MULTIPLY',dark,g.step(g.op('SINE',fleck),.81,.08))
                paint=g.mix(paint,'1C1424',g.op('MULTIPLY',coverage,.58))
    if style=='B' and not skin:
        view=g.vector('DOT_PRODUCT',g.geom['Normal'],g.geom['Incoming'])
        rim=g.op('SUBTRACT',1,g.step(view,.27,.095))
        edge=g.vector('DOT_PRODUCT',g.geom['Normal'],Vector((.88,.26,.40)).normalized())
        edge=g.op('MULTIPLY',g.step(edge,.57,.08),rim)
        paint=g.mix(paint,'675282' if not metal else 'EBAA6C',g.op('MULTIPLY',edge,.44),'ADD')
    g.end(paint)
