extends Control
## One live camera and one transparent viewport. The sky, orrery and landing
## light live behind the E12 actors, whose own shaders are unshaded.
const Prefs := preload("res://e13/prefs.gd")
const Display := preload("res://roster/hana/display.gd")
const SKYLINE := preload("res://e13/stage/skyline.png")
var ridge := TextureRect.new()
const AURA := preload("res://e12/ui/aura.tres")
const GOLD := Color("f1ca83")
const SKY := Color("63e7f5")
const PEARL := Color("fff6e4")
const ZERO := Vector2.ZERO
var viewport := SubViewport.new()
var camera := Camera3D.new()
var sky := ShaderMaterial.new()
var actor: Node3D
var hana: Display
var hero := -1
var angle := 0.0
var zoom_factor := 1.0
var center := Vector2.ZERO
var height := 0.0
var framing := 1.0
var _time := 0.0
var _arrival := 0.0
var _zoom := 1.0
var _center := Vector2.ZERO
var _height := 0.0
var _yaw := 0.0

func _ready() -> void:
	mouse_filter = MOUSE_FILTER_IGNORE
	var texture := NoiseTexture2D.new()
	var noise := FastNoiseLite.new()
	noise.seed = 74
	noise.frequency = 0.008
	noise.fractal_octaves = 6
	texture.noise = noise
	texture.seamless = true
	sky.shader = preload("res://e13/stage/twilight.gdshader")
	sky.set_shader_parameter("mist",texture)
	var sky_rect := ColorRect.new()
	sky_rect.material = sky
	# The transparent bake is a premultiplied Godot SubViewport capture.
	ridge.texture = preload("res://e14/content/catalog.gd").texture("hd_textures","skyline",SKYLINE)
	ridge.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	var mix := CanvasItemMaterial.new()
	mix.blend_mode = CanvasItemMaterial.BLEND_MODE_PREMULT_ALPHA
	ridge.material = mix
	for item: Control in [sky_rect,ridge]:
		item.mouse_filter = MOUSE_FILTER_IGNORE
		item.show_behind_parent = true
		add_child(item)
		item.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	resized.connect(_resize_sky)
	_resize_sky()
	viewport.size = Vector2i(544, 816)
	viewport.transparent_bg = true
	viewport.own_world_3d = true
	viewport.gui_disable_input = true
	viewport.msaa_3d = Prefs.msaa
	viewport.render_target_update_mode = SubViewport.UPDATE_DISABLED
	add_child(viewport)
	viewport.add_child(camera)
	camera.projection = Camera3D.PROJECTION_ORTHOGONAL
	camera.current = true

func _resize_sky() -> void:
	sky.set_shader_parameter("span",size)
	var fill := size.x > SKYLINE.get_width() or size.y > SKYLINE.get_height()
	ridge.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED if fill else TextureRect.STRETCH_KEEP_CENTERED

func present(index: int, at: Vector2, h: float, zoom := 1.0) -> void:
	center = at
	height = h
	framing = zoom
	if hero == index:
		return
	if is_instance_valid(actor):
		actor.free()
	hana = null
	hero = index
	reset_view()
	_center = at
	_height = h
	_yaw = 0
	_zoom = zoom
	_arrival = 0
	viewport.render_target_update_mode = SubViewport.UPDATE_DISABLED
	if index == 0:
		hana = Display.new()
		if hana.attach(viewport):
			hana.control.manual(2)
			actor = hana.actor
	elif index == 1:
		var model := load("res://prototype/marisa/MarisaHero_E08.tscn") as PackedScene
		actor = model.instantiate()
		viewport.add_child(actor)
		actor.get_node("Selection").hide()
		preload("res://e14/render/costume.gd").apply(actor)
	if ready_for_hero():
		viewport.scaling_3d_scale = Prefs.resolution
		viewport.msaa_3d = Prefs.msaa
		viewport.render_target_update_mode = SubViewport.UPDATE_ONCE if Prefs.reduced else SubViewport.UPDATE_ALWAYS
		if Prefs.reduced:
			actor.process_mode = Node.PROCESS_MODE_DISABLED
			_arrival = 1.0
		_camera_pose()
	queue_redraw()

