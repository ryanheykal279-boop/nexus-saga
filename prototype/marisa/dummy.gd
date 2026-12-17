extends Node3D
## Training automaton with a floating mask, a bell and two articulated gauntlets.
const INK := "261834"
const RED := "bb2245"
const GOLD := "ffbd67"
const PALE := "fff0d4"
var body := Node3D.new()
var fists := []

func part(mesh: PrimitiveMesh, color: String, at: Vector3, size: Vector3) -> MeshInstance3D:
	var obj := MeshInstance3D.new()
	var mat := ShaderMaterial.new()
	mat.shader=preload("res://prototype/marisa/dummy.gdshader")
	var c := Color(color)
	mat.set_shader_parameter("tint",Vector3(c.r,c.g,c.b))
	mesh.material=mat
	obj.mesh=mesh
	obj.position=at
	obj.scale=size
	body.add_child(obj)
	return obj

func orb(color: String, at: Vector3, size: Vector3) -> MeshInstance3D:
	var sphere := SphereMesh.new()
	sphere.radial_segments=12
	sphere.rings=6
	return part(sphere,color,at,size)

func band(color: String, y: float, r: float, h: float, taper: float) -> MeshInstance3D:
	var cylinder := CylinderMesh.new()
	cylinder.radial_segments=12
	cylinder.top_radius=r*taper
	cylinder.bottom_radius=r
	cylinder.height=h
	return part(cylinder,color,Vector3.UP*y,Vector3.ONE)

func _ready() -> void:
	add_child(body)
	band(INK,0.27,0.34,0.5,0.48)
	band(GOLD,0.18,0.30,0.05,0.93)
	band(RED,0.57,0.32,0.56,1.36)
	band(GOLD,0.36,0.35,0.053,1.05)
	band(INK,0.75,0.43,0.18,1.12)
	band(GOLD,0.83,0.48,0.06,1.03)
	orb(PALE,Vector3(0,1.16,0),Vector3(0.88,0.79,0.76))
	orb(INK,Vector3(0,1.19,0.22),Vector3(0.88,0.46,0.45))
	band(RED,1.48,0.46,0.22,0.57)
	band(GOLD,1.395,0.48,0.064,1.0)
	band(INK,1.61,0.26,0.05,0.82)
	orb(GOLD,Vector3(0,1.72,0),Vector3.ONE*0.2)
	for side in [-1.0,1.0]:
		orb("ff5e77",Vector3(0.154*side,1.203,0.429),Vector3(0.142,0.074,0.065)).rotation.z=side*0.44
		orb(GOLD,Vector3(side*0.44,1.18,0),Vector3(0.16,0.29,0.26))
		orb(GOLD,Vector3(side*0.5,0.76,0),Vector3(0.3,0.38,0.32))
		fists.append(orb(INK,Vector3(side*0.54,0.6,0.175),Vector3(0.37,0.45,0.39)))
	part(BoxMesh.new(),GOLD,Vector3(0,0.61,0.405),Vector3(0.19,0.19,0.08)).rotation.z=PI/4
	part(BoxMesh.new(),INK,Vector3(0,0.61,0.45),Vector3(0.115,0.115,0.04)).rotation.z=PI/4

func pose(d: Dictionary, game) -> void:
	visible=game.visible_enemy(d)
	var phase: float = game.tick/13.0+d.id
	var air: float = maxf(0,d.until.get("air",0)-game.tick)/90.0
	position=Vector3(d.p.x,0.065+sin(air*PI)*1.55,d.p.y)
	var goal: Vector2 = game.pos if game.mirror.is_empty() else game.mirror.p
	rotation.y=clampf(atan2(goal.x-d.p.x,goal.y-d.p.y),-0.46,0.73)
	body.position.y=sin(phase)*0.042
	body.rotation.z=0.22*sin(phase*2.0) if game.active(d,"stun") else 0.0
	fists[0].position.z=0.48 if d.next_hit-game.tick>44 else 0.175
