"""Author facial masks in model cm. No input images, projection planes or screen-space decals."""
import bpy
import numpy as np
from mathutils import Vector

# Height and the shadow terminator on the right cheek for three light azimuths.
# Bend around the chin, malar plane, tear duct and eyebrow instead of following
# the geometric nose normal. +X faces viewer right, front is -Y.
LANDMARKS = [
    (145., 1.20, -.30,-2.80), (146.8,.68,-.12,-1.1), (147.4,1.62,.6,-.83),
    (148.5,3.23,1.62,-.32), (150.1,4.72,2.45,-.08), (151.3,5.40,3.55,-.25),
    (152.6,6.38,4.36,-.55), (154.25,6.87,5.05,-.19), (155.30,6.48,4.62,.13),
    (155.9,5.8,2.92,.21), (156.45,5.75,1.36,.37), (157.28,5.91,1.55,.09),
    (158.19,6.25,3.77,-.19), (159.30,6.29,4.57,-.32), (161.8,5.4,3.48,-.61),
    (165.5,4.85,1.53,-1.10), (169.,1.,-.8,-2.),
]


def canvas():
    # UV bounds x[-10,10] and z[145,169], square texels.
    z,x = np.mgrid[0:768,0:640].astype(np.float32)
    return (x+.5)/32-10, (z+.5)/32+145


def store(name, channels):
    height, width = channels[0].shape
    im = bpy.data.images.new(name, width, height, alpha=False, float_buffer=False)
    im.colorspace_settings.name = 'Non-Color'
    raw = np.stack([*channels, np.ones_like(channels[0])], axis=2)
    im.pixels.foreach_set(raw.astype(np.float32).ravel())
    im.update()
    im.pack()
    return im


def signed(x,z,line):
    # Shortest Euclidean distance to a polyline. Keep the sign using its
    # intersection with the horizontal scanline. 0.5 = boundary, 8 cm range.
    d2 = np.full_like(x, 1e4)
    for (a,b),(c,d) in zip(line,line[1:]):
        dx,dz = c-a,d-b
        t = np.clip(((x-a)*dx+(z-b)*dz)/(dx*dx+dz*dz),0,1)
        d2 = np.minimum(d2, (x-a-dx*t)**2 + (z-b-dz*t)**2)
    direction = np.sign(x-np.interp(z,[p[1] for p in line],[p[0] for p in line]))
    return np.clip(.5 + direction*np.sqrt(d2)/16,0,1)


def shape(x,z,pts):
    inside = np.zeros(x.shape,dtype=bool)
    for (a,b),(c,d) in zip(pts,pts[1:]+pts[:1]):
        if b != d:
            inside ^= ((b>z)!=(d>z)) & (x < a+(z-b)*(c-a)/(d-b))
    return inside.astype(np.float32)


def masks():
    x,z = canvas()
    sdf = store('Hana | Signed distances 32 64 92',[
        signed(x,z,[(row[i],row[0]) for row in LANDMARKS]) for i in (1,2,3)])
    # Art-directed graphic accents with deliberately asymmetric hair and a
    # narrow, broken triangle under the nose. A separate symmetric cheek wash.
    nose = shape(x,z,[(-.60,152.08),(-.31,152.22),(.11,152.29),(.32,152.46),
                      (.36,152.41),(.57,152.08),(.14,151.89),(-.11,151.98)])
    fringe = shape(x,z,[(-9,168), (9,168),(9,149),(7.3,153.2),(6.42,155.9),
                        (5.16,157.26),(5.75,156.95),(4.27,159.96),(4.33,159.24),
                        (3.72,161.74),(2.37,161.95),(.91,162.02),(.57,162.02),
                        (-1.65,161.16),(-2.3,160.64),(-3.44,158.98),(-3.20,160.03),
                        (-4.98,157.9),(-4.41,158.18),(-6.79,155.2),(-6.09,155.6),
                        (-7.7,152),(-9,150)])
    blush = np.exp(-((np.abs(x)-4.26)/2.3)**2-((z-154.62)/1.05)**2)
    blush += .52*np.exp(-(x/.9)**2-((z-152.71)/.47)**2)
    tint = store('Hana | Nose fringe cheeks',[nose*.67,fringe*.78,blush])
    # Pigment lines taper at both ends. The face UVs move with the sculpt.
    h = np.zeros_like(x)
    for k in range(6):
        u = (np.abs(x)-3.72-.247*k)/.23
        fall = np.clip(np.sin(np.pi*np.clip(u,0,1)),0,1)
        h = np.maximum(h,np.where(np.abs(z-154.16-.41*u-.073*k)<(.042+.015*(k%2))*fall,1.,0.))
    for side in (-1,1):
        h = np.maximum(h,shape(side*x,z,[(2.25,155.05),(3.23,154.98),
                  (4.07,155.08),(3.32,155.048)]))
    eyelid = shape(np.abs(x),z,[(1.3,156.6),(2.1,157.66),(4.02,158.08),
                              (5.94,158.46),(5.45,156.71),(3.51,156.7),(2.06,156.34)])
    cheek = shape(np.abs(x),z,[(2.42,155.14),(4.11,155.18),(5.51,155.94),
                                (4.43,155.09),(3.79,155.02)])
    pen = store('Hana | Hatching orbital wash accent',[h*.5,eyelid*.76,cheek*.41])
    return sdf,tint,pen


