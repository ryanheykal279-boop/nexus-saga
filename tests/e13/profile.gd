extends SceneTree
## Short Cloud wall-time sample. Use an isolated HOME and a real renderer,
## 1280x720, no --fixed-fps, no concurrent export or gallery.
const N := 20
var app

func _initialize() -> void:
	run.call_deferred()

func sample(label: String) -> void:
	for i in 8:
		await RenderingServer.frame_post_draw
	var calls := 0.0
	var start := Time.get_ticks_usec()
	for i in N:
		await RenderingServer.frame_post_draw
		calls += Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)
	var ms := float(Time.get_ticks_usec()-start) / (1000.0*N)
	print("%s frames=%d mean_ms=%.2f throughput_fps=%.2f mean_draws=%.1f static_bytes=%d video_bytes=%d" % [
		label,N,ms,1000.0/ms,calls/N,Performance.get_monitor(Performance.MEMORY_STATIC),
		Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED)])

func run() -> void:
	change_scene_to_file("res://e13/main.tscn")
	await scene_changed
	app = current_scene
	app.go("loading")
	app.go("main")
	print("Cloud ",RenderingServer.get_video_adapter_name()," ",root.size," cap=",Engine.max_fps)
	for i in 2:
		app.choose(i)
		while app.arena==null and not app.failed:
			await process_frame
		if app.failed:
			quit(1)
			return
		await sample("Hana main" if i==0 else "Marisa main")
	app.go("select")
	await sample("Marisa select")
	print("PROFILE COMPLETE")
	quit()
