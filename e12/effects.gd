extends Node3D
## Read-only presentation of the arsenal. Time, positions and radii stay in the simulation.
const GROUND := preload("res://e12/terrain.gd")
const BATCH := preload("res://e12/fx/batch.gd")
const PROPS := preload("res://e12/fx/regalia.gd")
const ECHO := preload("res://prototype/marisa/MarisaHero_E08.tscn")
const ECHO_MESH := preload("res://e12/fx/echo_mesh.gd")
const GOLD := Color("ffce4f")
const CREAM := Color("fff3cd")
const LILAC := Color("e5b5ff")
const PINK := Color("ff32bd")
const VIOLET := Color("8b38ff")
const MINT := Color("3bffd2")
const SKY := Color("6cbbff")
const CARD := 0
const STAR := 1
const SHARD := 2
const FLAG := 3

# The default reproduces the E12 composition. Other tiers adjust the density
# of decorative layers only, keeping cast silhouettes, range and timing.
const DENSITY := [0.55,0.78,1.0,1.22]
const GRID := [4,5,6,7]
const SWAG := [4,5,6,8]
var quality := 2
var _layouts := {}
var game
var cam: Camera3D
var cut := BATCH.new()
var glow := BATCH.new()
var crowns: Array[MeshInstance3D] = []
var giant: MeshInstance3D
var horn: MeshInstance3D
var words: Array[Label3D] = []
var echo
var glass := ShaderMaterial.new()
var seals: Array[MeshInstance3D] = []
var seal_count := 0
var dash_from := Vector2.ZERO
var dash_to := Vector2.ZERO
var dash_tail := 0.0

func apply_quality(value: int) -> void:
	value = clampi(value,0,3)
	if quality == value:
		return
	quality = value
	# Positions and radii are unchanged. Re-tessellate active marks once.
	for node in seals:
		if node.has_meta("stamp"):
			node.remove_meta("stamp")

func setup(scene) -> void:
	game = scene.sim
	cam = scene.camera
	add_child(cut)
	add_child(glow)
	cut.setup(false)
	glow.setup(true)
	# Hard ceiling for simultaneous ground projections, independent of unit count.
	for i in (8 if game.jester else 4):
		var seal := MeshInstance3D.new()
		var mat := ShaderMaterial.new()
		mat.shader = preload("fx/seal.gdshader")
		mat.render_priority = -2
		seal.material_override = mat
		seal.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(seal)
		seals.append(seal)
	if not game.jester:
		return
	var props := PROPS.new()
	giant = _prop(props.clown())
	horn = _prop(props.horn())
	var crown := props.crown()
	for i in 2:
		crowns.append(_prop(crown))
	# A separate rig and instance overrides leave all hero resources intact.
	echo = ECHO.instantiate()
	add_child(echo)
	echo.get_node("Selection").hide()
	echo.hide()
	echo.process_mode = Node.PROCESS_MODE_DISABLED
	echo.scale = Vector3.ONE*1.18
	glass.shader = preload("fx/echo.gdshader")
	ECHO_MESH.prepare(echo,glass)
	var italic := FontVariation.new()
	italic.base_font = ThemeDB.fallback_font
	italic.variation_embolden = 1.3
	italic.variation_transform = Transform2D(Vector2.RIGHT,Vector2(-0.25,1),Vector2.ZERO)
	for i in 2:
		var word := Label3D.new()
		word.font = italic
		word.text = "HONK!"
		word.font_size = 76
		word.pixel_size = 0.0064
		word.outline_size = 14
		word.outline_modulate = CREAM
		word.modulate = Color("d70076")
		word.no_depth_test = true
		word.render_priority = 9
		word.outline_render_priority = 8
		add_child(word)
		word.hide()
		words.append(word)

func _prop(shape: Mesh) -> MeshInstance3D:
	var node := MeshInstance3D.new()
	node.mesh = shape
	var mat := ShaderMaterial.new()
	mat.shader = preload("fx/props.gdshader")
	node.material_override = mat
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(node)
	node.hide()
	return node

