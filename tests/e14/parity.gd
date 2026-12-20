extends SceneTree
## Paired stock / derivative renders. One rig, exact same animation time,
## active Camera3D, MSAA and viewport on both sides of every comparison.
const Outfit = preload("res://e14/render/costume.gd")
const Hero = preload("res://prototype/marisa/MarisaHero_E08.tscn")
var subject
var cam := Camera3D.new()
var out: String
var failures:=0

func _initialize() -> void:
	run.call_deferred()

func pose(clip:String, yaw:float) -> Image:
	subject.actor.rotation.y=yaw
	subject.player.play(clip,0)
	subject.player.seek(subject.player.current_animation_length*0.38,true)
	subject.player.advance(0)
	for f in 3: await RenderingServer.frame_post_draw
	return root.get_texture().get_image()

func run() -> void:
	out=OS.get_cmdline_user_args()[0]
	DirAccess.make_dir_recursive_absolute(out)
	root.add_child(cam)
	cam.projection=Camera3D.PROJECTION_ORTHOGONAL
	cam.size=2.72
	cam.position=Vector3(0,1.21,6.1)
	cam.current=true
	subject=Hero.instantiate()
	root.add_child(subject)
	subject.get_node("Selection").hide()
	subject.player.callback_mode_process=AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	var poses=[["Idle",0.0],["Run",1.05],["SkillCast1",-0.52],["Walk",PI]]
	var images: Array[Image]=[]
	print("Renderer ",RenderingServer.get_video_adapter_name()," viewport ",root.size," camera ",cam.transform," size=",cam.size," AA=",root.msaa_3d)
	for p in poses:
		images.append(await pose(p[0],p[1]))
		if images.back().save_png(out.path_join(p[0]+"_source.png"))!=OK: failures+=1
	if not Outfit.apply(subject): quit(1); return
	for i in poses.size():
		var img:=await pose(poses[i][0],poses[i][1])
		if img.save_png(out.path_join(poses[i][0]+"_batched.png"))!=OK: failures+=1
		var prev:=images[i].get_data()
		var post:=img.get_data()
		var delta:=0
		var peak:=0
		var total:=0
		for j in prev.size():
			var e:=absi(prev[j]-post[j])
			if e>3: delta+=1
			total+=e
			peak=maxi(e,peak)
		print(poses[i]," >3 levels channels=",delta,"/",prev.size()," mean_abs=",float(total)/prev.size()," max=",peak)
		if delta>prev.size()*0.001: failures+=1
	print("PARITY failures=",failures)
	quit(int(failures>0))
