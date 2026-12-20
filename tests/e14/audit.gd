extends "res://tests/e12/mirror_profile.gd"
## Real GL frames. Reuse the E12 formation, slot gestures and effect counters.
const User = preload("res://e13/prefs.gd")
var logbook: FileAccess
var tier := -1

func load_match(hero: String) -> void:
	change_scene_to_file("res://e13/"+hero+".tscn")
	await scene_changed
	scene = current_scene
	scene.set_process(false)
	scene.set_physics_process(false)
	scene.ui.set_process(false)
	sim = scene.sim
	cam = scene.camera
	if scene.jester:
		scene.actors.marisa.player.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL

func record(row: Dictionary) -> void:
	logbook.store_line(JSON.stringify(row))
	logbook.flush()
	print(JSON.stringify(row))

func run() -> void:
	var args := OS.get_cmdline_user_args()
	out = args[0]
	DirAccess.make_dir_recursive_absolute(out)
	logbook = FileAccess.open(out.path_join("profile.jsonl"),FileAccess.WRITE)
	User.load_settings()
	if args.size()>1:
		tier = int(args[1])
		var prefs_script: Script = User
		prefs_script.call("set_preset",tier)
	User.apply(root)
	RenderingServer.viewport_set_measure_render_time(root.get_viewport_rid(),true)
	record({engine=Engine.get_version_info().string,device=RenderingServer.get_video_adapter_name(),size=str(root.size),tier=tier,scale=root.scaling_3d_scale,aa=root.msaa_3d})
	await load_match("marisa")
	cam.preferred=14.0
	advance(64)
	for i in 258: sim.step(0.05,Vector2.ZERO)
	follow(Vector2(-4.8,2.3),14)
	advance(5)
	describe("hero",scene.actors.model)
	describe("echo",scene.effects.echo)
	describe("wild",scene.get_node("MoonOrchard"))
	frame_at(Vector2(-4.8,2.3),14)
	await sample("wave",true)
	follow(Vector2(-3.4,21.1),14)
	drag(1,Vector2(4.2,1.2))
	release()
	advance(51)
	drag(3,Vector2(5.2,-0.25))
	release()
	advance(11)
	var fx=scene.effects
	fx.cut=counted(fx.cut,false)
	fx.glow=counted(fx.glow,true)
	var clone:Dictionary=sim.arsenal.echo
	assert(not clone.is_empty())
	fx.echo.player.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	fx.echo.player.seek(0,true)
	sim.arsenal.echo={}
	frame_at(Vector2(-1.0,21.1),14)
	await sample("hero")
	sim.arsenal.echo=clone
	await sample("clone",true)
	sim.flash(clone.p,3.0,"burst",sim.hero.p,"F")
	sim.fx.back().time=0.18
	await sample("clone_burst",true)
	sim.fx.pop_back()
	if tier<0:
		for node in [scene.ui,scene.effects,scene.actors.model,scene.get_node("MoonOrchard")]:
			node.hide()
			await sample("without_"+(node.get_script().resource_path.get_file() if node.get_script() else "hero"),false,3)
			node.show()
		var start:=Time.get_ticks_usec()
		for i in 90: advance(1)
		record({sim_and_presentation_us_per_step=(Time.get_ticks_usec()-start)/90.0})
	await load_match("hana")
	advance(136)
	follow(Vector2(-5,0),16)
	advance(8)
	frame_at(Vector2(-5,0),16)
	await sample("hana",true)
	unload_current_scene()
	for i in 4: await process_frame
	record({done=true,orphan_nodes=Performance.get_monitor(Performance.OBJECT_ORPHAN_NODE_COUNT)})
	logbook.close()
	quit()

func describe(key:String, node:Node) -> void:
	var mats:={}
	var n:=0
	var surfaces:=0
	var tris:=0
	var count:=0
	var mmi:=0
	for g in node.find_children("*","GeometryInstance3D",true,false):
		var mesh:Mesh
		var replicas:=1
		if g is MeshInstance3D:
			mesh=g.mesh
		elif g is MultiMeshInstance3D and g.multimesh:
			mesh=g.multimesh.mesh
			replicas=g.multimesh.instance_count
			mmi+=1
		if not mesh: continue
		n+=1
		count+=replicas
		for i in mesh.get_surface_count():
			var m:Material=g.material_override
			if not m: m=g.get_active_material(i) if g is MeshInstance3D else mesh.surface_get_material(i)
			if m: mats[m.get_instance_id()]=true
			surfaces+=1
			if mesh is ArrayMesh:
				tris+=maxi(mesh.surface_get_array_index_len(i),mesh.surface_get_array_len(i))*replicas/3
	record({inventory=key,geometry=n,materials=mats.size(),surfaces=surfaces,arraymesh_triangle_estimate=tris,instances=count,multimesh=mmi})

func frame_at(point: Vector2, extent:float) -> void:
	# Pin the comparison camera, independent of follow damping and aim grace.
	cam.size = extent
	cam.position = Vector3(point.x, preload("res://e12/terrain.gd").height(point)+1,point.y)+cam.basis.z*38
	scene.actors.sync(sim,cam,0)

func sample(label:String,snap:=false,n:=12) -> void:
	var fx=scene.effects
	fx.update(0)
	scene.ui.queue_redraw()
	for i in 5: await RenderingServer.frame_post_draw
	var cpu:=0.0
	var gpu:=0.0
	var draws:=0.0
	var primitives:=0.0
	var start:=Time.get_ticks_usec()
	for i in n:
		await RenderingServer.frame_post_draw
		cpu+=RenderingServer.viewport_get_measured_render_time_cpu(root.get_viewport_rid())
		gpu+=RenderingServer.viewport_get_measured_render_time_gpu(root.get_viewport_rid())
		draws+=Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)
		primitives+=Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME)
	var ms:=(Time.get_ticks_usec()-start)/1000.0/n
	var row={state=label,cam=str(cam.transform),extent=cam.size,hero=str(sim.hero.p),frames=n,ms=ms,fps=1000/ms,draws=draws/n,primitives=primitives/n,cpu_submit_ms=cpu/n,gpu_report_ms=gpu/n,static_bytes=Performance.get_monitor(Performance.MEMORY_STATIC),video_bytes=Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED),texture_bytes=Performance.get_monitor(Performance.RENDER_TEXTURE_MEM_USED)}
	if fx.cut is Counter:
		row.quads=fx.cut.active+fx.glow.active
		row.seals=fx.seal_count
	if scene.actors.hana: row.hana_lod=scene.actors.hana.control.current
	record(row)
	if snap:
		assert(root.get_texture().get_image().save_png(out.path_join(label+".png"))==OK)
