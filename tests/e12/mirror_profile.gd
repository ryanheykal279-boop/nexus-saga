extends "res://tests/e12/capture.gd"
## Reuse the visual gallery setup. Only the Mirror Feint frame is measured.
## Use a real display and --disable-vsync. Pass an output directory after --.
const WARMUP := 5
const SAMPLES := 20

# Count actual submissions to each ImmediateMesh, including the indirect calls to
# quad() made by sprite() and ribbon(). The geometry still uses batch.gd.
class Counter extends "res://e12/fx/batch.gd":
	var quads := 0
	var sprites := 0
	var ribbons := 0
	var active := 0

	func begin(camera: Camera3D) -> void:
		quads = 0
		sprites = 0
		ribbons = 0
		active = 0
		super.begin(camera)

	func sprite(p: Vector3,r: float,c: Color,kind := 0,angle := 0.0,ratio := 1.0) -> void:
		sprites += 1
		super.sprite(p,r,c,kind,angle,ratio)

	func ribbon(a: Vector3,b: Vector3,width: float,c: Color) -> void:
		ribbons += 1
		super.ribbon(a,b,width,c)

	func quad(p: Vector3,x: Vector3,y: Vector3,c: Color,kind := 0) -> void:
		quads += 1
		if c.a>0 and x.cross(y).length_squared()>0:
			active += 1
		super.quad(p,x,y,c,kind)

	func stats() -> Dictionary:
		return {submitted=quads,active=active,sprites=sprites,ribbons=ribbons,direct=quads-sprites-ribbons}

func counted(old: MeshInstance3D, additive: bool) -> Counter:
	var counter := Counter.new()
	old.replace_by(counter)
	old.free()
	counter.setup(additive)
	return counter

func capture(id: String) -> bool:
	return id=="mirror"

func shot(id: String) -> void:
	if id!="mirror":
		return
	var fx = scene.effects
	var echo: Dictionary = sim.arsenal.echo
	assert(not echo.is_empty() and root.size==Vector2i(1280,720))
	print("effects_sha256=",FileAccess.get_sha256("res://e12/effects.gd"),
		" vsync=",DisplayServer.window_get_vsync_mode()," max_fps=",Engine.max_fps,
		" viewport=",root.size," warmup=",WARMUP," samples=",SAMPLES)
	print("camera=",cam.transform," size=",cam.size," hero=",sim.hero.p," echo=",echo)
	fx.cut = counted(fx.cut,false)
	fx.glow = counted(fx.glow,true)
	var player := fx.echo.find_child("AnimationPlayer",true,false) as AnimationPlayer
	if player:
		player.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
		player.seek(0,true)
	var pose: Transform3D = cam.transform
	var extent: float = cam.size
	sim.arsenal.echo = {}
	await measure("hero")
	sim.arsenal.echo = echo
	await measure("clone")
	# Stress only: display a half-aged F burst, retaining the clone and HUD.
	sim.flash(echo.p,3.0,"burst",sim.hero.p,"F")
	sim.fx.back().time = 0.18
	await measure("clone_burst")
	sim.fx.pop_back()
	# Let the real simulation pop the clone. Keep the original framing.
	for i in 260:
		if sim.arsenal.echo.is_empty():
			break
		advance(1)
	print("despawn_remaining=",echo.time," hp=",echo.hp)
	assert(sim.arsenal.echo.is_empty())
	advance(10)
	cam.transform = pose
	cam.size = extent
	scene.actors.sync(sim,cam,0)
	scene.ui.queue_redraw()
	await measure("natural_burst")

func measure(label: String) -> void:
	var fx = scene.effects
	fx.update(0.0)
	var burst := false
	for event in sim.fx:
		if event.kind=="burst" and event.code=="F":
			burst = true
			print("burst=",event)
	assert(burst==label.ends_with("burst") and fx.echo.visible==label.begins_with("clone"))
	var stats := {state=label,cut=fx.cut.stats(),glow=fx.glow.stats(),seals=fx.seal_count,
		gpu_emitters=0,cpu_emitters=0,draws=[],frame_us=[]}
	for type in ["GPUParticles3D","GPUParticles2D","CPUParticles3D","CPUParticles2D"]:
		for node in scene.find_children("*",type,true,false):
			if node.emitting:
				stats["gpu_emitters" if type.begins_with("GPU") else "cpu_emitters"] += 1
	for i in WARMUP:
		await RenderingServer.frame_post_draw
	var started := Time.get_ticks_usec()
	var last := started
	for i in SAMPLES:
		await RenderingServer.frame_post_draw
		var now := Time.get_ticks_usec()
		stats.frame_us.append(now-last)
		stats.draws.append(int(Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)))
		last = now
	stats.ms = (last-started)/1000.0/SAMPLES
	stats.fps = 1000.0/stats.ms
	stats.primitives = int(Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME))
	stats.static_bytes = int(Performance.get_monitor(Performance.MEMORY_STATIC))
	stats.video_bytes = int(Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED))
	print(JSON.stringify(stats))
	if label=="clone":
		var result := root.get_texture().get_image().save_png(out.path_join("clone.png"))
		if result!=OK:
			push_error(error_string(result))
			quit(1)
