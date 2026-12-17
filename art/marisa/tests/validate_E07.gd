extends SceneTree
## Headless integration test. Pass a new JSON path after --.
const BASE := "res://prototype/marisa/"
const LENGTHS := {"Idle":2.0,"Walk":1.0,"Run":1.0,"BasicAttack":1.0,
		"SkillCast1":1.5,"HitReaction":0.8,"DeathFall":1.5}
var errors: Array[String] = []
var result := {}
var soles := []
var sk: Skeleton3D
var player: AnimationPlayer
var hero
var arena
var face: MeshInstance3D
var pupil: MeshInstance3D

func _initialize() -> void:
	run.call_deferred()

func check(ok: bool, msg: String) -> void:
	if not ok and msg not in errors:
		errors.append(msg)
		push_error(msg)

func geometry() -> void:
	var parts := sk.find_children("*","MeshInstance3D",true,false)
	var triangles := 0
	var shapes := 0
	var mats := {}
	for part: MeshInstance3D in parts:
		check(part.skin != null and part.skin.get_bind_count()==53 and part.get_node(part.skeleton)==sk,part.name+" skin")
		if "continuous_anatomy" in part.name:
			face = part
		if "Pupil_L" in part.name:
			pupil = part
		shapes += part.get_blend_shape_count()
		for s in part.mesh.get_surface_count():
			var mat = part.get_active_material(s)
			var code := part.mesh.surface_get_material(s).resource_name
			mats[code] = true
			check(mat is ShaderMaterial and mat.shader != null and mat == hero.materials[code],part.name+" shader")
			triangles += int(part.mesh.surface_get_array_index_len(s)/3.0)
			if "Sole_" in part.name or "Curled_shoe" in part.name:
				soles.append(part.mesh.surface_get_arrays(s))
	result.geometry = {"parts":parts.size(),"triangles":triangles,"bones":sk.get_bone_count(),
		"shapes":shapes,"materials":mats.size(),"shoe_surfaces":soles.size()}
	check(parts.size()==236 and sk.get_bone_count()==53 and triangles==172294 and mats.size()==28,"inventory")
	check(shapes==119 and face.get_blend_shape_count()==15 and pupil.get_blend_shape_count()==4,"face")
	check(soles.size()>=4,"shoes")

# Recompute imported skinning for shoes and outsoles, relative to the scaled pivot.
func shoe_height() -> float:
	var skin := face.skin
	var transforms: Array[Transform3D] = []
	for i in skin.get_bind_count():
		var bone := sk.find_bone(skin.get_bind_name(i))
		transforms.append(sk.get_bone_global_pose(bone)*skin.get_bind_pose(i))
	var bottom := INF
	for a in soles:
		var verts: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
		var ids: PackedInt32Array = a[Mesh.ARRAY_BONES]
		var weights: PackedFloat32Array = a[Mesh.ARRAY_WEIGHTS]
		@warning_ignore("integer_division")
		var stride := ids.size()/verts.size()
		for i in verts.size():
			var y := 0.0
			for j in stride:
				var k := i*stride+j
				if weights[k] > 0.0:
					y += weights[k]*(transforms[ids[k]]*verts[i]).y
			bottom = minf(bottom,y)
	return bottom * hero.actor.scale.y

