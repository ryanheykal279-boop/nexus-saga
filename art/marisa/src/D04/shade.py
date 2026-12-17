"""Blender 4.3.2. Process an open, hash-locked 003R into a new file.
Only materials and preview settings change. No runtime Python dependency."""
from pathlib import Path
from mathutils import Vector
import bpy, sys, hashlib, math
out=Path(sys.argv[-1]).resolve()
assert out.suffix=='.blend' and not out.exists()
assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()=='8a393322525b01a03def944cf4cf35caa8234aec0f5d16bb1eb8dcb0362980ed'
scene=bpy.context.scene
PREFIX='D04 • '
def rgb(h):
    def f(x):
        v=int(x,16)/255
        return v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4
    return tuple(f(h[i:i+2]) for i in (0,2,4))+(1.,)

def node(kind,title=''):
    n=tree.nodes.new(kind)
    n.label=title
    n.width=192
    return n
def put(n,i,x):
    if isinstance(x,bpy.types.NodeSocket):tree.links.new(x,n.inputs[i])
    else:n.inputs[i].default_value=rgb(x) if isinstance(x,str) else x
def layout(t):
    layers={}
    def level(n):
        if n not in layers:
            layers[n]=max((level(link.from_node)+1 for sock in n.inputs for link in sock.links),default=0)
        return layers[n]
    for n in t.nodes:level(n)
    end=max(layers.values())
    for i in range(end+1):
        stack=[n for n in t.nodes if layers[n]==i]
        ht=[max(300,182+34*len(n.inputs)+22*len(n.outputs),480 if n.type in ('VALTORGB','AMBIENT_OCCLUSION','MAP_RANGE','NEW_GEOMETRY') else 0) for n in stack]
        y=sum(ht)/2
        for n,h in zip(stack,ht):
            n.location=((i-end)*270+300,y)
            y-=h
            n.select=False
def begin(title,sockets=None,outputs=None):
    global tree
    tree=bpy.data.node_groups.new(PREFIX+title,'ShaderNodeTree')
    tree.description='Marisa 003R • '+title
    for k,typ in (outputs or {'Colour':'Color'}).items():
        tree.interface.new_socket(name=k,in_out='OUTPUT',socket_type='NodeSocket'+typ)
    for k,value in (sockets or {}).items():
        kind='Color' if isinstance(value,str) else 'Float'
        s=tree.interface.new_socket(name=k,in_out='INPUT',socket_type='NodeSocket'+kind)
        s.default_value=rgb(value) if kind=='Color' else value
    if sockets:return node('NodeGroupInput','Art direction').outputs
def end(*results):
    n=node('NodeGroupOutput')
    for i,x in enumerate(results):put(n,i,x)
    layout(tree)
    return tree
def group(g,title='',**values):
    n=node('ShaderNodeGroup',title)
    n.node_tree=g
    n.width=213
    for k,v in values.items():put(n,k,v)
    return n
def op(kind,a,b=None,title=''):
    n=node('ShaderNodeMath',title)
    n.operation=kind
    put(n,0,a)
    if b is not None:put(n,1,b)
    return n.outputs[0]
def add(a,b):return op('ADD',a,b)
def sub(a,b):return op('SUBTRACT',a,b)
def mul(a,b):return op('MULTIPLY',a,b)
def absval(a):return op('ABSOLUTE',a)
def vec(kind,a,b=None,title=''):
    n=node('ShaderNodeVectorMath',title)
    n.operation=kind
    put(n,0,a)
    if b is not None:put(n,1,b)
    return n.outputs[1 if kind in ('DOT_PRODUCT','LENGTH','DISTANCE') else 0]
def dot(a,b):return vec('DOT_PRODUCT',a,b)
def split(a):
    n=node('ShaderNodeSeparateXYZ')
    put(n,0,a)
    return n.outputs
