extends Node3D
## Reuse a bounded batch of mesh instances for ordnance, wisps and debris.
const Forge = preload("res://e12/actors/forge.gd")
const Terrain = preload("res://e12/terrain.gd")
const MIST = preload("res://e12/actors/mist.gdshader")
const LIMIT = 192
const Y = Vector3.UP
const Z = Vector3.BACK
# In compatibility mode, shared mesh/material pairs still cost one draw per
# MeshInstance3D. Keep one transform stream per visible team and part.
class Instances extends MultiMeshInstance3D:
	var used := 0
	func _init(shape: Mesh, paint: Material, limit: int) -> void:
		multimesh = MultiMesh.new()
		multimesh.transform_format = MultiMesh.TRANSFORM_3D
		multimesh.mesh = shape
		multimesh.instance_count = limit
		multimesh.visible_instance_count = 0
		material_override = paint
		cast_shadow = SHADOW_CASTING_SETTING_OFF

	func submit(pose: Transform3D) -> void:
		multimesh.set_instance_transform(used,pose)
		used += 1

	func commit() -> void:
		if multimesh.visible_instance_count != used:
			multimesh.visible_instance_count = used

var parts := [{},{}]
var groups: Array[Instances] = []
var contacts: Instances
var _recycled: Array[Dictionary] = []
var _half := Vector2.ZERO
var _camera := Vector3.ZERO

func part(team: int, shape: Mesh) -> Instances:
	if not parts[team].has(shape):
		# Both boots share the same stream. Above capacity the actor
		# uses its own meshes instead of losing a part of its silhouette.
		var bucket := Instances.new(shape,dyes[team],64)
		add_child(bucket)
		parts[team][shape] = bucket
		groups.append(bucket)
	return parts[team][shape]

func on_screen(point: Vector3, margin: float) -> bool:
	var offset := point-_camera
	return absf(view_basis.x.dot(offset)) < _half.x+margin and absf(view_basis.y.dot(offset)) < _half.y+margin

var pool: Array[MeshInstance3D] = []
var active := 0
var debris := []
var beam: Mesh
var spark: Mesh
var rubble: Mesh
var stamp: Mesh
var pulse: Mesh
var soft: Mesh
var ground: Mesh
var glows := []
var dyes := []
var shade: Material
var flash: StandardMaterial3D
var dim: StandardMaterial3D
var view_basis: Basis
var focus := Vector2.ZERO
var reach := Vector2(26,16)

func fog(tint: Color) -> ShaderMaterial:
	var mat := ShaderMaterial.new()
	mat.shader = MIST
	mat.set_shader_parameter("tint",tint)
	return mat

func accent(alpha: float) -> StandardMaterial3D:
	var mat := StandardMaterial3D.new()
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	mat.albedo_color = Color(1,.83,.61,alpha)
	mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	return mat

func setup(materials: Array) -> void:
	dyes = materials
	for c in [Color("43eeff"),Color("ff6044"),Color("eb57ff")]:
		glows.append(fog(Color(c,.46)))
	shade = fog(Color(.024,.022,.097,.69))
	flash = accent(.46)
	dim = accent(.18)
	soft = QuadMesh.new()
	ground = PlaneMesh.new()
	contacts = Instances.new(ground,shade,LIMIT)
	add_child(contacts)
	var f := Forge.new()
	f.tube(Vector3.ZERO,Z,.077,.042,f.LIGHT,5,1,f.HOT)
	f.tube(Vector3.UP*.088,Z+Y*.088,.015,.002,f.HUE,4)
	f.tube(-Y*.088,Z-Y*.088,.016,.005,f.HUE,4)
	beam = f.finish()
	f = Forge.new()
	f.jewel(Vector3.ZERO,.11,.29,.29,4)
	spark = f.finish()
	f = Forge.new()
	f.tube(-Y*.21,Y*.18,.164,.086,f.ROCK,5,.61,f.BRASS)
	rubble = f.finish()
	f = Forge.new()
	f.band(Vector3.ZERO,1.0,.085,f.LIGHT,0,24)
	for i in 4:
		f.place(f.radial(i*PI/2,1,0),i*PI/2)
		f.triangle(Vector3.RIGHT*.13,Vector3.LEFT*.13,-Z*.29,f.HOT)
	stamp = f.finish()
	f = Forge.new()
	for i in 7:
		var a := TAU*i/7
		f.tube(Vector3.ZERO,f.radial(a,.51,sin(a*2)*.24),.074,0,f.HOT,4,1,f.LIGHT)
	pulse = f.finish()

func take(mesh: Mesh, mat: Material, at: Vector3, size: float, axes := Basis.IDENTITY) -> void:
	if size<=.002 or active>=LIMIT:
		return
	if active==pool.size():
		var item := MeshInstance3D.new()
		item.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(item)
		pool.append(item)
	var n := pool[active]
	if n.mesh!=mesh:
		n.mesh = mesh
	if n.material_override!=mat:
		n.material_override = mat
	n.transform = Transform3D(axes.scaled(Vector3.ONE*size),at)
	n.visible = true
	active += 1

