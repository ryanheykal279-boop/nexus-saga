from pathlib import Path
p = Path("/workspace/nexus-saga/art/hana/src/lower.py")
s=p.read_text().replace("    # Folding a ridge", "    # Folding a ridge")
s=s.replace("    levels = [\n        (28.1", "    levels = [\n        (28.1")
s=s.replace("(31.8, 12.6, 0.5, 8.9, 8.7), (34.8, 12.3, 0.6, 8.7, 8.6)", "(31.8, 12.6, 0.5, 8.13, 8.22), (34.8, 12.3, 0.6, 8.3, 8.3)")
s=s.replace("0.083 * exp", "0.052 * exp").replace("1.35, 0.15", "1.65, 0.107").replace("1.4, 0.12","1.4, 0.107")
s=s.replace("1.9, 0.085", "1.9, 0.126").replace("2.0, 0.063","2.0, 0.10")
s=s.replace("        width = rx * (1+delta)",'''        delta = max(-0.23,min(0.156,delta))
        width = rx * (1+delta)''')
s=s.replace("        if z >= 56:\n            width, depth = min(width, rx+0.47), min(depth, ry+0.43)",'''        if z >= 56:
            width, depth = min(width, rx+0.47), min(depth, ry+0.43)
            tuck = exp(-((sin(a-0.22+z*0.051)-0.25)/0.19)**2)*exp(-((z-66)/14.6)**2)
            width -= tuck*0.88
            depth -= tuck*1.25''')
s=s.replace('''        return (side*xx, yy, z)''','''            if abs(cos(a)) < 1e-6 and sin(a) < 0:
                xx = 0.0
        return (side*xx, yy, z)''')
s=s.replace('''    _surface("Harem trouser • bias folds", rings, fabric, wrap=False, flip=side<0)''', '''    leg = _surface("Harem trouser • bias folds", rings, fabric, wrap=False, flip=side<0)''')
s=s.replace('''    _surface("Gathered rib knit",cuff,rib)''','''    _surface("Gathered rib knit",cuff,rib,smooth=False)
    return leg''')
s=s.replace('''    for side in (-1,1):
        _cloth(side, fabric, seam, rib)
        _boot(side, masked)''','''    legs = []
    for side in (-1,1):
        legs.append(_cloth(side, fabric, seam, rib))
        _boot(side, masked)
    # Sew the inseams and hip into one continuous animation surface.
    import bpy
    import bmesh
    bm = bmesh.new()
    for leg in legs:
        bm.from_mesh(leg.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=0.0001)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(legs[0].data)
    bm.free()
    bpy.data.objects.remove(legs[1], do_unlink=True)''')
s=s.replace('''            return skin(z, s*(a0+(a1-a0)*u), bias)''','''            return skin(z, s*(a0+(a1-a0)*u), bias)''')
s=s.replace('''[[side_panel(t/18,i/10,0.11) for i in range(11)]
                  for t in range(19)]''','''[[side_panel(t/26,i/12,0.17) for i in range(13)]
                  for t in range(27)]''')
s=s.replace("side_panel(t/20,u,0.15)","side_panel(t/20,u,0.22)").replace("u+0.033,0.2", "u+0.033,0.279")
s=s.replace("        def hole(z,extra=0):",'''        # Dark lace-facing strips and dual rows of stitching.
        def guard(t,u,bias):
            return skin(7.2 + 14.0*t, s*(0.32 + 0.37*u), bias)
        _surface("Boot • lace facing",[[guard(j/20,i/3,0.285) for i in range(4)]
                      for j in range(21)],upper,wrap=False,flip=s<0)
        piping.append([guard(t/25,1,0.31) for t in range(26)])
        for i in range(16):
            stitches.append([guard((i+q)/16,0.8,0.38) for q in (0,0.6)])

        def hole(z,extra=0):''')
s=s.replace("s*0.465,extra+0.17", "s*0.465,extra+0.30").replace("0.39+0.07*s","0.46+0.07*s")
s=s.replace("    # Rolled collar",'''    def heel(t,u,bias):
        a = pi + (u - 0.5)*3.10
        z = 3.4 + t*(7.3 + 2.3*sin(pi*u) - 4.4*(2*u-1)**2)
        return skin(z,a,bias)
    _surface("Boot • heel counter",[[heel(t/10,i/18,0.37) for i in range(19)]
                  for t in range(11)],upper,wrap=False)
    piping.append([heel(1,i/24,0.39) for i in range(25)])
    for i in range(28):
        stitches.append([heel(0.935,(i+q)/28,0.45) for q in (0,0.5)])

    # Rolled collar''')
s=s.replace('''    # The knot sits''','''    # Rounded toe cap seam following a stitched arc over the last.
    def toe(t,bias):
        a = (t-0.5)*2.52
        z = 3.3 + 3.04 * (1 - (t*2-1)**4)
        return skin(z,a,bias)
    piping.append([toe(i/48,0.09) for i in range(49)])
    for i in range(28):
        stitches.append([toe((i+q)/28,0.18) + Vector((0,-0.16,-0.035)) for q in (0,0.5)])

    # The knot sits''')
s=s.replace('''    _cord("Boot • side piping",piping,edge,0.079,4)''','''    _cord("Boot • side piping",piping,edge,0.079,4)''')
p.write_text(s)