func _point(p: Vector2,h := 0.0) -> Vector3:
	return Vector3(p.x,GROUND.height(p)+h,p.y)

func _layout(n: int) -> Array:
	# A seal changes elevation with the ground, not topology. Reuse the
	# same index and UV buffers for simultaneous marks and later casts.
	if _layouts.has(n):
		return _layouts[n]
	var uv := PackedVector2Array()
	var indices := PackedInt32Array()
	uv.resize((n+1)*(n+1))
	indices.resize(n*n*6)
	for y in n+1:
		for x in n+1:
			var i := y*(n+1)+x
			uv[i] = (Vector2(x,y)/n-Vector2.ONE*0.5)*2.46
			if x<n and y<n:
				var j := (y*n+x)*6
				indices[j] = i
				indices[j+1] = i+1
				indices[j+2] = i+n+1
				indices[j+3] = i+1
				indices[j+4] = i+n+2
				indices[j+5] = i+n+1
	_layouts[n] = [uv,indices]
	return _layouts[n]

func _grid(p: Vector2,r: float) -> ArrayMesh:
	# The riverbank needs more than a flat projection. Even Low retains
	# four subdivisions per metre and a minimum 8x8 grid.
	var n := clampi(ceili(r*GRID[quality]),8,40)
	var layout := _layout(n)
	var uv: PackedVector2Array = layout[0]
	var verts := PackedVector3Array()
	verts.resize(uv.size())
	for i in uv.size():
		verts[i] = _point(p+r*uv[i],0.105)
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = verts
	arrays[Mesh.ARRAY_INDEX] = layout[1]
	arrays[Mesh.ARRAY_TEX_UV] = uv
	var grid := ArrayMesh.new()
	grid.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
	return grid

func _seal(p: Vector2,r: float,style: int,t: float,strength: float,c: Color) -> void:
	if seal_count>=seals.size():
		return
	var node := seals[seal_count]
	seal_count += 1
	node.show()
	var key := Vector3(p.x,r,p.y)
	if node.get_meta("stamp",Vector3.ZERO)!=key:
		node.mesh = _grid(p,r)
		node.set_meta("stamp",key)
	var mat := node.material_override as ShaderMaterial
	mat.set_shader_parameter("age",t)
	mat.set_shader_parameter("style",style)
	mat.set_shader_parameter("strength",clampf(strength,0,1))
	mat.set_shader_parameter("tint",c)

func update(dt: float) -> void:
	var arsenal = game.arsenal
	seal_count = 0
	cut.begin(cam)
	glow.begin(cam)
	if game.jester:
		for i in crowns.size():
			crowns[i].visible = i<arsenal.traps.size()
			if crowns[i].visible:
				_trap(arsenal.traps[i],crowns[i])
		var active: bool = not arsenal.echo.is_empty()
		if echo.visible != active:
			echo.visible = active
			echo.process_mode = Node.PROCESS_MODE_INHERIT if active else Node.PROCESS_MODE_DISABLED
		if echo.visible:
			_mirror(arsenal.echo)
		giant.hide()
		horn.hide()
		for word in words:
			word.hide()
		for zone in arsenal.zones:
			_zone(zone)
	for shot in arsenal.shots:
		_projectile(shot)
	_dash(arsenal.dash,dt)
	for fx in game.fx:
		if fx.kind in ["hit","heal","burst"]:
			_burst(fx)
	for i in range(seal_count,seals.size()):
		seals[i].hide()
	cut.finish()
	glow.finish()

func _trap(t: Dictionary,prop: MeshInstance3D) -> void:
	var age: float = 10.0-t.time
	var showtime := 1.0-smoothstep(0.38,0.94,age)
	var scale_up := 0.06+smoothstep(0.0,0.18,age)*0.94+0.23*sin(PI*clampf(age*3.5,0,1))
	_seal(t.p,t.radius,1,age,0.39+0.61*showtime,VIOLET)
	prop.position = _point(t.p,0.22+sin(age*4)*0.074)
	prop.rotation.y = age*0.7+showtime
	prop.scale = Vector3.ONE*scale_up*(0.62+0.38*showtime)
	prop.material_override.set_shader_parameter("strength",0.32+0.68*showtime)
	var center := prop.position+Vector3.UP*0.35
	glow.sprite(center,1.64,Color(PINK,0.12+0.44*showtime))
	for i in 6:
		var a := TAU*i/6+prop.rotation.y
		var tip := prop.position+Vector3(sin(a)*0.8,0.99,cos(a)*0.8)*prop.scale.x
		cut.sprite(tip,0.28*showtime,CREAM,STAR)

