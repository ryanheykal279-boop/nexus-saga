extends RefCounted
## Original ornamental props. Each is built once into a single vertex-painted surface.
const GOLD := Color("ffb424")
const LIGHT := Color("fff9aa")
const INK := Color("250d45")
const PLUM := Color("50129e")
const IRIS := Color("9130f4")
const ROSE := Color("e31677")
const PINK := Color("ff46ca")
const WHITE := Color("fff4df")
const RED := Color("ae0035")

var vertices := PackedVector3Array()
var paint := PackedColorArray()

func _tri(a: Vector3,b: Vector3,c: Vector3,tint: Color) -> void:
	vertices.push_back(a)
	vertices.push_back(b)
	vertices.push_back(c)
	for i in 3:
		paint.push_back(tint)

func _panel(a: Vector3,b: Vector3,c: Vector3,d: Vector3,tint: Color) -> void:
	_tri(a,b,c,tint)
	_tri(a,c,d,tint)

func _finish() -> ArrayMesh:
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = vertices
	arrays[Mesh.ARRAY_COLOR] = paint
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
	vertices.clear()
	paint.clear()
	return mesh

func _lit(c: Color,n: Vector3) -> Color:
	var l := n.dot(Vector3(-0.43,0.76,0.49))
	var gloss := n.dot(Vector3(-0.32,0.54,0.78))
	var tint := c.lerp(Color("450677"),clampf(0.28-l*0.46,0,0.53))
	if l>0.35:
		tint = tint.lightened(0.085)
	return tint.lightened(0.4) if gloss>0.965 else tint

func _orb(p: Vector3,r: Vector3,c: Color,n := 10,stripe := false) -> void:
	var prev := PackedVector3Array()
	for j in range(n/2+1):
		var phi := j*TAU/n
		var ring := PackedVector3Array()
		for i in n:
			var a := (i-0.5)*TAU/n + (0.43*sin(phi)-0.4 if stripe else 0.0)
			ring.append(Vector3(sin(a)*sin(phi),cos(phi),cos(a)*sin(phi)))
		if j>0:
			for i in n:
				var normal := (ring[i-1]+ring[i]+prev[i-1]+prev[i]).normalized()
				var col := WHITE if stripe and i%4<2 else c
				_panel(p+prev[i-1]*r,p+prev[i]*r,p+ring[i]*r,p+ring[i-1]*r,_lit(col,normal))
		prev = ring

func _tube(points: Array,radii: Array,colors: Array,n := 12) -> void:
	var prev := PackedVector3Array()
	var axis := Vector3.BACK
	for j in points.size():
		var dir: Vector3 = (points[mini(j+1,points.size()-1)]-points[maxi(j-1,0)]).normalized()
		if absf(axis.dot(dir))>0.99:
			axis = Vector3.UP
		var side := axis.cross(dir).normalized()
		axis = dir.cross(side)
		var ring := PackedVector3Array()
		for i in n:
			var a := i*TAU/n
			ring.append(points[j]+(cos(a)*axis+sin(a)*side)*radii[j])
		if j>0:
			for i in n:
				var normal: Vector3 = (ring[i]+ring[i-1]+prev[i]+prev[i-1]-2*(points[j]+points[j-1])).normalized()
				_panel(prev[i-1],prev[i],ring[i],ring[i-1],_lit(colors[(j-1)%colors.size()],normal))
		prev = ring

func _head(x: float,y: float,offset := 0.0) -> Vector3:
	return Vector3(x,y+1.02,0.54+sqrt(maxf(0.0,0.66*0.66-x*x-y*y))+offset)

