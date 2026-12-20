extends Node3D
## The Moon Orchard. Clustered, locally culled foliage and split slate.
## Geometry lives in metres and shares the simulation's terrain and obstacles.
const Terrain = preload("res://e12/terrain.gd")
const Maker = preload("res://e12/wild/reliquary.gd")
const SUN := Vector2(0.6,0.55)
const UP := Vector3.UP
const WHITE := Color.WHITE
var m := Maker.new()
var shapes := {}
var batches := {}
var shadows := {}
var penumbra: SurfaceTool
var paint := ShaderMaterial.new()
const InstancePool = preload("res://e12/wild/instance_pool.gd")
var stands: Array[InstancePool] = []
var masks: Array[MeshInstance3D] = []
var _projection := Basis.IDENTITY
var _footprint := Rect2()
var _ready_bounds := false
var _all := false
var _detail := 3
var _shadow_level := 3

func build(field,noise_atlas: Texture2D = null) -> void:
	name = "MoonOrchard"
	light()
	paint.shader = preload("res://e12/wild/sway.gdshader")
	if noise_atlas==null:
		var grain := FastNoiseLite.new()
		grain.frequency = 0.036
		var tex := grain.get_seamless_image(192,192)
		tex.generate_mipmaps()
		noise_atlas = ImageTexture.create_from_image(tex)
	paint.set_shader_parameter("grain",noise_atlas)
	species()
	for w in field.walls:
		shelf(w)
	for b in field.bushes:
		brake(b,field.BRUSH_RADIUS)
	for camp in field.camps:
		shrine(camp[0],camp[1])
	woodland(field)
	fringe(field.LIMIT)
	flush()
	# Camera follow runs on the match node first.
	process_priority = 20
	cull_for(get_viewport().get_camera_3d())

func apply_quality(detail: int, shadow_level: int, _textures: int) -> void:
	detail = clampi(detail,0,3)
	shadow_level = clampi(shadow_level,0,3)
	if _shadow_level!=shadow_level:
		_shadow_level = shadow_level
		for shade in masks:
			shade.visible = int(shade.get_meta("tier"))<=shadow_level
	if _detail!=detail:
		_detail = detail
		for group in stands:
			group.level = detail
		_footprint = Rect2()
		_all = false
	cull_for(get_viewport().get_camera_3d())

func _process(_delta: float) -> void:
	cull_for(get_viewport().get_camera_3d())

func cull_for(cam: Camera3D) -> void:
	# The MOBA camera is orthographic. Fall back to native culling for
	# non-standard cameras, e.g. a replacement scene viewed in perspective.
	if not cam or cam.projection!=Camera3D.PROJECTION_ORTHOGONAL:
		if not _all:
			for group in stands:
				group.select(Rect2(),true)
			_all = true
		return
	var axes := cam.get_camera_transform().affine_inverse()*global_transform
	if not _ready_bounds or not axes.basis.is_equal_approx(_projection):
		_projection = axes.basis
		for group in stands:
			group.project(_projection)
		_ready_bounds = true
		_footprint = Rect2()
	var viewport_size := cam.get_viewport().get_visible_rect().size
	var dim := viewport_size*(cam.size/maxf(1.0,viewport_size.y if cam.keep_aspect==Camera3D.KEEP_HEIGHT else viewport_size.x))
	var area := Rect2(-Vector2(axes.origin.x,axes.origin.y)-dim*0.5,dim)
	if not _all and _footprint.encloses(area) and _footprint.size.x<=dim.x+5 and _footprint.size.y<=dim.y+5:
		return
	# A one-metre guard band absorbs jitter and amortises the visibility
	# scan during camera follow. Large zoom-outs and teleports recull now.
	_all = false
	_footprint = area.grow(1.0)
	for group in stands:
		group.select(_footprint)

func light() -> void:
	var sun := DirectionalLight3D.new()
	sun.rotation = Basis.looking_at(Vector3(SUN.x,-1,SUN.y),UP).get_euler()
	sun.light_color = Color("ffe6c1")
	sun.light_energy = 0.88
	add_child(sun)
	var env := WorldEnvironment.new()
	var settings := Environment.new()
	settings.background_mode = Environment.BG_COLOR
	settings.background_color = Color("74afbd")
	settings.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	settings.ambient_light_color = Color("badcff")
	settings.ambient_light_energy = 0.75
	env.environment = settings
	add_child(env)

