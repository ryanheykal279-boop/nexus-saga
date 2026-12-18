extends SceneTree
## Staged visual checks using the live match scenes and renderer.
## godot --resolution 1280x720 --audio-driver Dummy --fixed-fps 60 \
##   --script tests/e12/capture.gd -- review/E12/visual
## Append image names (without .png) to repeat only selected captures.
var out: String
var wanted: PackedStringArray
var scene
var sim
var cam

func _initialize() -> void:
	run.call_deferred()

func capture(id: String) -> bool:
	return wanted.is_empty() or id in wanted

func shot(id: String) -> void:
	if not capture(id):
		return
	await process_frame
	await RenderingServer.frame_post_draw
	var img := root.get_texture().get_image()
	print(id, " ",img.get_size()," draws=",int(Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)),
		" primitives=",int(Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME)))
	var status := img.save_png(out.path_join(id+".png"))
	if status!=OK:
		push_error(error_string(status))
		quit(1)

func load_match(hero: String) -> void:
	change_scene_to_file("res://e12/"+hero+".tscn")
	await scene_changed
	scene = current_scene
	scene.set_process(false)
	scene.set_physics_process(false)
	scene.ui.set_process(false)
	sim = scene.sim
	cam = scene.camera
	if scene.jester:
		scene.actors.marisa.player.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL

func advance(frames: int) -> void:
	for i in frames:
		scene._physics_process(1.0/60)
		scene._process(1.0/60)
		scene.ui._process(1.0/60)
		if scene.jester:
			scene.actors.marisa.player.advance(1.0/60)

func follow(p: Vector2, zoom := 16.0) -> void:
	sim.hero.p = p
	cam.preferred = zoom
	cam.arrive(p)
	cam.follow(p,2,false)
	scene.ui.show()
	advance(1)

func landscape(id: String, p: Vector2, zoom: float) -> void:
	if not capture(id):
		return
	scene.ui.hide()
	cam.arrive(p)
	cam.size = zoom
	scene.actors.sync(sim,cam,0.1)
	await shot(id)

func drag(slot: int, offset: Vector2) -> void:
	var origin: Vector2 = scene.ui.button(slot)
	scene.pad.last = origin+offset*sim.aim.STICK/sim.aim.specs[slot].reach
	sim.aim.begin(sim,slot,1,origin)
	sim.aim.update(sim,1,scene.pad.last)
	assert(sim.aim.valid)

func release() -> void:
	var ok: bool = sim.aim.release(sim,1,scene.pad.last)
	assert(ok)

func run() -> void:
	var args := OS.get_cmdline_user_args()
	out = ProjectSettings.globalize_path(args[0] if args else "res://review/E12/visual")
	DirAccess.make_dir_recursive_absolute(out)
	wanted = args.slice(1)
	if capture("hana_spawn"):
		await load_match("hana")
		cam.preferred = 14.0
		advance(64)
		await shot("hana_spawn")
	await load_match("marisa")
	cam.preferred = 14.0
	advance(64)
	await shot("marisa_spawn")
	# Populate all jungle camps and launch the first wave down each lane.
	for i in 139:
		sim.step(0.05,Vector2.ZERO)
	scene._process(0.5)
	if capture("map"):
		var resolution := root.size
		root.size = Vector2i(1920,1200)
		await landscape("map",Vector2.ZERO,63)
		root.size = resolution
		await process_frame
	await landscape("top",Vector2(-23,-21),16)
	await landscape("mid",Vector2(0,0),17)
	await landscape("bottom",Vector2(21,21),17)
	await landscape("jungle",Vector2(-13,-10),14)
	await landscape("guardian",Vector2(0,-12),14)
	await landscape("tower",Vector2(-18,0),12)
	# A mid-lane meeting of both teams, using the normal formation AI.
	for i in 119:
		sim.step(0.05,Vector2.ZERO)
	follow(Vector2(-4.8,2.3),14)
	advance(5)
	await shot("wave")
	# Use the same aim stick and release path as a drag on the E button.
	follow(Vector2(-6.1,1.55),15)
	drag(2,Vector2(6.8,-1.76))
	advance(30)
	await shot("drag")
	release()
	advance(16)
	await shot("dynamite")
	advance(18)
	await shot("impact")
	advance(35)
	# The guardian survives the ultimate and shows the airborne state.
	follow(Vector2(6.1,-11.3))
	drag(4,Vector2(-6.1,-0.7))
	release()
	advance(19)
	await shot("horn")
	if capture("horn_detail"):
		# Inspect the two HONK strokes and Fat Clown without health bars.
		var pose: Transform3D = cam.transform
		var extent: float = cam.size
		scene.ui.hide()
		cam.size = 12.5
		cam.position = Vector3(2.9,1.1,-12.75)+cam.basis.z*38
		await shot("horn_detail")
		cam.transform = pose
		cam.size = extent
		scene.ui.show()
	advance(47)
	await shot("carnival")
	advance(13)
	follow(Vector2(-3.4,21.1),14)
	drag(1,Vector2(4.2,1.2))
	release()
	advance(11)
	await shot("trap")
	advance(40)
	drag(3,Vector2(5.2,-0.25))
	release()
	advance(11)
	await shot("mirror")
	advance(20)
	# Trigger the real victory signal, collapse and result screen.
	follow(Vector2(30,1.2),14)
	sim.hurt(sim.cores[1],3300,sim.hero)
	advance(25)
	await shot("damage")
	sim.hurt(sim.cores[1],9999,sim.hero)
	advance(54)
	await shot("shatter")
	advance(82)
	await shot("victory")
	if capture("marks"):
		# Compare independent per-target stacks in one controlled formation.
		await load_match("marisa")
		for i in 90:
			sim.step(0.05,Vector2.ZERO)
		follow(Vector2(-8,25.3),14)
		sim.heading = Vector2.UP
		for i in 3:
			var enemy: Dictionary = sim.add_unit("siege",1,Vector2(-12+4*i,22))
			sim.mark(enemy,i+1)
		advance(9)
		await shot("marks")
	quit()