def step(x,lo,hi,title=''):
    n=node('ShaderNodeMapRange',title)
    n.interpolation_type='SMOOTHSTEP'
    n.clamp=True
    put(n,0,x);put(n,1,lo);put(n,2,hi)
    return n.outputs[0]
def mix(x,a,b,title='',mode='MIX'):
    n=node('ShaderNodeMixRGB',title)
    n.blend_type=mode
    put(n,0,x);put(n,1,a);put(n,2,b)
    return n.outputs[0]
def ramp(x,stops,title=''):
    n=node('ShaderNodeValToRGB',title)
    r=n.color_ramp
    r.interpolation='EASE'
    for i,(k,c) in enumerate(stops):
        e=r.elements[i] if i<2 else r.elements.new(k)
        e.position=k;e.color=rgb(c)
    put(n,0,x)
    return n.outputs[0]
def ao(distance):
    n=node('ShaderNodeAmbientOcclusion','Short contact only')
    n.samples=4
    put(n,'Distance',distance)
    return sub(1,n.outputs['AO'])
def coord():
    return split(node('ShaderNodeTexCoord','Rest coordinates').outputs['Object'])
def ellipse(x,z,cx,cz,rx,rz):
    a=mul(sub(x,cx),1/rx)
    b=mul(sub(z,cz),1/rz)
    return step(add(mul(a,a),mul(b,b)),1.,0.,'Feathered mask')
def edge(col,facing,ink,amount,cut=.15):
    return mix(mul(step(facing,cut,.018,'Grazing contour'),amount),col,ink,'Edge tint')

# Scene-independent key and half vector. One control for all surfaces.
begin('01  Studio vectors',outputs={k:'Float' for k in ('Light','Facing','Specular','Sky','Rim')})
geo=node('ShaderNodeNewGeometry','Smooth normal and view').outputs
N,V=geo['Normal'],geo['Incoming']
key=node('ShaderNodeCombineXYZ','Key direction • world')
for i,x in enumerate((-.42,-.68,.71)):put(key,i,x)
L=vec('NORMALIZE',key.outputs[0])
H=vec('NORMALIZE',vec('ADD',L,V))
spec=dot(N,H)
sky=split(vec('REFLECT',vec('MULTIPLY',V,(-1,-1,-1)),N))[2]
rim=dot(N,(.74,.37,.55))
# A dimmer rear card keeps the back view away from full shadow.
rear=mul(dot(N,(.35,.83,.42)),.54)
key_value=op('MAXIMUM',dot(N,L),rear,'Front and rear')
vectors=end(key_value,dot(N,V),spec,sky,rim)
def light():
    return group(vectors,'Shared studio control').outputs

inp=begin('02  Three steps',{'Shadow':'30153D','Base':'4B2766','Light':'754399','Value':.4,'Low':.05,'High':.58,'Softness':.06})
def transition(k):
    return step(inp['Value'],sub(inp[k],inp['Softness']),add(inp[k],inp['Softness']),k+' transition')
tones=end(mix(transition('High'),mix(transition('Low'),inp['Shadow'],inp['Base'],'Shade to base'),inp['Light'],'Base to light'))
def steps(inp,x,low,high,soft):
    return group(tones,'Three pigments',Shadow=inp['Shadow'],Base=inp['Base'],Light=inp['Light'],Value=x,Low=low,High=high,Softness=soft).outputs[0]