def prepare(face):
    uv = face.data.uv_layers.new(name='FacePlan')
    normals = []
    for v in face.data.vertices:
        x,y,z = v.co
        n = Vector((x/7.8,y/9.,(z-157)/13.5)).normalized()
        # Tilt the normal toward an ellipsoid to tame the bridge and sockets.
        normals.append(v.normal.lerp(n, .82 if y < -3 else .42).normalized())
    for q in face.data.loops:
        x,y,z = face.data.vertices[q.vertex_index].co
        uv.data[q.index].uv = ((x+10)/20,(z-145)/24)
    face.data.normals_split_custom_set_from_vertices(normals)


def occlusion(sun):
    """Ray-test just the major locks onto the FacePlan UV at the three test directions."""
    from mathutils.bvhtree import BVHTree
    graph=bpy.context.evaluated_depsgraph_get()
    face=BVHTree.FromObject(bpy.data.objects['Hana • facial sculpt'],graph)
    fringe=BVHTree.FromObject(bpy.data.objects['Hair Fringe'],graph)
    crown=BVHTree.FromObject(bpy.data.objects['Hair Swept crown'],graph)
    rays=[Vector(v).normalized() for v in sun.values()]
    cast=np.zeros((3,576,480),dtype=np.float32)
    for row in range(118,466):
        for i in range(48,432):
            p=face.ray_cast(((i+.5)/24-10,-18,(row+.5)/24+145),(0,1,0))[0]
            if p is None:
                continue
            for j,direction in enumerate(rays):
                if fringe.ray_cast(p,direction,12)[0] or crown.ray_cast(p,direction,12)[0]:
                    cast[j,row,i]=1.
    return store('Hana | Lock casts key mirror rake',cast)


def throat(obj):
    # Painted planes across the exposed neck. They curve with the visible
    # sternocleidomastoid tendons and stop at the base of the collar.
    uv = obj.data.uv_layers.new(name='FacePlan')
    for q in obj.data.loops:
        x,y,z=obj.data.vertices[q.vertex_index].co
        uv.data[q.index].uv=((x+8)/16,(z-134)/20)
    z,x=np.mgrid[0:640,0:512].astype(np.float32)
    x,z=(x+.5)/32-8,(z+.5)/32+134
    a=np.abs(x)
    # Sparse clavicle marks and a single wash behind the jaw. The lower
    # edge follows the mandible, without mirroring a sharp V onto the throat.
    line=shape(a,z,[(.6,137.63),(1.91,138.34),(4.72,138.94),
                     (2.34,138.18),(1.87,138.12)])*.60
    line+=shape(a,z,[(2.94,140.38),(3.73,143.82),(3.68,142.37)])*.25
    tendon=np.exp(-((a-2.91-.23*(z-140))/.52)**2-((z-141)/2.45)**2)*.24
    plane=np.sqrt((x-.27)**2+.39)
    under=z-(144.23+.46*plane+.33*np.sin(plane*1.2)+.155*x)
    return store('Hana | Clavicles jaw and tendon',[line,np.clip(.5+under/5,0,1),tendon])


def eye_wash():
    """Hand-authored UV shapes. Keep the lash itself on the moving contour."""
    x,z=canvas()
    a=np.abs(x)
    light=shape(a,z,[(2.49,155.22),(3.77,155.25),(4.16,155.37),(3.98,155.21),(3.41,155.16)])
    light+=shape(a,z,[(2.18,157.12),(2.95,157.48),(3.74,157.60),(3.08,157.44)])
    light+=shape(x,z,[(-.20,152.78),(-.11,153.15),(-.07,152.95)])
    line=shape(a,z,[(1.41,156.60),(2.02,157.79),(3.0,158.01),(2.11,157.67)])
    line+=shape(x,z,[(-.77,149.56),(-.13,149.51),(.32,149.55),(-.08,149.46)])
    warmth=np.exp(-((a-5)/2.42)**2-((z-154.49)/1.38)**2)
    return store('Hana | Brush accents',[light,line,warmth])