func clown() -> ArrayMesh:
	_orb(Vector3(0,-0.28,0),Vector3(1.26,1.21,1.13),ROSE,32,true)
	for i in 8:
		var a := (i-5)*0.2
		var b := a+0.2
		var p := Vector3(0,1.21*sin(a)-0.28,1.13*cos(a)+0.03)
		var q := Vector3(0,1.21*sin(b)-0.28,1.13*cos(b)+0.03)
		var w := Vector3.RIGHT*0.14
		_panel(p-w,p+w,q+w,q-w,INK)
		for edge in [w,-w]:
			_panel(p+edge,p+edge*1.24,q+edge*1.24,q+edge,GOLD)
		if i%2==1:
			_orb(p,Vector3.ONE*0.095,GOLD)
	for s in [-1.0,1.0]:
		_orb(Vector3(s*0.52,-1.34,0.34),Vector3(0.4,0.29,0.46),INK)
		_orb(Vector3(s*0.72,-1.39,0.62),Vector3(0.37,0.25,0.37),PLUM)
		_orb(Vector3(s*0.92,-1.29,0.89),Vector3.ONE*0.125,GOLD)
		_tube([Vector3(0.8*s,0.23,0.13),Vector3(1.28*s,0.3,0.27),Vector3(1.52*s,0.64,0.42),Vector3(1.57*s,0.73,0.44)],
			[0.4,0.34,0.23,0.27],[PLUM,IRIS,GOLD])
		_orb(Vector3(1.64*s,0.9,0.47),Vector3.ONE*0.26,WHITE)
		for k in 4:
			_orb(Vector3((1.42+k*0.13)*s,1.08-0.025*k,0.62),Vector3(0.093,0.14,0.12),WHITE,8)
		_orb(Vector3(1.43*s,0.92,0.7),Vector3(0.17,0.1,0.1),WHITE)
	# Pleated collar and white mane.
	for i in 18:
		var a := i*TAU/18
		_orb(Vector3(0.73*sin(a),0.54-0.17*cos(a),0.42+0.59*cos(a)),Vector3(0.19,0.21,0.21),WHITE,8)
		_orb(Vector3(0.66*sin(a),1+0.58*cos(a),0.47),Vector3.ONE*(0.2+0.05*(i%2)),WHITE,8)
	_orb(_head(0,0,-0.66),Vector3.ONE*0.66,WHITE,24)
	for s in [-1.0,1.0]:
		var a := _head(s*0.095,0.14,0.025)
		var b := _head(s*0.26,0.37,0.025)
		var c := _head(s*0.42,0.23,0.025)
		var d := _head(s*0.275,-0.055,0.025)
		_panel(a,b,c,d,INK)
		_tri(_head(s*0.05,0.09,0.05),_head(s*0.44,0.245,0.05),_head(s*0.29,0.07,0.05),GOLD)
		_orb(_head(s*0.255,0.14,0.05),Vector3(0.022,0.067,0.028),RED,8)
		_orb(_head(s*0.464,-0.01),Vector3.ONE*0.093,ROSE)
		_tube([Vector3(s*0.01,1.46,0.44),Vector3(s*0.39,1.76,0.44),Vector3(s*0.7,1.96,0.47),
			Vector3(1.02*s,2.01,0.5),Vector3(1.19*s,1.87,0.56),Vector3(1.27*s,1.6,0.59)],
			[0.48,0.39,0.27,0.17,0.12,0.036],[IRIS,PLUM,IRIS,PLUM,GOLD] if s>0 else [PLUM,IRIS,ROSE,PLUM,GOLD])
		_orb(Vector3(1.27*s,1.54,0.59),Vector3.ONE*0.16,GOLD)
		_orb(Vector3(1.24*s,1.6,0.71),Vector3.ONE*0.05,LIGHT,8)
	# A curved, painted grin follows the surface of the mask.
	for i in range(-6,6):
		var a := i/6.0
		var b := (i+1)/6.0
		var x := a*0.46
		var y := b*0.46
		_panel(_head(x,0.24*a*a-0.21,0.035),_head(y,0.24*b*b-0.21,0.035),
			_head(y,0.47*b*b-0.49,0.035),_head(x,0.47*a*a-0.49,0.035),RED)
		_panel(_head(x,0.238*a*a-0.24,0.05),_head(y,0.238*b*b-0.24,0.05),
			_head(y,0.42*b*b-0.445,0.05),_head(x,0.42*a*a-0.445,0.05),INK)
		_panel(_head(x+0.007,0.21*a*a-0.257,0.06),_head(y-0.007,0.21*b*b-0.257,0.06),
			_head(y-0.009,0.345*b*b-0.392,0.06),_head(x+0.009,0.345*a*a-0.392,0.06),WHITE)
	_orb(_head(0,-0.03,0.02),Vector3.ONE*0.151,RED,14)
	_orb(_head(-0.045,0.018,0.153),Vector3.ONE*0.035,WHITE)
	_tube([Vector3(0,1.38,0.48),Vector3(0,1.48,0.48),Vector3(0,1.55,0.48)],[0.64,0.68,0.65],[GOLD,PLUM],20)
	_orb(_head(0,0.438,0.1),Vector3(0.102,0.15,0.104),GOLD,6)
	return _finish()

func horn() -> ArrayMesh:
	# Bell faces +X. Concentric insets make the dark purple interior visible.
	var path := []
	for x in [-0.65,-0.55,-0.47,-0.31,0.21,0.26,0.54,0.73,0.83,0.85,0.78,0.54,0.29]:
		path.push_back(Vector3.RIGHT*x)
	_tube(path,[0.09,0.18,0.12,0.16,0.22,0.26,0.35,0.54,0.56,0.47,0.43,0.25,0.0],
		[GOLD,LIGHT,GOLD,PLUM,GOLD,IRIS,PLUM,GOLD,LIGHT,GOLD,IRIS,INK],24)
	_orb(Vector3(-0.76,0,0),Vector3.ONE*0.26,ROSE,12)
	_tube([Vector3(-0.35,-0.04,0),Vector3(-0.28,-0.35,0),Vector3(-0.17,-0.42,0),Vector3(0.04,-0.41,0),Vector3(0.17,-0.11,0)],[0.061,0.058,0.059,0.059,0.064],[GOLD])
	for s in [-1,1]:
		_panel(Vector3(-0.23,0,s*0.21),Vector3(-0.06,0.16,s*0.15),Vector3(0.124,0,s*0.24),Vector3(-0.06,-0.16,s*0.15),LIGHT)
		_orb(Vector3(0.62,0,s*0.425),Vector3(0.11,0.15,0.07),GOLD,6)
		for side in [-1,1]:
			_tri(Vector3(0.62,0.03,s*0.49),Vector3(0.62+0.13*side,0.13,s*0.49),Vector3(0.62+0.12*side,-0.1,s*0.49),INK)
	return _finish()

func crown() -> ArrayMesh:
	_tube([Vector3.UP*0.02,Vector3.UP*0.09,Vector3.UP*0.14,Vector3.UP*0.24,Vector3.UP*0.3],
		[0.44,0.49,0.48,0.55,0.55],[GOLD,PLUM,ROSE,GOLD],24)
	for i in 6:
		var a := i*TAU/6
		var top := Vector3(sin(a)*0.8,0.99,cos(a)*0.8)
		var mid := Vector3(sin(a)*0.56,0.26,cos(a)*0.56)
		for side in [-1,1]:
			var b: float = a+side*PI/6
			var p := Vector3(0.55*sin(b),0.28,0.55*cos(b))
			_tri(p,top,mid,PINK if side>0 else PLUM)
			_tube([p,top],[0.042,0.015],[GOLD],5)
		_orb(mid*1.04,Vector3(0.09,0.152,0.09),LIGHT,6)
		_orb(top,Vector3(0.122,0.16,0.122),GOLD,6)
	return _finish()
