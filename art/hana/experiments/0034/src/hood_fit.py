"""Shape the existing lined hood and pressed face plate in centimetres."""
from math import exp
import bpy


def _fit(p):
    # One spatial field carries the shell, lining, welts and brush strokes.
    x, y, z = p
    g = lambda t: exp(-t*t)
    side = x/11
    brim = g((y+15)/6.3)*g((z-160)/5)
    peak = g((x-1.45)/3.6) * brim
    crown = g((z-166)/5.6)*g((y+3)/11)
    # Sweep the apex over the right shoulder, dip one side of the lip,
    # then pull the cloth in above the temple.
    dx = 1.14*brim - .84*crown - .052*x*crown
    dy = -1.57*peak - .43*brim
    dz = .58*peak + (.94*side-.62)*brim + .36*crown
    # Bias roll folds beneath the cheek opening and returns to the nape.
    roll = z - 149.3 - .39*y + .6*side
    tuck = g((y-1)/8.6)*(1.04*g(roll/1.25)-.69*g((roll-1.75)/1.16))
    dx += side*(tuck + .91*g((z-147.8)/1.55)*g((y+4)/4.8))
    dy -= .74*g((z-148.3)/2.3)*g((y+4)/3)
    # Lift the flared lower corner above the stand collar and let a
    # narrow fold run back diagonally from each side of the visor.
    dart = z - 157.5 - .54*(y+7) + side*.58
    pleat = (.47*g(dart/.95)-.29*g((dart+1.19)/.89))*g((y+5)/4.2)*(.22+.78*min(1.,max(0.,-y/3)))
    dx += side*(pleat + 1.06*g((z-148.4)/2.25)*g((y+3)/5.8))
    dz += .49*pleat
    return x+dx, y+dy, z+dz


def _plate(mesh):
    # Preserve the core's centreline and the original shared metal returns.
    assert len(mesh.vertices) == 20*21
    for column in range(21):
        center = sum(mesh.vertices[21*r+column].co.z for r in (12,13))*.5
        for row in range(20):
            p = mesh.vertices[21*row+column].co
            if row < 9:
                tip = exp(-(p.x/3.7)**2)
                p.z -= (.63*tip+.12)*max(0,1-(p.z-146)/6.6)
                p.y -= .49*tip*exp(-((p.z-147)/4.5)**2)
                p.x *= 1.055 if row<5 else 1.027
                if abs(column-10)==1:
                    p.x *= .77
            elif row <= 16:
                p.z = center+(p.z-center)*(.75+.14*exp(-(p.x/1.8)**2))
    mesh.update()


def refine():
    # Fabric coordinates in grid steps from the brim, kept separate
    # from the lining. The seam at the nape shares its final row.
    shell = bpy.data.objects['Cowl | bias-cut outer and lining'].data
    uv = shell.uv_layers.new(name='CowlBias')
    for f in shell.polygons:
        if f.material_index == 0:
            for i in f.loop_indices:
                row,col = divmod(shell.loops[i].vertex_index,61)
                uv.data[i].uv = (col,row)
    _plate(bpy.data.objects['Mask | pressed jaw and recessed visor'].data)
    for obj in bpy.context.scene.objects:
        if not obj.name.startswith(('Cowl |', 'Fold • brush / Cowl')):
            continue
        if obj.type == 'MESH':
            for v in obj.data.vertices:
                v.co = _fit(v.co)
            obj.data.update()
        elif obj.type == 'CURVE':
            for s in obj.data.splines:
                for point in s.bezier_points:
                    point.co = _fit(point.co)
    bpy.context.view_layer.update()