func _mirror(e: Dictionary) -> void:
	var t: float = 4.0-e.time
	echo.position = _point(e.p,0.06+0.05*sin(t*5))
	echo.actor.rotation.y = 0.43+0.21*sin(t*1.5)
	glass.set_shader_parameter("pulse",t)
	glass.set_shader_parameter("hit",e.hit)
	_seal(e.p,0.94,3,t,0.87,VIOLET)
	for i in 5:
		var a := t*2+i*TAU/5
		var pos: Vector3 = echo.position+Vector3(cos(a),0.68+0.39*sin(a*3+t),sin(a))*0.89
		cut.sprite(pos,0.15,Color(LILAC,0.91),SHARD,0.22,0.44)

func _projectile(s: Dictionary) -> void:
	var d: Vector2 = s.goal-s.from
	var side := d.normalized().orthogonal()
	var t := clampf((s.p-s.from).length()/maxf(0.01,d.length()),0,1)
	var split: bool = s.code=="E"
	var basic: bool = s.code=="A"
	var c := PINK if game.jester else SKY
	for i in range(-1 if split else 0,2 if split else 1):
		var offset: float = i
		var pos := Vector3.ZERO
		for j in range(5,-1,-1):
			var u := maxf(t-0.045*j,0.0)
			var arc := sin(PI*u)
			var p: Vector2 = s.p-d*(t-u)+side*offset*arc*0.83
			var height := 1.51-0.57*u+arc*(0.21 if basic else 1.35+0.43*offset)
			var next := _point(p,height)
			if j<5 and next!=pos:
				glow.ribbon(pos,next,0.29,Color(c,0.69-j*0.078))
				cut.ribbon(pos,next,0.04-j*0.006,Color(LILAC if game.jester else MINT,0.92-j*0.14))
			pos = next
		var r := 0.235 if basic else 0.363
		glow.sprite(pos,2.64*r,Color(c,0.73))
		if game.jester:
			cut.sprite(pos,r,CREAM if i==0 else PINK,CARD,TAU*t+offset*0.58,0.7)
		else:
			cut.sprite(pos,r,MINT,SHARD,-d.angle()-PI*0.5,0.46)
			cut.sprite(pos,r*1.45,CREAM,STAR,t*4)

func _dash(d: Dictionary,dt: float) -> void:
	if not d.is_empty():
		dash_from = d.from
		dash_to = game.hero.p
		dash_tail = 0.29
	elif dash_tail>0:
		if dash_tail>=0.29:
			dash_to = game.hero.p
		dash_tail = maxf(0,dash_tail-dt)
	else:
		return
	var t := 1.0-dash_tail/0.29
	var side := dash_from.direction_to(dash_to).orthogonal()
	var c := PINK if game.jester else MINT
	for s in [-1.0,1.0]:
		var prev := Vector3.ZERO
		for i in 9:
			var u := lerpf(t*0.78,1,i/8.0)
			var curve := sin(PI*u+2*t)
			var pos := _point(dash_from.lerp(dash_to,u)+side*s*0.41*curve,1.0+s*0.48*curve)
			if i>0:
				glow.ribbon(prev,pos,0.42,Color(c,0.61*(1-t)))
				cut.ribbon(prev,pos,0.092*(1-t),Color(VIOLET if game.jester else SKY,0.85*(1-t)))
				cut.ribbon(prev,pos,0.034*(1-t),CREAM)
			if i%2==1:
				cut.sprite(pos+Vector3.UP*s*(0.28+t),0.205*(1-t),PINK if game.jester and s<0 else CREAM,
					CARD if game.jester and i%4==1 else STAR,u*3+s*4*t,0.67)
			prev = pos
	if t>0:
		var end := _point(dash_to,0.96)
		glow.sprite(end,1.54,Color(c,0.78*(1-t)))
		cut.sprite(end,1.02*(1-t),CREAM,STAR,0.3)