func ready_for_hero() -> bool:
	return hero >= 0 and is_instance_valid(actor)

func spin(radians: float) -> void:
	angle = wrapf(angle+radians,-PI,PI)

func magnify(factor: float) -> void:
	zoom_factor = clampf(zoom_factor*factor,0.8,1.55)

func reset_view() -> void:
	angle = 0
	zoom_factor = 1

func _process(delta: float) -> void:
	if not is_visible_in_tree() or (Prefs.reduced and not ready_for_hero()):
		return
	if not Prefs.reduced:
		_time += delta
		sky.set_shader_parameter("breeze",_time*0.008)
	if ready_for_hero():
		if Prefs.reduced and is_equal_approx(_yaw,angle) and is_equal_approx(_zoom,framing*zoom_factor) and _center == center and _height == height:
			return
		var weight := 1.0 if Prefs.reduced else 1.0-exp(-delta*13)
		_arrival = 1.0 if Prefs.reduced else minf(1.0,_arrival+delta*2.2)
		_center = _center.lerp(center,weight)
		_height = lerpf(_height,height,weight)
		_zoom = lerpf(_zoom,framing*zoom_factor,weight)
		_yaw = angle if Prefs.reduced else lerp_angle(_yaw,angle,weight)
		if Prefs.reduced:
			viewport.render_target_update_mode = SubViewport.UPDATE_ONCE
		_camera_pose()
	queue_redraw()

func _camera_pose() -> void:
	var rise := 1.0 - smoothstep(0,1,_arrival)
	var yaw := _yaw + 0.11*sin(_time*0.58) + 0.56*rise
	var pitch := 0.039+0.026*sin(_time*0.9)
	var target := Vector3.UP * (0.865 if hero == 0 else 1.16)
	camera.size = 1.93 if hero == 0 else 2.59
	camera.position = target + Vector3(-sin(yaw),pitch,cos(yaw))*6
	camera.look_at(target)
	# Hana is a single rigid masked mesh. Weight shift at its root keeps
	# both soles grounded. Marisa plays her authored E08 Idle clip.
	actor.rotation.y = (0.26+0.025*sin(_time*1.75)) if hero == 0 else -0.26

func _aura(p: Vector2, r: Vector2, c: Color) -> void:
	draw_texture_rect(AURA,Rect2(p-r,r*2),false,c)

func _flare(p: Vector2,r: float,c: Color) -> void:
	draw_colored_polygon([p-Vector2(0,r),p+Vector2(r*0.18,-r*0.18),p+Vector2(r*0.76,0),
		p+Vector2(r*0.18,r*0.18),p+Vector2(0,r),p+Vector2(-r*0.18,r*0.18),
		p-Vector2(r*0.76,0),p-Vector2(r*0.18,r*0.18)],c)

func _orrery(p: Vector2, s: float, tint: Color) -> void:
	draw_set_transform(p,0,Vector2.ONE*s)
	_aura(ZERO,Vector2(435,425),Color("041736c0"))
	_aura(ZERO,Vector2(240,275),Color(tint,0.55))
	_aura(Vector2(0,-56),Vector2(150,221),Color(PEARL,0.24))
	for r in [169,192,215,221]:
		draw_arc(ZERO,r,0,TAU,144,Color(tint,0.46 if r == 215 else 0.21),1.2,true)
	var ticks := PackedVector2Array()
	for i in 12:
		var a := i*TAU/12+_time*0.048
		var d := Vector2.from_angle(a)
		draw_arc(ZERO,204,a+0.069,a+0.45,18,Color(GOLD,0.68),1.3,true)
		draw_arc(ZERO,209,a+0.14,a+0.38,14,Color(GOLD,0.46),2.3,true)
		var axis := d*204
		var wing := d.orthogonal()*6
		draw_colored_polygon([axis-d*15,axis+wing,axis+d*15,axis-wing],Color("113453b0"))
		draw_polyline([axis-d*14,axis+wing,axis+d*14,axis-wing,axis-d*14],Color(GOLD,0.72),1.1,true)
		_flare(axis,5,PEARL)
		for j in range(1,8):
			var spoke := d.rotated(j*TAU/96)
			ticks.append(spoke*216)
			ticks.append(spoke*(225 if j==4 else 219))
	draw_multiline(ticks,Color(tint,0.7),1.0,true)
	for i in 3:
		var a := 0.44+i*TAU/3-_time*0.12
		var q := Vector2.from_angle(a)*192
		draw_arc(ZERO,192,a,a+0.52,25,Color(tint,0.81),2.15,true)
		_aura(q,Vector2.ONE*36,Color(tint,0.71))
		_flare(q,12,PEARL)
	for side in [-1,1]:
		draw_set_transform(p,side*0.62,Vector2(225,99)*s)
		draw_arc(ZERO,1,0,TAU,112,Color(PEARL,0.27),0.006,true)

