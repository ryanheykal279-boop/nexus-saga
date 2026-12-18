extends Node3D
## One vertex-coloured mesh per static prop group, built in local space.
var surface := SurfaceTool.new()
var geometry := MeshInstance3D.new()
var material := StandardMaterial3D.new()

func _init() -> void:
	surface.begin(Mesh.PRIMITIVE_TRIANGLES)
	material.vertex_color_use_as_albedo = true
	material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	material.cull_mode = BaseMaterial3D.CULL_DISABLED
	geometry.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	geometry.material_override = material
	add_child(geometry)

func finish() -> void:
	geometry.mesh = surface.commit()
	surface.clear()

func tri(a: Vector3,b: Vector3,c: Vector3,tint: Color) -> void:
	surface.set_color(tint.srgb_to_linear())
	surface.add_vertex(a)
	surface.add_vertex(b)
	surface.add_vertex(c)

func prism(p: Vector3, r: float, top: float, height: float, tint: Color, sides := 8, yaw := 0.0, ratio := 1.0) -> void:
	var up := p+Vector3.UP*height
	for i in sides:
		var a := Vector2.from_angle(yaw+TAU*i/sides)
		var b := Vector2.from_angle(yaw+TAU*(i+1)/sides)
		var va := Vector3(a.x,0,a.y*ratio)
		var vb := Vector3(b.x,0,b.y*ratio)
		var shade := tint.darkened(0.32+0.19*(a.x+a.y)*0.65)
		tri(p+va*r,p+vb*r,up+va*top,shade)
		if top>0:
			tri(up+va*top,p+vb*r,up+vb*top,shade)
			tri(up,up+va*top,up+vb*top,tint)

func slab(p: Vector3, size: Vector3, tint: Color, yaw := 0.0) -> void:
	var up := Vector3.UP*size.y
	var x := Vector3.RIGHT.rotated(Vector3.UP,-yaw)*size.x*0.5
	var z := Vector3.BACK.rotated(Vector3.UP,-yaw)*size.z*0.5
	var corners := [p-x-z,p+x-z,p+x+z,p-x+z]
	for i in 4:
		var a: Vector3 = corners[i]
		var b: Vector3 = corners[(i+1)%4]
		tri(p+up,a+up,b+up,tint)
		if size.y > 0:
			var side := tint.darkened(0.25+0.08*i)
			tri(a,b,a+up,side)
			tri(a+up,b,b+up,side)

func ring(p: Vector3,r: float,width: float,tint: Color,n := 32) -> void:
	for i in n:
		var a := Vector3.RIGHT.rotated(Vector3.UP,TAU*i/n)
		var b := Vector3.RIGHT.rotated(Vector3.UP,TAU*(i+1)/n)
		tri(p+a*r,p+b*r,p+b*(r-width),tint)
		tri(p+b*(r-width),p+a*(r-width),p+a*r,tint)