func species() -> void:
	var sparks := QuadMesh.new()
	sparks.size = Vector2.ONE*0.37
	sparks.orientation = PlaneMesh.FACE_Y
	shapes.sparks = sparks
	var palettes := [["135364","6cba76"],["155267","4fc3a7"],["1d614d","b6ce5f"],["753e69","ff9f9a"],["193751","297470"]]
	for i in palettes.size():
		m.tree(Color(palettes[i][0]), Color(palettes[i][1]), i!=4)
		shapes["tree"+str(i)] = m.finish()
	for i in 4:
		m.stone(i<2)
		shapes["rock"+str(i)] = m.finish()
	m.herb()
	shapes.herb = m.finish()
	m.grass(false)
	shapes.grass = m.finish()
	m.grass(true)
	shapes.reeds = m.finish()
	for c in ["ffcb6c","ff8782","b0baff"]:
		m.blossom(Color(c))
		shapes[c] = m.finish()
	for kind in ["wisp","guardian","elite"]:
		m.arena(kind)
		shapes[kind] = m.finish()
		m.warning({"wisp": Color("5ceac5"), "guardian": Color("cf74fb"), "elite": Color("ff8157")}[kind])
		shapes[kind+"ward"] = m.finish()

func r(low := 0.0, high := 1.0) -> float:
	return m.r(low,high)

func at(p: Vector2,y := 0.0) -> Vector3:
	return Vector3(p.x,Terrain.height(p)+y,p.y)

func add_shape(key: String,pos: Vector3,scale3: Vector3,yaw := 0.0,tint := WHITE) -> void:
	var basis3 := Basis(Vector3.UP,yaw)*Basis.from_scale(scale3)
	if not batches.has(key):
		batches[key] = []
	batches[key].append([Transform3D(basis3,pos),tint])

func flush() -> void:
	var pollen := ShaderMaterial.new()
	pollen.shader = preload("res://e12/wild/motes.gdshader")
	for key in batches:
		var stand := InstancePool.new()
		stand.build(key,shapes[key],pollen if key=="sparks" else paint,batches[key])
		add_child(stand)
		stands.append(stand)
	batches.clear()
	shapes.clear()
	var shadow := StandardMaterial3D.new()
	shadow.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	shadow.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	shadow.vertex_color_use_as_albedo = true
	shadow.cull_mode = BaseMaterial3D.CULL_DISABLED
	shadow.render_priority = -4
	for cell in shadows:
		var tool: SurfaceTool = shadows[cell]
		var shade := MeshInstance3D.new()
		shade.material_override = shadow
		shade.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		tool.index()
		shade.mesh = tool.commit()
		shade.set_meta("tier",cell.z)
		masks.append(shade)
		tool.clear()
		add_child(shade)
	shadows.clear()

func shadow_vertex(p: Vector2,alpha: float) -> void:
	penumbra.set_color(Color(0.035,0.097,0.18,alpha))
	penumbra.add_vertex(at(p,0.035))

# Feathered contact and cast shapes are conformed to the terrain at bake time.
func occlusion(p: Vector2,size2: Vector2,density: float,core := 0.59) -> void:
	# Preserve major contact shadows at every tier. Small baked penumbrae
	# are grouped by footprint so shadow quality changes need no rebuild.
	var tier := 3 if size2.x<0.38 else (2 if size2.x<0.60 else (1 if size2.x<0.88 else 0))
	var cell := Vector3i(roundi(p.x/23.0),roundi(p.y/20.0),tier)
	if not shadows.has(cell):
		var tool := SurfaceTool.new()
		tool.begin(Mesh.PRIMITIVE_TRIANGLES)
		shadows[cell] = tool
	penumbra = shadows[cell]
	var n := 9 if size2.x>0.71 else 6
	var inner := PackedVector2Array()
	var outer := PackedVector2Array()
	for i in n:
		var ray := Vector2.from_angle(TAU*i/n)*size2*r(0.88,1.12)
		inner.append(p+ray*core)
		outer.append(p+ray)
	for i in n:
		var j := (i+1)%n
		shadow_vertex(p,density)
		shadow_vertex(inner[i],density*0.87)
		shadow_vertex(inner[j],density*0.87)
		shadow_vertex(inner[i],density*0.87)
		shadow_vertex(inner[j],density*0.87)
		shadow_vertex(outer[j],0)
		shadow_vertex(inner[i],density*0.87)
		shadow_vertex(outer[i],0)
		shadow_vertex(outer[j],0)