# Avoid black cast shadows on the face. Warm the eye line and cheek plane.
p=begin('03  Porcelain',{'Base':'FFE7D9','Shadow':'E5A3AB','Light':'FFF0E4','Blush':'F58C98','Contact':.44})
q=light()
x,y,z=coord()
side=absval(x)
front=step(y,-.028,-.071)
face=mul(front,step(z,1.355,1.41))
value=add(q['Light'],mul(face,.064))
col=steps(p,value,.09,.77,.115)
col=mix(mul(step(q['Light'],-.28,.7),.08),col,'FFF4EB','Diffused light')
mask=mul(face,ellipse(side,z,.056,1.445,.039,.021))
nose=mul(face,ellipse(side,z,0,1.441,.012,.012))
col=mix(add(mul(mask,.295),mul(nose,.14)),col,p['Blush'],'Cheeks and nose')
shade=mul(face,step(z,1.488,1.513))
neck=mul(step(z,1.401,1.374),step(z,1.28,1.34))
col=mix(add(mul(shade,.38),mul(neck,.52)),col,'CA818D','Bangs and chin')
col=mix(mul(ao(.018),p['Contact']),col,'C27388','Rose occlusion')
# Anchor accents to the actual tip, lower lip and neck of the preserved 002C cage.
underside=step(y,-.101,-.107,'Nose bridge')
nose_line=mul(underside,ellipse(x,z,.0008,1.441,.004,.0028))
col=mix(mul(nose_line,.86),col,'B06268','Nose turn')
col=mix(mul(underside,ellipse(x,z,-.002,1.446,.003,.00165)),col,'FFFCF3','Soft tip')
col=mix(mul(face,mul(ellipse(side,z,.002,1.4145,.020,.005),.29)),col,'FFB1BA','Lip pigment')
col=mix(mul(face,ellipse(x,z,-.002,1.4145,.007,.0011)),col,'FFFAF0','Small lip reflection')
jaw=mul(step(z,1.300,1.347),mul(step(z,1.389,1.368),step(y,-.077,-.041)))
col=mix(mul(jaw,.63),col,'BB6378','Below jaw')
skin=end(edge(col,q['Facing'],'913D57',.74,.17))

# Two scales of directional, strand-locked highlights. U wraps the lock, V follows its length.
p=begin('04  Lavender locks',{'Base':'D9C8DF','Shadow':'B997F2','Light':'F4E8F8','Depth':'78549A','Gloss':.88,'Occlusion':.6})
q=light()
u,v,_=split(node('ShaderNodeTexCoord','Pattern UV').outputs['UV'])
flute=op('SINE',add(mul(u,math.tau*7),mul(v,2.4)))
fine=op('SINE',sub(mul(u,math.tau*19),mul(v,3.9)))
bend=op('SINE',mul(u,math.tau))
wave=add(mul(flute,.010),mul(fine,.004))
col=steps(p,add(q['Light'],wave),.17,.84,.075)
col=mix(mul(step(q['Light'],.72,.05),.25),col,p['Depth'],'Silver to lilac')
col=mix(mul(step(q['Light'],.08,-.66),.62),col,p['Depth'],'Underside')
# Break the reflected ribbon into varying slender tips along the UV direction.
mid=add(add(.54,mul(bend,.093)),wave)
dist=absval(sub(v,mid))
strength=add(.71,mul(flute,.29))
stripe=mul(step(dist,.060,.018),strength)
glow=add(mul(stripe,.94),mul(step(absval(sub(dist,.082)),.009,.002),.35))
col=mix(mul(mul(glow,p['Gloss']),step(q['Light'],-.18,.57)),col,'FFF8FF','Satin ribbon')
col=mix(mul(step(fine,.75,1),.092),col,p['Light'],'Fine filaments')
col=mix(mul(step(ao(.024),0,.86),p['Occlusion']),col,p['Depth'],'Between locks')
col=mix(mul(step(q['Rim'],.57,.95),.74),col,'FFE1FF','Pearl rim')
hair=end(edge(col,q['Facing'],'4D275F',.86,.24))