func _burst(e: Dictionary) -> void:
	var t := clampf(1.0-e.time/0.36,0,1)
	var power := sin(t*PI)
	var basic: bool = e.kind=="hit"
	var big: bool = e.code=="R"
	var crown: bool = e.code=="Q"
	var c := VIOLET if crown else (PINK if game.jester else MINT)
	var heal: bool = e.kind=="heal"
	var p := _point(e.p,0.92 if basic else 0.32)
	if not basic:
		_seal(e.p,e.r,1 if crown else 0,t,1.0-t*t,c)
	var flash := 1.0-smoothstep(0,0.68,t)
	glow.sprite(p,e.r*1.47,Color(c,flash))
	cut.sprite(p,e.r*0.83*flash,CREAM,STAR,t)
	var count := roundi((28 if big else (7 if basic else 14))*DENSITY[quality])
	for i in count:
		var angle := i*TAU/count+0.3+(t*1.83 if e.code=="F" else t*0.14)
		var dir := Vector2.from_angle(angle)
		var spread := (0.69+0.28*sin(i*5.21))*sqrt(t)
		var color := GOLD if i%3==0 else (c if i%2 else LILAC if game.jester else SKY)
		var h := 0.29+power*(0.85+0.23*(i%5))*(1.74 if big else 1.0)
		var tip := _point(e.p+dir*e.r*spread,h if not basic else 0.91+power*0.46)
		var base := _point(e.p+dir*e.r*spread*0.46,0.26 if not basic else 0.88)
		if heal:
			tip.y = p.y+1.85*t
			cut.ribbon(tip-0.06*cam.basis.x,tip+0.06*cam.basis.x,0.02,MINT)
			cut.ribbon(tip-0.06*cam.basis.y,tip+0.06*cam.basis.y,0.02,MINT)
		else:
			glow.ribbon(base,tip,0.24,Color(color,(0.19 if crown else 0.67)*power))
			cut.ribbon(base,tip,0.019*power,Color(color,1-t))
			if crown or big or e.code=="F":
				cut.quad((base+tip)*0.5,cam.basis.x*(0.22 if big else 0.133)*power,(tip-base)*0.58,
					Color(VIOLET if crown else color,power),SHARD)
			var card: bool = game.jester and not basic and not crown and i%3==1
			cut.sprite(tip,power*(0.12 if basic else 0.33),color,CARD if card else STAR,i+t*3,0.72)
		glow.sprite(tip,0.48,Color(color,power*(0.23 if crown else 0.6)))