func orchard(p: Vector2,size1: float,y: float,species_id: int) -> void:
	var tree_scale := Vector3(size1,size1*r(0.83,1.21),size1)
	add_shape("tree"+str(species_id),at(p,y),tree_scale,r(-0.7,0.7),WHITE.darkened(r(0,0.12)))
	if species_id!=4:
		occlusion(p,Vector2.ONE*size1*1.23,0.58)
		occlusion(p+SUN*(y+tree_scale.y*1.75),Vector2.ONE*size1*1.67,0.53,0.72)

func bed(p: Vector2,y: float,size1: float,flower: String) -> void:
	var v := at(p,y)
	add_shape("herb",v,Vector3.ONE*size1,r(0,TAU),WHITE.darkened(r(0,0.21)))
	if y<=0.1:
		occlusion(p,Vector2.ONE*size1*0.57,0.48,0.32)
	if flower!="":
		add_shape(flower,v+UP*size1*0.13,Vector3.ONE*size1,r(0,TAU))

func shelf(w: Rect2) -> void:
	var c := w.get_center()
	var u := Vector2.RIGHT if w.size.x>w.size.y else Vector2.DOWN
	var v := u.orthogonal()
	var n := roundi(maxf(w.size.x,w.size.y)/1.39)
	var step := maxf(w.size.x,w.size.y)/n
	var flower := "ffcb6c" if c.y*c.x>0 else "b0baff"
	var high := c.y<0
	for i in n:
		var p := c+u*step*(i-0.5*(n-1))+v*r(-0.1,0.1)
		var h := r(0.72,1.56)
		var reach := (u*(step*0.62)+v*r(0.89,1.02)).abs()
		add_shape("rock"+str(m.rng.randi_range(0,2)),at(p),Vector3(reach.x,h,reach.y),r(-0.41,0.41))
		occlusion(p+SUN*h*0.34,Vector2.ONE*1.65,0.7)
		for j in [-1,1]:
			var q: Vector2 = p+v*j*r(0.7,1.0)+u*r(-0.49,0.49)
			var s := r(0.27,0.54)
			add_shape("rock3",at(q),Vector3(s,s*r(0.61,1.73),s*0.68),r(-PI,PI),WHITE.darkened(r(0,0.3)))
			bed(q+u*0.36,-0.025,r(0.63,1.18),flower if r()<0.37 else "")
		if i%4==1 or (i%4==2 and n>=5):
			var k := m.rng.randi_range(0,2)
			if i==1 and high and (c.x>0 or absf(c.y)>9):
				k = 3
			orchard(p+Vector2.DOWN*0.31,r(0.91,1.18) if i%4==1 else 0.72,h*0.76,k)
		else:
			bed(p,h*0.87,r(0.71,1.42),flower if r()<0.5 else "")
			add_shape("grass",at(p+v*0.32,h*0.79),Vector3.ONE*0.74,r(0,TAU))

func brake(p: Vector2,radius: float) -> void:
	occlusion(p,Vector2.ONE*radius*1.18,0.78,0.83)
	for i in 55:
		var t := sqrt(i/55.0)
		var q := p+Vector2.from_angle(i*2.39996)*t*(radius-0.23)
		var h := r(0.92,1.34)*(1.13-t*0.34)
		add_shape("reeds",at(q,-0.036),Vector3(1.21,h,1.21),r(0,TAU),WHITE.darkened(r(0,0.22)))

func shrine(p: Vector2,kind: String) -> void:
	var y := Terrain.height(p)+0.026
	var radius := 3.26 if kind=="guardian" else 2.29
	add_shape(kind,Vector3(p.x,y,p.y),Vector3.ONE)
	occlusion(p,Vector2.ONE*radius*1.36,0.66,0.77)
	for j in [-1,1]:
		var q := p+Vector2(0.82*j,-0.49)*radius
		add_shape(kind+"ward",Vector3(q.x,y,q.y),Vector3.ONE*0.66)
		occlusion(q+SUN*0.54,Vector2.ONE*0.67,0.51)
	for i in 11:
		var a := TAU*i/11
		var q := p+Vector2.from_angle(a)*(radius+r(0.1,0.4))
		var s := r(0.19,0.52)
		if sin(a)<0.66 and absf(cos(a))<0.95:
			add_shape("rock3",at(q),Vector3(s,s*r(0.62,1.23),s*1.3),-a)
			bed(q+Vector2.from_angle(a+0.93)*s,0.0,r(0.77,1.27),"ff8782" if kind=="elite" else "b0baff")
		var color := Color("c7a1ff") if kind=="guardian" else (Color("ffcc6a") if kind=="elite" else Color("5bdde3"))
		add_shape("sparks",at(q,r(0.35,1.65)),Vector3.ONE,0.0,color)

