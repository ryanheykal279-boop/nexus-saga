"""Pack a rest-pose Blender LOD into one indexed glTF primitive, in metres.
UV0 indexes a pigment swatch and its shading family. UV1 is a rest projection.
No tangents, lights, scene cameras, external buffers or script callbacks.
"""
import bpy,sys,json,struct,zlib,hashlib
from pathlib import Path
import numpy as np

root=Path(__file__).resolve().parent
folder=root/'mobile'
src=Path(bpy.data.filepath)
hero=src.parent.name
tier=src.stem
reference=json.loads(src.with_suffix('.json').read_text())
assert reference['sha256']==hashlib.sha256(src.read_bytes()).hexdigest()

def png(data):
    h,w,d=data.shape
    def chunk(tag,bytes_):
        return struct.pack('>I',len(bytes_))+tag+bytes_+struct.pack('>I',zlib.crc32(tag+bytes_))
    raw=b''.join(b'\0'+row.tobytes() for row in data)
    return (b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>2I5B',w,h,8,2 if d==3 else 6,0,0,0))+
            chunk(b'IDAT',zlib.compress(raw,9))+chunk(b'IEND',b''))

def bake(name,h,w):
    # Read Blender linear data, box-filter in mask space. Rows in PNG start at top.
    im=bpy.data.images['Hana | '+name]
    x,y=im.size
    data=np.empty(x*y*4,np.float32)
    im.pixels.foreach_get(data)
    data=data.reshape(y,x,4)[::-1,:,:3]
    return data.reshape(h,y//h,w,x//w,3).mean(axis=(1,3))

if tier=='showcase':
    # Both variants share the face lookup and have their own textile quadrant.
    if hero=='mechanic':
        atlas=np.zeros((768,512,3),np.float32)
        atlas[:384,:320]=bake('Signed distances 32 64 92',384,320)
        atlas[384:,:320]=bake('Nose fringe cheeks',384,320)
        # Second texture uses the exact same 256 x 384 region per outfit.
        np.save(sys.argv[-1]+'/cloth.npy',bake('Indigo folds, abrasion, ink',384,256))
        (folder/'face.png').write_bytes(png(np.rint(atlas[:,:320]*255).astype('u1')))
    else:
        cloth=np.concatenate([np.load(sys.argv[-1]+'/cloth.npy'),bake('Indigo folds, abrasion, ink',384,256)],axis=1)
        (folder/'cloth.png').write_bytes(png(np.rint(cloth*255).astype('u1')))

def family(k):
    if k=='Skin • face':return 1
    if k.startswith('Hair '):return 2
    if k.startswith(('Eye','Skin •')) and k!='Skin • neck':return 3
    if k.startswith(('Visor • luminous','Visor • amber')):return 4
    if k.startswith(('Pauldron','Burnished tiger','Brooch','Gilded','Trim •','Glove • stamped')):return 5
    if k.startswith(('Mask','Armor','Visor')):return 6
    if k.startswith(('Wool','Field','Sleeve','Brigandine','Glove','Tanned','Leather','Knitted')):return 7
    if k.startswith('Skin'):return 8
    if k.startswith(('Cowl','Mantle')):return 9
    if k.startswith('Fold'):return 10
    return 0

def color(m):
    palette={'Skin • face':'DA9D77','Skin':'D99C77','Skin • neck':'D99C77',
             'Eye • antique gold':'F9AB32','Eye • fire rim':'FFD666','Eye • kohl':'160C18',
             'Eye • violet brows':'231425','Eye • warm porcelain':'FFF0DF',
             'Skin • upper vermilion':'91493D','Skin • lower vermilion':'D48069',
             'Pauldron • burnished bronze':'AF6849','Burnished tiger bronze':'A15D40',
             'Cowl • twilight weave':'493051','Mask • tempered charcoal':'51414D',
             'Visor • luminous core':'FFE7A3','Visor • amber':'FF8812',
             'Fold • ink':'24132B','Fold • light':'795371'}
    if m.name in palette:return list(bytes.fromhex(palette[m.name]))
    return [round(255*max(0,min(1,12.92*c if c<.0031308 else 1.055*c**(1/2.4)-.055))) for c in m.diffuse_color[:3]]

def read(seq,attr,cols,dtype='f'):
    a=np.empty(len(seq)*cols,dtype)
    seq.foreach_get(attr,a)
    return a.reshape(-1,cols)

def rotate(x):
    return x[:,[0,2,1]]*[1,1,-1]

swatches={}
palette=np.zeros((32,16,3),'u1')
def swatch(m):
    if m.name not in swatches:
        x=family(m.name)
        y=sum(i[0]==x for i in swatches.values())
        assert y<32
        swatches[m.name]=[x,y]
        palette[y,x]=color(m)
    return (np.array(swatches[m.name])+.5)/[16,32]

arrays=[]
indices=[]
offset=0
morphs={}
for o in sorted(bpy.context.scene.objects,key=lambda obj:obj.name):
    if o.type!='MESH':continue
    m=o.data
    m.calc_loop_triangles()
    transform=np.array(o.matrix_world)
    xyz=read(m.vertices,'co',3)@transform[:3,:3].T+transform[:3,3]
    tri=read(m.loop_triangles,'loops',3,'i')
    verts=read(m.loops,'vertex_index',1,'i').ravel()
    mat=read(m.loop_triangles,'material_index',1,'i').ravel()
    # Deduplicate only identical position, normal and pigment tuples.
    normals=read(m.corner_normals,'vector',3)@np.linalg.inv(transform[:3,:3])
    normals/=np.maximum(np.linalg.norm(normals,axis=1,keepdims=True),1e-9)
    uv=np.array([swatch(mat) for mat in m.materials])
    loop=tri.ravel()
    vi=verts[loop]
    pos=xyz[vi]
    coord=np.column_stack(((pos[:,0]+32)/64,1-pos[:,2]/144))
    if o.name=='Hana • facial sculpt':
        coord=np.column_stack(((pos[:,0]+10)/20,1-(pos[:,2]-145)/24))
    a=np.column_stack((rotate(pos)*.01,rotate(normals[loop]),uv[mat.repeat(3)],coord)).astype('<f4')
    # Avoid welding any distinct keyed vertices with coincident rest points.
    identity=np.column_stack((vi,a[:,3:8]))
    _,first,inv=np.unique(identity,axis=0,return_index=True,return_inverse=True)
    arrays.append(a[first])
    indices.append(offset+inv.reshape(-1))
    if m.shape_keys:
        for b in list(m.shape_keys.key_blocks)[1:]:
            target=read(b.data,'co',3)@transform[:3,:3].T+transform[:3,3]
            morphs[b.name]=(offset,rotate((target-xyz)[vi[first]])*.01)
    offset+=len(first)
data=np.vstack(arrays)
ix=np.concatenate(indices)
assert len(ix)==reference['triangles']*3 and np.isfinite(data).all()
assert np.allclose(np.linalg.norm(data[:,3:6],axis=1),1,atol=.001)
buf=bytearray()
views=[]
accessors=[]
def add(raw):
    while len(buf)%4:buf.append(0)
    views.append(dict(buffer=0,byteOffset=len(buf),byteLength=len(raw)))
    buf.extend(raw)
    return len(views)-1

def accessor(a,typ,component=5126,limits=False):
    record=dict(bufferView=add(a.tobytes()),componentType=component,count=len(a),type=typ)
    if limits:record.update(min=a.min(axis=0).tolist(),max=a.max(axis=0).tolist())
    accessors.append(record)
    return len(accessors)-1
attrs=dict(POSITION=accessor(data[:,:3],'VEC3',limits=True),NORMAL=accessor(data[:,3:6],'VEC3'),
           TEXCOORD_0=accessor(data[:,6:8],'VEC2'),TEXCOORD_1=accessor(data[:,8:],'VEC2'))
short=len(data)<=65535
primitive=dict(attributes=attrs,material=0,indices=accessor(ix.astype('<u2' if short else '<u4'),'SCALAR',5123 if short else 5125))
mesh=dict(name=hero+'_'+tier,primitives=[primitive])
if morphs:
    primitive['targets']=[]
    mesh.update(weights=[0.]*len(morphs),extras=dict(targetNames=list(morphs)))
    for start,delta in morphs.values():
        block=np.zeros((len(data),3),'<f4')
        block[start:start+len(delta)]=delta
        primitive['targets'].append(dict(POSITION=accessor(block,'VEC3',limits=True)))
palette_bytes=png(palette)
img=add(palette_bytes)
doc=dict(asset=dict(version='2.0',generator='NEOFRAME Hana 003.5'),scene=0,scenes=[dict(nodes=[0])],
         nodes=[dict(mesh=0,name='Hana')],meshes=[mesh],buffers=[dict(byteLength=len(buf))],
         bufferViews=views,accessors=accessors,images=[dict(bufferView=img,mimeType='image/png')],
         textures=[dict(source=0,sampler=0)],samplers=[dict(magFilter=9728,minFilter=9728,wrapS=33071,wrapT=33071)],
         materials=[dict(name='Hana Ink',doubleSided=True,pbrMetallicRoughness=dict(
             baseColorTexture=dict(index=0),metallicFactor=0,roughnessFactor=1))])
raw=json.dumps(doc,separators=(',',':')).encode()
raw+=b' '*(-len(raw)%4)
buf+=b'\0'*(-len(buf)%4)
file=struct.pack('<4s4I',b'glTF',2,28+len(raw)+len(buf),len(raw),0x4e4f534a)+raw+struct.pack('<I4s',len(buf),b'BIN\0')+buf
out=folder/'models'/(hero+'_'+tier+'.glb')
out.write_bytes(file)
print('EXPORT',out.name,len(data),len(ix)//3,len(swatches),len(file))