# Matte cloth and leather use the same value field across alternating checker cells.
p=begin('05  Woven matte',{'Base':'4B2766','Shadow':'291339','Light':'76418D','Bounce':'C982DE','Occlusion':.56,'Sheen':.06})
q=light()
d=q['Light']
col=steps(p,d,.096,.691,.065)
col=mix(mul(step(d,-.25,1),.2),col,p['Light'],'Soft fold')
col=mix(mul(step(q['Specular'],.86,1),p['Sheen']),col,p['Bounce'],'Diffuse sheen')
col=mix(mul(step(q['Rim'],.70,.97),.28),col,p['Bounce'],'Cool return')
col=mix(mul(ao(.047),p['Occlusion']),col,'321738','Short seam shade','MULTIPLY')
col=mix(mul(step(q['Facing'],.36,.08),.24),col,'4B184C','Velvet falloff','MULTIPLY')
cloth=end(edge(col,q['Facing'],'260F3A',.88,.18))

p=begin('06  Reflected gold',{'Base':'D7A45C','Shadow':'703245','Light':'FFE194','Glint':'FFF8DA','Horizon':.48})
q=light()
sky_value=add(mul(q['Sky'],.5),p['Horizon'])
gold_band=ramp(sky_value,[(0,'873740'),(.21,'F99F4A'),(.39,'783033'),(.469,'8A4025'),(.495,'F6B855'),(.62,'FFE490'),(.89,'FECD71'),(1,'FFECAB')],'Stylised studio reflection')
col=steps(p,q['Light'],.03,.57,.08)
col=mix(.73,col,gold_band,'Amber environment')
col=mix(mul(step(q['Rim'],.49,.91),.74),col,'FFE99C','Back rim')
col=mix(mul(step(q['Specular'],.86,.996),.44),col,p['Light'],'Broad lobe')
col=mix(step(q['Specular'],.984,.993),col,p['Glint'],'Pin glint')
col=mix(mul(ao(.015),.63),col,p['Shadow'],'Recess')
gold=end(edge(col,q['Facing'],'773340',.84,.18))

p=begin('07  Amethyst',{'Base':'A764D9','Deep':'6E3AA6','Halo':'FAC0FF','Limb':'39134E'})
x,y,z=coord()
dx=mul(sub(absval(x),.044),65)
dz=mul(sub(z,1.4737),61)
rad=op('SQRT',add(mul(dx,dx),mul(dz,dz)))
angle=op('ARCTAN2',dz,dx)
col=mix(step(dz,.35,-.25),p['Deep'],p['Base'],'Iris depth')
col=mix(step(dz,.215,.89),col,p['Limb'],'Eyelid reflection')
col=mix(step(dz,.04,-.96),col,p['Halo'],'Lower pool')
rays=op('SINE',add(mul(angle,42),mul(rad,2)))
col=mix(mul(step(rays,.27,1),mul(step(rad,.41,.79),.09)),col,p['Halo'],'Radial fibres')
col=mix(mul(step(absval(sub(rad,.53)),.12,.018),.27),col,'FFA3FA','Inner corona')
col=mix(step(rad,.82,1.12),col,p['Deep'],'Limbal transition')
iris=end(col)
p=begin('08  Eye whites',{'Base':'FFF9FB','Shadow':'BB90BC'})
x,y,z=coord()
mask=step(add(z,mul(sub(.05,absval(x)),.12)),1.472,1.491)
sclera=end(mix(mask,p['Base'],p['Shadow'],'Upper lid shade'))
p=begin('09  Ink detail',{'Base':'311636','Tint':'623064','Edge':.16})
q=light()
ink=end(mix(mul(p['Edge'],step(q['Light'],.72,-.28)),p['Base'],p['Tint'],'Pigment'))

# Reuse the existing slot ordering. Independent cutouts get their own pigment if needed.
source={m.name:m for m in bpy.data.materials}
def shader(m,n,g,base,**values):
    global tree
    m.name=PREFIX+n
    m['srgb']='#'+base
    m['family']=g.name
    m.diffuse_color=rgb(base)
    m.use_nodes=True
    m.cycles.emission_sampling='NONE'
    tree=m.node_tree
    tree.nodes.clear()
    block=group(g,n,Base=base,**values)
    e=node('ShaderNodeEmission','Controlled output')
    put(e,0,block.outputs[0])
    put(node('ShaderNodeOutputMaterial'),0,e.outputs[0])
    layout(tree)
    return m