func woodland(field) -> void:
	for s in [-1,1]:
		for z in [-1,1]:
			var side := Vector2(s,z)
			for i in 36:
				var q := side*Vector2(r(2,35),r(2.6,23))
				add_shape("sparks",at(q,r(0.55,1.84)),Vector3.ONE*r(0.55,1.0),0.0,Color("ffed95"))
			for j in 16:
				var p := side*Vector2(r(4.5,27.0),r(3.48,19))
				if Terrain.lane_distance(p)<3.54 or field.brush(p):
					continue
				bed(p,0.0,r(0.35,0.82),"ffcb6c" if r()<0.5 else "")
			for i in 118:
				var p := side*Vector2(r(3.1,34.3),r(3.14,25))
				if Terrain.lane_distance(p)<3.17 or field.brush(p):
					continue
				var scale1 := r(0.22,0.56)
				for j in 3:
					var q := p+Vector2.from_angle(2.4*j)*r(0.09,0.33)
					add_shape("grass",at(q,-0.025),Vector3.ONE*scale1,r(0,TAU),WHITE.darkened(r(0,0.36)))
			for route in [[Vector2(6,10),Vector2(11,10)],[Vector2(14,7),Vector2(15,3.6)],[Vector2(17,10),Vector2(23,13)],[Vector2(23,14),Vector2(25,18)]]:
				for i in 5:
					var p: Vector2 = side*route[0].lerp(route[1],i/5.0)+Vector2(r(-0.3,0.3),r(-0.41,0.41))
					add_shape("rock3",at(p,-0.05),Vector3(r(0.17,0.4),0.104,r(0.24,0.46)),r(-0.9,0.9),Color("a9b79e"))

# Irregular outcrops reach inwards toward the flanks. Keep all walkable
# ground decor below shin height, with larger shelves outside the play limit.
func fringe(limit: Vector2) -> void:
	for j in [-1,1]:
		for side: Vector2 in [Vector2.RIGHT, Vector2.DOWN]:
			var n := side.orthogonal()*float(j)
			var extent := limit.dot(side)
			var edge := limit*n
			var i := -extent
			while i<=extent:
				var hollow := 0.55+0.73*sin(0.29*i+n.y)+0.69*cos(0.64*i+n.x)
				var p := edge+side*i+n*(r(1.05,1.24)+maxf(0,hollow))
				var h := r(0.76,2.01)+maxf(0,hollow)
				var spread := r(1.12,2.21)
				var dims := (side*spread+n*(1.28+maxf(hollow,0.0))).abs()
				add_shape("rock"+str(m.rng.randi_range(0,2)),at(p),Vector3(dims.x,h,dims.y),r(-0.4,0.4))
				if hollow<1.49:
					var species_id := 3 if sin(i*0.51+0.7*j)>0.7 else m.rng.randi_range(0,2)
					var size1 := r(0.95,1.79)*(1.08+sin(i*0.35)*0.29)
					orchard(p+n*r(0,1),size1,h*0.51,species_id)
				else:
					occlusion(p,Vector2.ONE*2.89,0.6)
				for k in 2:
					var q := edge+side*(i+r(-1.3,1.3))-n*r(0.0,1.48)
					bed(q,0,r(0.65,1.6),"ffcb6c" if k==0 and r()<0.5 else "")
					add_shape("rock3",at(q+n*0.52),Vector3(r(0.38,0.78),r(0.26,0.69),r(0.46,0.98)),r(-PI,PI))
				i += spread*r(1.08,1.6)
			for depth in [6.8,12.6,21.0]:
				var offset := float(depth)
				var width := 2.0+offset*0.19
				var u := -extent-offset
				while u<=extent+offset:
					var p := edge+side*u+n*(offset+r(-1.5,1.5))
					orchard(p,r(width*0.67,width),0,4)
					u += r(width*0.74,width*1.39)
			for k in 20:
				var p := edge+side*r(-extent,extent)-n*r(1.0,4.02)
				for q in 4:
					var rock := p+Vector2.from_angle(q*2.4)*r(0,0.81)
					var s := r(0.19,0.59)
					add_shape("rock3",at(rock),Vector3(s,s*0.66,s*0.82),r(-PI,PI),WHITE.darkened(r(0.06,0.26)))
					if q==0:
						bed(rock,0,r(0.64,1.25),"ff8782")
					else:
						add_shape("grass",at(rock),Vector3.ONE*r(0.54,1.0),r(-PI,PI))
				occlusion(p,Vector2.ONE*1.39,0.38)
