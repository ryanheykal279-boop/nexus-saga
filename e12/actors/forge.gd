extends RefCounted
## Faceted geometry shared by all instances of each model. Horizontal sections
## follow a bent centreline so the same tool makes horns, blades and masonry.
const INK = Color("101322")
const ROCK = Color("253049")
const STONE = Color("495976")
const SLATE = Color("7f92ae")
const IVORY = Color("fff3ce")
const PEARL = Color("d2e4f1")
const COPPER = Color("884125")
const GOLD = Color("e89b43")
const BRASS = Color("ffcd6d")
const EDGE = Color("fff4b1")
const SHADOW = Color(0,0,0,0.13)
const MID = Color(0,0,0,0.38)
const HUE = Color(0,0,0,0.53)
const LIGHT = Color(0,0,0,0.82)
const HOT = Color(0,0,0,1.0)
const Y = Vector3.UP
const X = Vector3.RIGHT
const Z = Vector3.BACK
const O = Vector3.ZERO

var surface := SurfaceTool.new()
var frame := Transform3D.IDENTITY

func _init() -> void:
	surface.begin(Mesh.PRIMITIVE_TRIANGLES)

func finish() -> ArrayMesh:
	return surface.commit()

func radial(a: float, r: float, h: float) -> Vector3:
	return Vector3(sin(a)*r,h,cos(a)*r)

func place(p: Vector3, yaw := 0.0) -> void:
	frame = Transform3D(Basis(Y,yaw),p)

func tint(c: Color) -> void:
	var custom := c.r==0 and c.g==0 and c.b==0
	var metal := c in [GOLD,BRASS,EDGE,PEARL,COPPER]
	var glow := custom and c.a>0.67
	surface.set_color(Color(c,1.0))
	surface.set_uv(Vector2(c.a if custom else 0.0, 2.0 if glow else (1.0 if metal else 0.0)))

func face(a: Vector3,b: Vector3,c: Vector3,t: Color,upper: Color) -> void:
	var n := (b-a).cross(c-a)
	if n.length_squared()<0.0000000001:
		return
	surface.set_normal(frame.basis*n.normalized())
	tint(t)
	surface.add_vertex(frame*a)
	surface.add_vertex(frame*b)
	tint(upper)
	surface.add_vertex(frame*c)

func triangle(a: Vector3,b: Vector3,c: Vector3,t: Color) -> void:
	face(a,b,c,t,t)

# Tapered tube with elliptical cross section, axis running from p to q.
# Pass a fixed pole for deltoids, horn segments or bevels to keep seams aligned.
func tube(p: Vector3,q: Vector3,r: float,top: float,t: Color,n := 6,depth := 1.0,
		upper := Color.TRANSPARENT,pole := Vector3.ZERO,phase := 0.0) -> void:
	var axis := p.direction_to(q) if pole.is_zero_approx() else pole
	var u := X if absf(axis.x)<0.96 else Z
	var v := axis.cross(u).normalized()
	u = v.cross(axis)
	var h := t if upper==Color.TRANSPARENT else upper
	for i in n:
		var a := phase+TAU*i/n
		var b := phase+TAU*(i+1)/n
		var k := u*cos(a)+v*sin(a)*depth
		var l := u*cos(b)+v*sin(b)*depth
		if r>0:
			face(p+k*r,p+l*r,q+k*top,t,h)
			triangle(p,p+l*r,p+k*r,t)
		if top>0:
			face(q+l*top,q+k*top,p+l*r,h,t)
			triangle(q,q+k*top,q+l*top,h)

func column(lo: float,hi: float,r: float,s: float,t: Color,n := 8,upper := Color.TRANSPARENT) -> void:
	tube(Y*lo,Y*hi,r,s,t,n,1.0,upper,Y,PI/n)

func lozenge(p: Vector3, r: float, bottom: float, top: float, t: Color, h: Color, n:=5, depth:=1.0) -> void:
	tube(p-Y*bottom,p,0,r,t,n,depth,h)
	tube(p,p+Y*top,r,0,h,n,depth,t)

# A cut gem with individually coloured facets and bright internal facets.
func jewel(p: Vector3,r: float,low: float,high: float,n := 6) -> void:
	for i in n:
		var a := p+radial(TAU*i/n,r,0.0)
		var b := p+radial(TAU*(i+1)/n,r,0.0)
		var s := p+radial(TAU*(i+0.5)/n,r*0.89,high*.27)
		var shine: Color = [MID,LIGHT,HUE,HOT,HUE,LIGHT][i%6]
		face(p-Y*low,b,a,SHADOW,shine)
		face(a,b,s,shine,HOT)
		face(a,s,p+Y*high,shine,LIGHT)
		face(s,b,p+Y*high,HUE,HOT)

func band(p: Vector3, radius: float, width: float, t: Color, tilt:=0.0,n:=32) -> void:
	for i in n:
		var d := radial(TAU*i/n,1,0).rotated(X,tilt)
		var e := radial(TAU*(i+1)/n,1,0).rotated(X,tilt)
		var a := p+d*radius
		var b := p+e*radius
		triangle(a,b,a-d*width,t)
		triangle(a-d*width,b,b-e*width,t)