def old(name):return source['003 / '+name]
def detail(m,n,base,tint='462044',weight=.1):
    return shader(m,n,ink,base,Tint=tint,Edge=weight)

shader(source['00 • limestone / anatomy'],'Peach skin',skin,'FFE7D9')
for code,depth,gloss,occl in [('Silk','79569E',.91,.58),('Light','8963B2',1.,.49),('Lilac','71519B',.74,.62),('Shade','5E3A83',.56,.7)]:
    shader(old(code),'Hair / '+code,hair,'D9C8DF',Depth=depth,Gloss=gloss,Occlusion=occl)
for args in [
    ('Plum','Violet cloth','4B2766','281131','6F398F','CB89DD',.053),
    ('Cream','Ivory cloth','F5DFC2','CE9C92','FFF1DA','FFE2DA',.025),
    ('Berry','Magenta piping','C13A7A','721549','D94780','FFA2C0',.045),
    ('Violet','Berry cloth','853665','47193E','B84A78','FC86C4',.05),
    ('Eggplant','Felt','301840','1F102E','51296C','99609C',.018),
    ('Lining','Lining','B67DAF','744A84','EDACDA','E98EF2',.024),
    ('Boot','Polished aubergine leather','59236A','270F34','82368F','F19DDA',.23),
    ('Sole','Dark sole','371E48','220F2A','533061','B472B1',.034)]:
    key,name,base,dark,light_colour,back,shine=args
    shader(old(key),name,cloth,base,Shadow=dark,Light=light_colour,Bounce=back,Sheen=shine)
shader(old('Gold'),'Gold trim and bells',gold,'D7A45C')
detail(old('Slit'),'Bell aperture','341624','140E21',.5)
detail(source['01 • eye line'],'Aubergine lashes','321125','641936',.38)
detail(source['02 • brow'],'Violet brows','66416B')
shader(source['03 • iris marker'],'Violet iris',iris,'A764D9')
detail(source['04 • iris rim'],'Iris rim','482166')
shader(source['05 • sclera'],'Sclera',sclera,'FFF9FB')
detail(source['06 • position guide'],'Catchlight','FFFFFF','FFF8FF',0)
shader(source['07 • lower iris guide'],'Lower iris',iris,'A764D9',Halo='FFD4FF')
detail(source['09 • right cheek'],'Curl / wearer right','7A3DA6','5E2577',.18)
detail(source['10 • left cheek'],'Diamond / wearer left','C13A7A','921454',.15)
detail(source['11 • mouth line'],'Trickster smile','842F48','722537',.2)
for start,title,base,tint,amount in [('Pupil.','Oval pupil','341248','541C69',.22),('Fold accent.','Lid fold','B9787F','A74B62',.24),('Lower line.','Waterline','72283C','541C42',.12)]:
    m=detail(bpy.data.materials.new(title),title,base,tint,amount)
    for o in scene.objects:
        if o.name.startswith(start):
            o.data.materials[0]=m

scene.name='MARISA_001 • D04 • Material atelier'
scene['revision']='D04 / materials v001'
scene['baseline']='9e93c00756ebb3eed1a771516cfb1c39673eb7fd'
scene['note']='003R geometry. F12 Cycles • Standard sRGB • D04 studio vectors set the key. No dependencies.'
scene.camera=bpy.data.objects['Front']
scene.render.filepath='//D04_preview.png'
scene.cycles.samples=24
scene.cycles.adaptive_threshold=.022
scene.cycles.max_bounces=1
scene.world.color=(.145,.128,.196)
scene.view_settings.view_transform='Standard'
scene.view_settings.look='None'
scene.view_settings.exposure=0
scene.view_settings.gamma=1
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