func sample(clip: String, channels: Array) -> Dictionary:
	var animation := player.get_animation(clip)
	var count := roundi(animation.length*20.0)+1
	check(is_equal_approx(animation.length,LENGTHS[clip]) and animation.get_track_count()==173,clip+" tracks")
	check((animation.loop_mode == Animation.LOOP_LINEAR) == (clip in hero.LOOPS),clip+" loop")
	for i in animation.get_track_count():
		var path := animation.track_get_path(i)
		check(hero.actor.has_node(NodePath(path.get_concatenated_names())),clip+" missing node")
		check(animation.track_get_key_count(i)==count,clip+" keys")
	var prev: Array[Quaternion] = []
	var first: Array[Quaternion] = []
	var step := 0.0
	var seam := 0.0
	var lowest := INF
	var lift := -INF
	var blink := 0.0
	var gaze := 0.0
	var tip_motion := 0.0
	var initial := Vector3.ZERO
	player.play(clip,0.0)
	for f in count:
		player.seek(float(f)/20.0,true)
		compare_sample(channels,f)
		var y := shoe_height()
		lowest = minf(lowest,y)
		lift = maxf(lift,y)
		for i in sk.get_bone_count():
			var q := sk.get_bone_pose_rotation(i)
			check(q.is_finite() and q.is_normalized(),clip+" rotation")
			if f == 0:
				first.append(q)
				prev.append(q)
			step = maxf(step,prev[i].angle_to(q))
			prev[i]=q
			if f == count-1:
				seam=maxf(seam,first[i].angle_to(q))
		var tip := sk.get_bone_global_pose(sk.find_bone("Hand_L")).origin
		if f==0:
			initial=tip
		tip_motion=maxf(tip_motion,tip.distance_to(initial))
		blink=maxf(blink,face.get_blend_shape_value(face.find_blend_shape_by_name("Blink_L")))
		gaze=maxf(gaze,pupil.get_blend_shape_value(pupil.find_blend_shape_by_name("LookUp")))
	if clip in hero.LOOPS:
		check(seam < 0.005,clip+" seam")
	if clip=="Idle":
		check(blink>0.99,"blink")
	if clip=="SkillCast1":
		check(gaze>0.4,"look")
	check(tip_motion>0.001 and step<deg_to_rad(35),clip+" pose motion")
	check(lowest > -0.012 and lowest < 0.025,clip+" ground")
	return {"samples":count,"tracks":animation.get_track_count(),"seconds":animation.length,
		"max_step_deg":rad_to_deg(step),"end_to_start_deg":rad_to_deg(seam),
		"shoe_min":lowest,"shoe_max":lift,"hand_L_excursion":tip_motion,
		"blink_L_peak":blink,"look_up_peak":gaze}

func key(code: int, down: bool) -> void:
	var e := InputEventKey.new()
	e.keycode = code
	e.pressed = down
	Input.parse_input_event(e)
	Input.flush_buffered_events()

func controls() -> void:
	hero.frozen=false
	hero.command(&"Reset")
	var right: Vector3 = arena.camera.global_basis.x
	var dirs := []
	for row in [[KEY_D],[KEY_D,KEY_S],[KEY_S],[KEY_S,KEY_A],[KEY_A],[KEY_A,KEY_W],[KEY_W],[KEY_W,KEY_D]]:
		for k in row:
			key(k,true)
		var start: Vector3 = hero.position
		for i in 5:
			await physics_frame
		var v: Vector3 = hero.position - start
		v.y=0
		var expected := right.rotated(Vector3.UP,-PI*dirs.size()/4.0)
		check(hero.state==&"Walk" and v.length()>0.1 and v.normalized().dot(expected)>0.999,"walk "+str(row))
		dirs.append([v.normalized().x,v.normalized().z])
		for k in row:
			key(k,false)
		await physics_frame
		await physics_frame
		check(hero.state==&"Idle","idle release")
	result.walk_directions=dirs
	key(KEY_SHIFT,true)
	key(KEY_RIGHT,true)
	for i in 9:
		await physics_frame
	check(hero.state==&"Run" and player.current_animation==&"Run","run key")
	key(KEY_SHIFT,false)
	key(KEY_RIGHT,false)
	await physics_frame
	await physics_frame
	var hud = arena.get_node("HUD")
	hud.press(hud.pivot()+Vector2(0,56),2,true)
	await physics_frame
	await physics_frame
	check(hero.state==&"Run","joystick")
	hud.press(hud.pivot(),2,false)
	await physics_frame
	await physics_frame
	for i in 3:
		hud.press(hud.tab(i).get_center(),0,true)
		check(arena.view==i,"tab")
	key(KEY_1,true)
	key(KEY_1,false)
	check(arena.view==0,"camera key")
	for k in [KEY_SPACE,KEY_Q,KEY_H,KEY_K]:
		key(k,true)
		key(k,false)
		var action: StringName = hero.SHORTCUTS[k]
		check(hero.state==action and player.current_animation==action,"test "+str(k))
		player.advance(0.18)
		player.advance(LENGTHS[action])
		await process_frame
		if k==KEY_K:
			check(hero.state==action and not player.is_playing(),"fall held")
			key(KEY_R,true)
			key(KEY_R,false)
		check(hero.state==&"Idle" and player.current_animation==&"Idle","return "+str(k))
	for i in 4:
		hud.press(hud.button(i).get_center(),1,true)
		check(hero.state==hero.ACTIONS[i],"touch "+str(i))
		hud.press(hud.button(4).get_center(),1,true)
		check(hero.state==&"Idle","touch reset")
	result.controls="WASD x8, Shift+Right, stick, 3 views, Space/Q/H/K/R, HUD x5"

