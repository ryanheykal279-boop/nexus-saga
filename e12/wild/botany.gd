extends RefCounted
## Reusable meshes built once per species. All lighting is painted into vertices.
var s := SurfaceTool.new()
var rng := RandomNumberGenerator.new()

func _init() -> void:
	rng.seed = 272575
	reset()

func reset() -> void:
	s.clear()
	s.begin(Mesh.PRIMITIVE_TRIANGLES)

func finish() -> ArrayMesh:
	var mesh := s.commit()
	reset()
	return mesh

func r(low := 0.0, high := 1.0) -> float:
	return rng.randf_range(low, high)

func ray(angle: float) -> Vector3:
	return Vector3(cos(angle),0,sin(angle))

func point(p: Vector3, col: Color, bend := 0.0) -> void:
	s.set_color(col)
	s.set_uv(Vector2(bend,0))
	s.add_vertex(p)

func tri(a: Vector3,b: Vector3,c: Vector3,t: Color) -> void:
	point(a,t)
	point(b,t)
	point(c,t)

func strip(a: Vector3,b: Vector3,c: Vector3,d: Vector3,t: Color,w: Color,flex := 0.0) -> void:
	point(a,t)
	point(b,t)
	point(c,w,flex)
	point(b,t)
	point(d,w,flex)
	point(c,w,flex)

# Faceted, tapering bough or stem with a rim-light.
func limb(a: Vector3,b: Vector3,w: float,k: float,col: Color,n := 5) -> void:
	var axis := (b-a).normalized()
	var u := axis.cross(Vector3.RIGHT).normalized()
	var v := axis.cross(u)
	for i in n:
		var theta := TAU*i/n
		var left := u*cos(theta)+v*sin(theta)
		var right := u*cos(theta+TAU/n)+v*sin(theta+TAU/n)
		var tip := col.darkened(0.2*(1.0+left.x+0.18*left.z))
		strip(a+left*w,a+right*w,b+left*k,b+right*k,tip.darkened(0.38),tip)

# A leaf broadens into a folded keel. Different tip angles expose either side.
func frond(o: Vector3,ang: float,len: float,h: float,w: float,col: Color,flex := 0.0) -> void:
	var v := ray(ang)*len
	var d := ray(ang+PI/2)*w
	var top := o+v+Vector3.UP*h
	var mid := o+v*0.46+Vector3.UP*(h*0.62+len*0.23)
	var base := col.darkened(0.54)
	for j in [-1,1]:
		var shade := col.darkened(0.15 if j==1 else 0.0)
		var edge: Vector3 = mid+j*d-Vector3.UP*(w*0.39)
		point(o,base)
		point(mid,col,flex*0.55)
		point(edge,shade.darkened(0.18),flex*0.55)
		point(mid,col,flex*0.55)
		point(edge,shade.darkened(0.18),flex*0.55)
		point(top,shade.lightened(0.18),flex)

func grass(brush: bool) -> void:
	var n := 8 if brush else 6
	for i in n:
		var a := i*2.4
		var base := ray(a)*r(0.0,0.09)
		var tint := Color("b6eb72").lerp(Color("48c58a"),r()) if brush else Color("8ebd6d")
		if brush:
			frond(base,a,r(0.15,0.44),r(0.44,1.0),r(0.035,0.088),tint.darkened(r(0,0.24)),0.12)
		else:
			var wing := ray(a+PI/2)*0.07
			point(base-wing,tint.darkened(0.57))
			point(base+wing,tint.darkened(0.5))
			point(base+ray(a)*r(0.11,0.58)+Vector3.UP*r(0.43,0.91),tint,0.16)
	if brush:
		var a := r(0,TAU)
		var tip := Vector3.UP*0.92+ray(a)*0.19
		frond(Vector3.ZERO,a,0.19,0.92,0.018,Color("dced9f"))
		limb(tip,tip+Vector3.UP*0.16+ray(a)*0.05,0.039,0.006,Color("fff1ad"),4)

func herb() -> void:
	for i in 13:
		frond(Vector3.ZERO,i*2.4,r(0.2,0.55),r(0.12,0.46),r(0.06,0.13),Color("6cce88").darkened(r(0,0.3)),0.044)

func blossom(col: Color) -> void:
	for j in 4:
		var center := ray(j*2.4)*r(0.1,0.38)+Vector3.UP*r(0.24,0.48)
		limb(Vector3.ZERO,center,0.02,0.011,Color("5c9558"),3)
		for i in 5:
			var petal := center+ray(i*TAU/5)*0.12+Vector3.UP*r(0.02,0.1)
			var d := ray(i*TAU/5+PI/2)*0.058
			point(center,col.darkened(0.36))
			point(petal+d,col)
			point(petal-d,col.lightened(0.36))
		tri(center+Vector3.UP*0.1,center+Vector3.LEFT*0.068,center+Vector3.RIGHT*0.068,Color("fff5b0"))