func _zone(z: Dictionary) -> void:
	var age: float = 4.0-z.time-z.delay
	var fade := smoothstep(0.0,0.4,z.time)
	_seal(z.p,z.radius,2,age,fade,PINK)
	if age<0.0:
		var t := clampf(1.0+age/0.55,0,1)
		_honk(z.from,z.p,t)
		var fall := smoothstep(0.09,1.0,t)
		# Leave room below the scoreboard on long northward casts. The
		# orthographic camera's size is the visible height in world units.
		var landing := _point(z.p)
		var room := cam.size*0.35+(cam.global_position-landing).dot(cam.global_basis.y)
		var headroom := smoothstep(2.9,6.5,room)
		var fit := lerpf(0.68,1.0,headroom)*clampf(room/2.9,0.73,1.0)
		var size := smoothstep(0.04,0.42,t)*fit
		giant.visible = size>0.005
		giant.position = landing+Vector3.UP*fit*(1.66+lerpf(1.8,5.9,headroom)*(1.0-fall*fall))
		giant.basis = cam.basis*Basis(Vector3.RIGHT,-0.14)*Basis(Vector3.BACK,0.28*(t-0.72))
		giant.scale = Vector3.ONE*1.36*maxf(0.01,size)
		var center := giant.position
		glow.sprite(center,4.16,Color(PINK,0.67*size))
		for i in 14:
			var a := TAU*i/14
			var p := center+(cam.basis.x*cos(a)+cam.basis.y*sin(a))*2.21*size
			glow.ribbon(p,p+Vector3.UP*3.5,0.35,Color(PINK,0.44*size))
			cut.sprite(p,0.22*size,GOLD if i%3 else CREAM,STAR,a+t)
		return
	# Eight swags, each spanning the interval between two floating gold finials.
	var rise := smoothstep(0,0.44,age)*fade
	var previous := Vector3.ZERO
	var stride: int = SWAG[quality]
	var flags := stride*8
	for i in flags+1:
		var a := i*TAU/flags
		var dir := Vector2.from_angle(a)
		var end := _point(z.p+dir*z.radius,0.16+(0.57+0.31*cos(8*a)+0.068*sin(2*a+age*4))*rise)
		if i>0:
			cut.ribbon(previous,end,0.018*rise,Color(GOLD,0.87*fade))
			var center := (previous+end)*0.5
			var flag := PINK if i%2==0 else (VIOLET if i%3 else GOLD)
			var length := (0.21+0.06*sin(i+age*4))*rise
			cut.quad(center-cam.basis.y*length,(end-previous)*0.4,cam.basis.y*length,Color(flag,0.87*fade),FLAG)
		if i%stride==0 and i<flags:
			cut.sprite(end,0.36*rise,CREAM,STAR)
			glow.sprite(end,0.62,Color(GOLD,0.49*rise))
		previous = end
	var confetti := roundi(16*DENSITY[quality])
	for i in confetti:
		var angle := TAU*i/confetti+age*0.41
		var p := _point(z.p+Vector2.from_angle(angle)*z.radius*0.82,0.66+0.34*sin(age*4+i))
		cut.sprite(p,0.23*rise,CREAM if i%3 else PINK,CARD if i%2 else STAR,sin(i+age*2),0.69)

func _honk(origin: Vector2,goal: Vector2,t: float) -> void:
	var path := origin.direction_to(goal)
	var direction := Vector3(path.x,0.0,path.y)
	var axis := direction-0.65*direction.dot(cam.basis.z)*cam.basis.z
	if axis.length_squared()<0.01:
		axis = cam.basis.x
	axis = axis.normalized()
	var up := cam.basis.z.cross(axis).normalized()
	if up.dot(cam.basis.y)<0:
		up = -up
	var size := smoothstep(0,0.16,t)*(1.0-smoothstep(0.8,1.0,t))
	var p := _point(origin,1.66)+axis*1.51
	horn.visible = size>0
	horn.position = p
	horn.basis = Basis(axis,up,axis.cross(up))
	horn.scale = Vector3.ONE*maxf(0.01,size)*1.21
	glow.sprite(p,1.93,Color(GOLD,size*0.61))
	# Keep the second call clear of the caster's health bar, even when aiming down.
	var lift := maxf(1.42, (_point(origin,3.1)-p).dot(cam.basis.y)+0.95)
	for j in 2:
		var u := clampf((t-j*0.29)*1.61,0,1)
		var prev := Vector3.ZERO
		for i in 17:
			var angle := (i/16.0-0.5)*1.28
			var next := p+(axis*cos(angle)+up*sin(angle))*(1.13+1.85*u)
			if i>0 and u>0 and u<1:
				cut.ribbon(prev,next,0.054*size,Color(PINK if j else GOLD,1-u))
				glow.ribbon(prev,next,0.29,Color(PINK,size*0.56))
			prev = next
		var word := words[j]
		var pulse := size*smoothstep(0,0.12,t-j*0.26)
		word.visible = pulse>0
		word.position = p+cam.basis.y*(lift+0.73*(1-j)+0.39*t)+cam.basis.x*(j-0.48)*0.81
		word.basis = cam.basis*Basis(Vector3.BACK,0.18-0.07*j)
		word.scale = Vector3.ONE*maxf(0.01,pulse)*(1.16+j*0.14)
