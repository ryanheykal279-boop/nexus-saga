extends SceneTree
## Render the UI itself. Staged match events are independent of the input suite.
## Run with a fresh HOME, --fixed-fps 10 --resolution 1280x720 and -- output_dir.
const Words = preload("res://e12/ui/locale.gd")
const Safe = preload("res://e13/safe.gd")
var out: String
var app
var match_view
var failed := false

func _initialize() -> void:
	run.call_deferred()

func wait_frames(n:int) -> void:
	for i in n:
		await process_frame

func snap(id:String,n:=5) -> void:
	await wait_frames(n)
	await RenderingServer.frame_post_draw
	var stats := [id, root.size, int(Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)),
		int(Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME)),
		int(Performance.get_monitor(Performance.MEMORY_STATIC)), int(Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED))]
	var file := out.path_join(id+".png")
	if root.get_texture().get_image().save_png(file)!=OK: failed=true
	print("%s %s draws=%d primitives=%d static=%d video=%d" % stats)

func battle(win:bool) -> void:
	change_scene_to_file("res://e13/marisa.tscn" if win else "res://e13/hana.tscn")
	await scene_changed
	match_view=current_scene
	var s=match_view
	var w=s.sim
	s.set_physics_process(false)
	for i in 140: s._physics_process(1.0/60.0)
	w.hero.p=Vector2(-3.4,21.1) if win else Vector2(-12,0)
	s.camera.arrive(w.hero.p)
	s.camera.preferred=16
	s.camera.follow(w.hero.p,2,false)
	if win:
		var p:Vector2=s.ui.button(2)
		s.pad.last=p+Vector2(-69,-50)
		w.aim.begin(w,2,1,p)
		w.aim.update(w,1,s.pad.last)
		assert(w.aim.valid)
		await snap("hud")
		s.pad.clear(w.aim)
		s.pause_game(true)
		await snap("pause",3)
		s.pause_game(false)
	else:
		await snap("hana_hud")
	w.hurt(w.cores[1 if win else 0],9999,w.hero)
	s.finale=2.1
	await snap("victory" if win else "defeat")

func run() -> void:
	out=OS.get_cmdline_user_args()[0]
	DirAccess.make_dir_recursive_absolute(out)
	change_scene_to_file("res://e13/main.tscn")
	await scene_changed
	app=current_scene
	print("Godot ",Engine.get_version_info().string," · ",RenderingServer.get_video_adapter_name())
	await snap("splash",9)
	for id in ["logo","loading","main"]:
		app.go(id)
		await snap(id,7)
	app.choose(1)
	await snap("marisa_main",7)
	for id in ["select","lobby","detail","skills","skins","mode","prep","profile","settings","language","graphics","audio"]:
		app.go(id)
		await snap(id)
	Words.language=2
	root.size=Vector2i(1024,768)
	Safe.simulated=Vector4(16,30,60,20)
	app.go("select")
	await snap("tablet_ja",7)
	Words.language=1
	root.size=Vector2i(800,450)
	Safe.simulated=Vector4(44,8,8,26)
	app.choose(0)
	app.go("lobby")
	await snap("small_en",7)
	root.size=Vector2i(1440,720)
	Safe.simulated=Vector4(84,12,16,24)
	app.go("main")
	await snap("wide_en",7)
	root.size=Vector2i(1280,720)
	Words.language=0
	Safe.simulated=Vector4.ZERO
	await battle(true)
	await battle(false)
	unload_current_scene()
	await wait_frames(3)
	quit(1 if failed else 0)
