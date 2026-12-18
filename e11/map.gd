extends "res://e11/sculpt.gd"
var rng := RandomNumberGenerator.new()
const STONE = Color("799196")
const EDGE = Color("344e59")
const GOLD = Color("ecc88a")

func at(p: Vector2, y := 0.0) -> Vector3:
	return Vector3(p.x,y,p.y)

func road(a: Vector2,b: Vector2) -> void:
	var d := b-a
	var normal := d.normalized().orthogonal()
	var angle := d.angle()
	var count := ceili(d.length()/1.6)
	var step := d.length()/count
	slab(at((a+b)*0.5,0.016),Vector3(d.length(),0,5.7),EDGE,angle)
	for i in count:
		var p := a+d*(i+0.5)/count
		var bridge := absf(p.x)<3.3
		for j in [-1,0,1]:
			var tint := Color("b49978") if bridge else STONE
			slab(at(p+normal*1.82*j,0.025),Vector3(step-0.026,0,1.79),tint.darkened(rng.randf_range(0.0,0.09)),angle)
		for s in [-1,1]:
			slab(at(p+normal*2.75*s,0.03),Vector3(step-0.06,0.09,0.19),GOLD if bridge else Color("adc1ac"),angle)
		if i%4==2:
			ring(at(p,0.033),0.46,0.06,Color("b7c5ae"),4)
			prism(at(p,0.035),0.19,0.19,0.01,GOLD,4)

func grove(p: Vector2, h: float) -> void:
	prism(at(p),0.28,0.18,0.6*h,Color("77574c"),6)
	for i in 3:
		prism(at(p,(0.22+i*0.2)*h),h*(0.4-i*0.07),0.06,h*0.45,
			[Color("19635d"),Color("2b9380"),Color("71b584")][i],7,i*0.7)

func build(field) -> void:
	rng.seed = 1117
	var terrain := MeshInstance3D.new()
	var mesh := PlaneMesh.new()
	mesh.size = Vector2(138,102)
	terrain.mesh = mesh
	var shader := ShaderMaterial.new()
	shader.shader = preload("res://e11/ground.gdshader")
	terrain.material_override = shader
	add_child(terrain)
	for path in field.lanes:
		for i in range(1,path.size()):
			road(path[i-1],path[i])
			if i < path.size()-1:
				prism(at(path[i],0.012),2.85,2.85,0.008,STONE,12)
	for rect in field.walls:
		var center: Vector2 = rect.get_center()
		var along := Vector2.RIGHT if rect.size.x > rect.size.y else Vector2.DOWN
		var n := int(maxf(rect.size.x,rect.size.y))
		for i in n:
			var p := center + along*(i-0.5*(n-1))
			var h := rng.randf_range(0.85,1.42)
			prism(at(p),1.08,0.82,h,Color("63758b"),6,0.4)
			prism(at(p,h),0.82,0.7,0.17,Color("779a83"),6,0.4)
			if i%4==1:
				grove(p,2.5)
	for b in field.bushes:
		ring(at(b,0.022),field.BRUSH_RADIUS,0.055,Color("91c781"))
		for i in 58:
			var p: Vector2 = b+Vector2.from_angle(i*2.4)*sqrt(i/58.0)*1.87
			prism(at(p),0.37,0.05,rng.randf_range(0.45,1.0),Color("94c85e").darkened(rng.randf()*0.35),4,i)
	for x in range(-44,45,2):
		for s in [-1,1]:
			grove(Vector2(x,29*s),rng.randf_range(2,4))
	for z in range(-28,29,2):
		for s in [-1,1]:
			grove(Vector2(43*s,z),rng.randf_range(2,4))
	for s in [-1,1]:
		var p := Vector2(35*s,0)
		var c := Color("4bcbff") if s<0 else Color("fa6873")
		prism(at(p,0.046),6.48,6.48,0.015,Color("425872"),16)
		for r in [2.4,4.8,6.28]:
			ring(at(p,0.066),r,0.09,c,32)
		for i in 16:
			var v := Vector2.from_angle(i*PI/8)
			slab(at(p+v*5.51,0.07),Vector3(0.55,0,0.55),GOLD if i%4==0 else c,i*PI/8+PI/4)
		ring(at(p+Vector2(s*3,0),0.08),1.22,0.08,GOLD)
		for y in [-22,0,22]:
			var t := Vector2(s*(18 if y==0 else 21),y)
			prism(at(t,0.046),2.1,2.1,0.016,EDGE,8)
			ring(at(t,0.067),1.95,0.09,c,8)
	for camp in field.camps:
		var pos: Vector2 = camp[0]
		var rad := 3.5 if camp[1]=="guardian" else 2.4
		prism(at(pos,0.025),rad,rad,0.01,Color("465763"),12)
		ring(at(pos,0.04),rad,0.08,Color("e5ac71"),12)
		ring(at(pos,0.044),rad*0.75,0.05,Color("9a8585"),6)
	finish()