func begin(cam: Camera3D, dt: float) -> void:
	for group in groups:
		group.used = 0
	contacts.used = 0
	view_basis = cam.basis
	_camera = cam.position
	var center := cam.position-cam.basis.z*(cam.position.y/cam.basis.z.y)
	focus = Vector2(center.x,center.z)
	var screen := cam.get_viewport().get_visible_rect().size
	_half = screen * (cam.size*0.5/maxf(1,screen.y))
	reach = _half * Vector2(1.04,1.48)+Vector2(4,5)
	active = 0
	for i in range(debris.size()-1,-1,-1):
		var e: Dictionary = debris[i]
		e.age += dt
		var t: float = e.age/(.89 if e.heavy else .47)
		if t>1:
			debris.remove_at(i)
			_recycled.append(e)
			continue
		var scale: float = e.scale*(1-smoothstep(.48,1.0,t))
		for j in (14 if e.heavy else 6):
			var a := Vector2.from_angle(j*2.42)
			var v: Vector2 = a*t*e.scale*(1.3+.37*(j%4))
			var lift: float = e.scale*t*(4.3+j%4-8*t)
			var q: Vector3 = e.p+Vector3(v.x,lift,v.y)
			q.y = maxf(e.floor+.09,q.y)
			take(rubble if e.heavy and j%2 else spark,dyes[e.team],q,scale,Basis.from_euler(Vector3(t*9,j,t*7)))
		glow(e.p,e.team,2.3*scale*(1-t))

func finish() -> void:
	for group in groups:
		group.commit()
	contacts.commit()
	contacts.used = 0
	for i in range(active,pool.size()):
		if not pool[i].visible:
			break
		pool[i].visible = false

func in_view(p: Vector2) -> bool:
	return absf(p.x-focus.x)<reach.x and absf(p.y-focus.y)<reach.y

func disintegrate(p: Vector3,y: float,team: int,kind: String) -> void:
	if debris.size()>=16 or not in_view(Vector2(p.x,p.z)):
		return
	var piece: Dictionary = {} if _recycled.is_empty() else _recycled.pop_back()
	piece.p = p
	piece.floor = y
	piece.age = 0.0
	piece.team = team
	piece.heavy = kind=="tower"
	piece.scale = 1.46 if kind in ["tower","guardian"] else .69
	debris.append(piece)

func glow(p: Vector3,team: int,size: float) -> void:
	take(soft,glows[team],p,size,view_basis)

func contact(point: Vector3, r: float) -> void:
	var axes := Basis(Y,.78).scaled_local(Vector3(.83,1,1.42))
	var center := point+Vector3(.33*r,.083,.31*r)
	if not on_screen(center,r*2.5):
		return
	if contacts.used < LIMIT:
		contacts.submit(Transform3D(axes.scaled(Vector3.ONE*r*1.49),center))
	else:
		take(ground,shade,center,r*1.49,axes)

func line(start: Vector3, end: Vector3, team: int, size: float) -> void:
	var d := end-start
	if d.length_squared()<.002:
		return
	var basis := Basis(Quaternion(Z,d.normalized()))
	take(beam,dyes[team],start,1.,basis.scaled_local(Vector3(size,size,d.length())))

func attack(u: Dictionary, origin: Vector3) -> void:
	var t: float = u.windup
	if t<=0.0:
		return
	var floor_y := Terrain.height(u.aim_at)
	var target := Vector3(u.aim_at.x,floor_y+.68,u.aim_at.y)
	if u.kind=="tower":
		glow(origin+view_basis.z*.55,u.team,.8+t)
		line(origin,target,u.team,.07+.27*t)
	elif u.kind in ["ranged","siege"]:
		var siege: bool = u.kind=="siege"
		if siege:
			take(stamp,dyes[u.team],target-Y*.586,.87-.25*t,Basis(Y,t))
		var arc := 1.89 if siege else .36
		var q := origin.lerp(target,t)+Y*arc*sin(t*PI)
		var trail := maxf(0,t-.16)
		line(origin.lerp(target,trail)+Y*arc*sin(trail*PI),q,u.team,1.39 if siege else .72)
		glow(q,u.team,1.02 if siege else .54)
		take(spark,dyes[u.team],q,1.56 if siege else .84,Basis(Y,t*6))

func impact(events: Array, actors: Dictionary) -> void:
	for e in events:
		if e.kind not in ["turret","bolt","beam","claw"] or not in_view(e.p):
			continue
		if e.code not in ["tower","melee","ranged","siege","guardian","elite","wisp"]:
			continue
		var t: float = (.36-e.time)/.24
		if t>=1:
			continue
		var q := Vector3(e.p.x,Terrain.height(e.p)+.69,e.p.y)
		var s := 1.0-t
		var a = actors.get(e.attacker)
		if a and not a.visible:
			continue
		if e.code=="tower" and a:
			var pos: Vector3 = a.origin.global_position
			line(pos,q,e.team,s*2.05)
			glow(pos+view_basis.z*.62,e.team,s*1.68)
		elif e.kind=="claw" and a:
			q = a.strike_point
			for i in [-1,0,1]:
				var x := q+Vector3(i*.17,.18,.024)
				line(x+Vector3(-.31,.42,-.15),x+Vector3(.22,-.38,.21),2,s)
		take(pulse,dyes[e.team],q,(1.82 if e.code in ["tower","siege"] else .81)*s)
		glow(q,e.team,s*1.09)