# A tree crown combines scalloped masses with sprays of leaf highlights.
func tuft(o: Vector3,w: float,col: Color,detail: bool) -> void:
	var n := 8 if detail else 5
	var ring := PackedVector3Array()
	var rim := PackedVector3Array()
	var crown := o+Vector3(-0.15,0.62,-0.13)*w
	for i in n:
		var v := ray(i*TAU/n)*r(0.83,1.17)
		ring.append(o+w*(v+Vector3.UP*r(-0.22,0.16)))
		rim.append(o+w*(v*0.64+Vector3.UP*r(0.28,0.52)))
	for i in n:
		var j := (i+1)%n
		var a := i*TAU/n
		var tone := col.darkened(clampf(0.19+0.17*cos(a-0.52)+r(-0.1,0.09),0,0.42))
		point(o-Vector3.UP*w*0.62,tone.darkened(0.66))
		point(ring[i],tone.darkened(0.28))
		point(ring[j],tone.darkened(0.28))
		strip(ring[i],ring[j],rim[i],rim[j],tone.darkened(0.26),tone)
		point(rim[i],tone)
		point(rim[j],tone)
		point(crown,col.lightened(0.05))
		if detail:
			for k in 3:
				var c := rim[i].lerp(rim[j],k*0.33)
				if k == 0:
					c = ring[i].lerp(rim[i],0.25)
				elif k == 1:
					c = c.lerp(crown,0.55)+Vector3.UP*w*0.07
				var b := a+r(-1.0,1.0)
				var leaf := ray(b)*r(0.22,0.46)*w
				var wing := ray(b+PI/2)*w*r(0.09,0.18)
				var tint := tone.lightened(r(0.01,0.22))
				point(c-leaf*0.23,tone.darkened(0.21))
				point(c+leaf*0.31+wing+Vector3.UP*0.12*w,tint,0.028)
				point(c+leaf+Vector3.UP*r(-0.04,0.26)*w,tint,0.04)

func tree(base: Color,high: Color,detail := true) -> void:
	var bark := Color("836350")
	if not detail:
		# The distant tree line is a cheaper silhouette with no separate leaves.
		for i in 4:
			tuft(ray(i*2.4)*0.57+Vector3.UP*(0.9+0.4*i),r(0.87,1.1),base.lerp(high,i/3.0),false)
		return
	var fork := Vector3(-0.16,0.96,0.03)
	limb(Vector3.DOWN*0.23,fork,0.23,0.13,bark,6)
	for i in 5:
		var d := ray(i*2.4)
		limb(d*0.42-Vector3.UP*0.05,fork*0.49,0.08,0.13,bark,4)
		var tip := fork + d*r(0.5,0.84) + Vector3.UP*r(0.51,1.1)
		limb(fork,tip,0.147,0.059,bark)
		tuft(tip,r(0.51,0.72),base.lerp(high,r(0.05,0.48)),detail)
	for i in 3:
		var d := ray(i*TAU/3+1.2)
		var tip := fork+d*0.4+Vector3.UP*(1.01+i*0.21)
		limb(fork,tip,0.135,0.048,bark)
		tuft(tip,r(0.61,0.81),base.lerp(high,0.56+i*0.2),detail)

# Split slate outcrops with undercut faces, a lit bevel and overhanging moss.
func stone(moss: bool) -> void:
	var n := 8
	var bottom := PackedVector3Array()
	var top := PackedVector3Array()
	var lip := PackedVector3Array()
	for i in n:
		var v := ray((i+r(0.19,0.79))*TAU/n)
		v /= maxf(absf(v.x),absf(v.z))
		bottom.append(v*r(0.79,1.09)-Vector3.UP*0.49)
		top.append(bottom[i]*Vector3(r(0.72,1),0,r(0.75,1.0))+Vector3.UP*r(0.59,0.88))
		lip.append(top[i]*Vector3(0.86,0,0.86)+Vector3.UP*r(0.8,1.0))
	var dark := Color("192d3e")
	var face := Color("638193")
	var crown := Color("a3b4ad") if not moss else Color("628d64")
	for i in n:
		var j := (i+1)%n
		var shade := clampf(0.16+0.29*(top[i]+top[j]).x+r(-0.1,0.1),0,0.53)
		var col := face.darkened(shade)
		strip(bottom[i],bottom[j],top[i],top[j],dark,col)
		strip(top[i],top[j],lip[i],lip[j],col,col.lightened(0.17))
		point(Vector3.UP,crown)
		point(lip[i],crown.darkened(shade*0.35))
		point(lip[j],crown.darkened(shade*0.35))
		if moss:
			var velour := crown.lerp(Color("aecf63"),r(0.1,0.7)).darkened(shade*0.4)
			var a := top[i]*Vector3(1.04,1,1.04)
			var b := top[j]*Vector3(1.04,1,1.04)
			var mid := (a+b)*0.5-Vector3.UP*r(0.03,0.25)
			var anchor := Vector3.UP*1.035
			strip(a,b,lip[i]+Vector3.UP*0.04,lip[j]+Vector3.UP*0.04,crown.darkened(0.36),velour)
			tri(a,b,mid,velour.darkened(0.42))
			tri(lip[i]+Vector3.UP*0.04,lip[j]+Vector3.UP*0.04,anchor,velour)