func _ellipse(y: float, radius: float, start: float, end: float, c: Color, width: float) -> void:
	# Project first so that the gilt edge never becomes a subpixel stroke.
	var pts := PackedVector2Array()
	var count := ceili((end-start)*22)
	for i in count+1:
		var a := lerpf(start,end,float(i)/count)
		pts.append(Vector2(0,y)+Vector2.from_angle(a)*Vector2(radius,radius*0.17))
	draw_polyline(pts,c,width,true)

func _dais(p: Vector2,s: float,tint: Color) -> void:
	draw_set_transform(p,0,Vector2(s,s*0.17))
	_aura(ZERO,Vector2(390,295),Color(tint,0.39))
	draw_circle(Vector2(0,64),220,Color("050e20"))
	draw_circle(ZERO,222,Color("132443"))
	draw_circle(ZERO,192,Color("0b1731"))
	_aura(ZERO,Vector2.ONE*210,Color(tint,0.55))
	_aura(Vector2(7,2),Vector2(119,91),Color("040719fc"))
	draw_set_transform(p,0,Vector2.ONE*s)
	_ellipse(5,220,0,PI,Color(GOLD,0.81),1.7)
	_ellipse(9,212,0,PI,Color(tint,0.6),1.5)
	for r in [115,159,189,210,222]:
		_ellipse(0,r,0,TAU,Color(GOLD if r>189 else tint,0.84),1.3)
	for j in 32:
		var a := j*TAU/32-_time*0.089
		_ellipse(0,174,a,a+0.13,Color(tint,0.76),2.1)
	_aura(Vector2(0,-45),Vector2(177,110),Color(tint,0.38))
	_aura(Vector2(0,37),Vector2(84,8),Color(GOLD,0.38))
	_flare(Vector2(0,39),9,PEARL)

func _draw() -> void:
	for i in 28:
		var q := Vector2(fposmod(i*735.13+_time*1.72,size.x+20)-10,fposmod(i*317.0,size.y*0.62))
		var flash := 0.5+0.5*sin(_time*1.35+i*81.3)
		_flare(q,1.5+4*flash,Color(PEARL,0.33+0.55*flash))
	if not ready_for_hero():
		return
	var t := smoothstep(0.0,1.0,_arrival)
	var h := _height*_zoom*(0.92+t*0.08)
	var s := _height/504
	var tint := SKY if hero == 0 else Color("d595ff")
	var p := _center + Vector2(0,maxf(0,_zoom-1.0)*_height*0.42)
	var foot := p+Vector2(0,h*0.49)
	_orrery(p-Vector2(0,_height*0.05),s*(0.93+0.07*t),tint)
	_dais(foot,s,tint)
	draw_set_transform(Vector2.ZERO)
	for i in 32:
		var f := fposmod(i*0.371+_time*(0.079+0.017*(i%4)),1.0)
		var pos := foot+Vector2((196-64*f)*sin(i*63.5+f*2),-f*_height)
		_flare(pos,2+i%4,Color(GOLD if i%3==0 else PEARL,sin(f*PI)*0.77))
	var extent := Vector2(2.0/3.0,1.0)*h*1.12
	draw_texture_rect(viewport.get_texture(),Rect2(p-extent*0.5,extent),false,Color(Color.WHITE,0.2+0.8*t))
	if t<1:
		_aura(p,Vector2(125,440)*(1-t),Color(tint,(1-t)*0.61))