func surface_run() -> void:
	# Exercise live AnimationPlayer and cross the raised seal in both directions.
	hero.command(&"Reset")
	player.callback_mode_process=AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_IDLE
	var lo := INF
	var hi := -INF
	var movement := 0.0
	for direction in [1,-1]:
		hero.position=Vector3(-5.0,0.01,5.0*5/12)*direction
		hero.stick=Vector2(direction,0)
		for i in 120:
			await physics_frame
			lo=minf(lo,hero.position.y)
			hi=maxf(hi,hero.position.y)
			if i>8:
				check(player.current_animation==&"Run" and player.is_playing(),"live run")
				movement=maxf(movement,player.current_animation_position)
		check(hero.position.x*direction>4.0,"seal traversal")
	check(lo<0.025 and hi>0.10 and hi<0.15 and movement>0.90,"court height and playback")
	result.floor={"min_y":lo,"max_y":hi,"physics_frames":240}
	hero.command(&"Reset")

func run() -> void:
	arena=load(BASE+"MarisaTestArena_E07.tscn").instantiate()
	root.add_child(arena)
	hero=arena.hero
	player=hero.player
	sk=hero.skeleton
	for i in 4:
		await physics_frame
	check(hero.state==&"Idle" and player.is_playing(),"autoplay")
	result.spawn_y=hero.position.y
	hero.frozen=true
	player.callback_mode_process=AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	geometry()
	result.clips={}
	result.max_shape_error=0.0
	result.max_pos_error=0.0
	result.max_quat_error=0.0
	var original := streams()
	for clip in LENGTHS:
		result.clips[clip]=sample(clip,original[clip])
	check(result.max_shape_error<0.0001 and result.max_pos_error<0.0001 and result.max_quat_error<0.0001,"source parity")
	await controls()
	await surface_run()
	result.errors=errors
	result.version=Engine.get_version_info().string
	var output := FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE)
	output.store_string(JSON.stringify(result,"  ")+"\n")
	output.close()
	print(result.geometry," errors=",errors)
	quit(0 if errors.is_empty() else 1)

# Read the independent, unsimplified sampler streams straight from the GLB.
func streams() -> Dictionary:
	var bytes := FileAccess.get_file_as_bytes(BASE+"MARISA_001_E07_godot_v001.glb")
	var length := bytes.decode_u32(12)
	var gltf: Dictionary = JSON.parse_string(bytes.slice(20,20+length).get_string_from_utf8())
	var clips := {}
	for anim in gltf.animations:
		var channels := []
		for channel in anim.channels:
			var sampler = anim.samplers[int(channel.sampler)]
			var accessor = gltf.accessors[int(sampler.output)]
			var view = gltf.bufferViews[int(accessor.bufferView)]
			var start := 28+length+int(view.byteOffset)
			var node = gltf.nodes[int(channel.target.node)]
			var values := bytes.slice(start,start+int(view.byteLength)).to_float32_array()
			if channel.target.path=="weights":
				var mesh: MeshInstance3D = sk.get_node(node.name)
				var names: Array = gltf.meshes[int(node.mesh)].extras.targetNames
				var slots := []
				for n in names:
					var slot := mesh.find_blend_shape_by_name(n)
					check(slot>=0,"blend shape "+n)
					slots.append(slot)
				channels.append([values,mesh,slots])
			else:
				channels.append([values,sk.find_bone(node.name),channel.target.path])
		clips[anim.name]=channels
	return clips

func compare_sample(channels: Array, frame: int) -> void:
	for c in channels:
		var a: PackedFloat32Array = c[0]
		if c[1] is MeshInstance3D:
			var stride: int = c[2].size()
			for i in stride:
				var err := absf(c[1].get_blend_shape_value(c[2][i])-a[frame*stride+i])
				result.max_shape_error=maxf(result.max_shape_error,err)
		elif c[2]=="translation":
			var p := frame*3
			var src := Vector3(a[p],a[p+1],a[p+2])
			result.max_pos_error=maxf(result.max_pos_error,sk.get_bone_pose_position(c[1]).distance_to(src))
		else:
			var p := frame*4
			var src := Quaternion(a[p],a[p+1],a[p+2],a[p+3])
			var q := sk.get_bone_pose_rotation(c[1])
			var err := minf((q-src).length(),(q+src).length())
			result.max_quat_error=maxf(result.max_quat_error,err)
