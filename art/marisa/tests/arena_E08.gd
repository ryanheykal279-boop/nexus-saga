extends SceneTree
const PATH := "res://prototype/marisa/MarisaTestArena_E08.tscn"
var arena
var game
var hero
var sound
var errors := []
var checks := 0
var voices := {}
var clips := {}
var audio := {}
var cases := 0

func _initialize() -> void:
	run.call_deferred()

func check(ok: bool, label: String) -> void:
	checks+=1
	if not ok and label not in errors:
		errors.append(label)
		push_error(label)

func key(code: int, down := true) -> void:
	var ev := InputEventKey.new()
	ev.keycode=code
	ev.pressed=down
	Input.parse_input_event(ev)
	Input.flush_buffered_events()

func tap(code: int) -> void:
	key(code)
	key(code,false)

func seek_frames(n: int) -> void:
	for i in n:
		arena.advance()
		hero.player.advance(1.0/60.0)
		arena.clone.player.advance(1.0/60.0)

func history(n: String, frame: int) -> bool:
	for event in sound.history:
		if event[1]==n and frame==event[0]:
			return true
	return false

func record() -> void:
	for row in sound.history:
		if sound.channels.has(row[1]):
			audio[row[1]]=true

func pose(clip: String) -> void:
	check(hero.player.current_animation==clip,"animation "+clip)
	clips[clip]=true
	for i in hero.skeleton.get_bone_count():
		var xf: Transform3D = hero.skeleton.get_bone_global_pose(i)
		check(xf.is_finite() and absf(xf.basis.determinant()-1.0)<0.001,"bone "+str(i))

func controls(stacks: int) -> void:
	for view in 3:
		tap(KEY_1+view)
		check(arena.view==view,"camera "+str(view))
		for multiple in [false,true]:
			for cmd in [KEY_SPACE,KEY_Q,KEY_E,KEY_SHIFT,KEY_R]:
				tap(KEY_G)
				if multiple:
					tap(KEY_T)
					tap(KEY_T)
				if stacks>0:
					for d in game.enemies:
						game.mark(d,stacks)
				arena.pinned=true
				arena.point=game.enemies[0].p
				var code: String = arena.KEYS[cmd]
				tap(cmd)
				check(game.cooldown(code)==game.SKILLS[code].cd,code+" command")
				var mp: int = game.mana
				tap(cmd)
				check(mp==game.mana,"auto-repeat "+code)
				if code=="F":
					seek_frames(10)
					pose("Run")
					check(arena.clone.visible and game.fx.any(func(e):return e.kind=="trail") and history("dash",0),"clone trail")
					seek_frames(264)
					check(not arena.clone.visible and game.mirror.is_empty(),"clone hidden")
					# Passive runes remain valid until four seconds after detonation.
					seek_frames(212)
				else:
					var delay: int = game.SKILLS[code].delay
					seek_frames(delay-1)
					check(not game.pending.is_empty() and game.enemies[0].hits==0,"pending "+code)
					pose("BasicAttack" if code=="A" else "SkillCast1")
					seek_frames(1)
					check(game.pending.is_empty() and not game.fx.is_empty(),"resolution "+code)
					if code=="Q":
						check(history("trap",18) and history("stun",18) and game.enemies[0].marks==mini(3,stacks+1),"trap timing")
					if code=="E":
						check(history("dynamite",36) and history("mark",36),"card timing")
					if code=="R":
						check(history("horn",0) and history("impact",54) and history("zone",54),"horn timing")
					if code=="A":
						check(history("basic",0) and game.enemies[0].last==(104 if stacks==3 else 90),"basic timing")
					if multiple and code in ["R","E"]:
						for d in game.enemies:
							check(d.hits==1,"aoe once "+code)
					seek_frames(255)
				check(arena.used==0 and game.fx.is_empty(),"expiry "+code)
				pose("Idle")
				var start: Vector2 = game.pos
				key(KEY_D)
				seek_frames(3)
				key(KEY_D,false)
				check(start.distance_to(game.pos)>0.1,"movement after "+code)
				cases+=1
				record()

func run() -> void:
	arena=load(PATH).instantiate()
	root.add_child(arena)
	hero=arena.hero
	sound=arena.sound
	game=arena.game
	for i in 5:
		await physics_frame
	check(game.tick>0,"live physics")
	pose("Idle")
	check(hero.skeleton.get_bone_count()==53 and hero.materials.size()==28,"rig")
	var parts: Array = hero.actor.find_children("*","MeshInstance3D",true,false)
	var shapes := 0
	for mesh in parts:
		shapes+=mesh.get_blend_shape_count()
		check(mesh.skin!=null and mesh.get_active_material(0) is ShaderMaterial,"skin")
	check(parts.size()==236 and shapes==119,"parts and shapes")
	key(KEY_W)
	for i in 7:
		await physics_frame
	key(KEY_W,false)
	pose("Run")
	arena.testing=true
	for h in [hero,arena.clone]:
		h.player.callback_mode_process=AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	sound.voice_triggered.connect(func(id,_line,frame):voices[id]=frame)
	for channel in sound.channels.values():
		check(channel.stream is AudioStreamWAV and channel.stream.get_length()>0.15,"sound resource")
	check(sound.voice_slots.size()==11 and sound.voice.stream==null,"empty voice setup")
	for slot in sound.voice_slots.values():
		check(slot==null,"no voice")
	for n in 4:
		controls(n)
		await process_frame
	tap(KEY_G)
	tap(KEY_1)
	tap(KEY_P)
	check(game.pursuit,"patrol")
	tap(KEY_P)
	tap(KEY_V)
	seek_frames(1)
	check(not arena.bots[0].visible,"cloak")
	arena.point=game.enemies[0].p
	arena.pinned=true
	tap(KEY_E)
	seek_frames(42)
	tap(KEY_R)
	seek_frames(54)
	check(arena.bots[0].visible and game.enemies[0].marks==3,"combo reveal")
	seek_frames(120)
	check(not arena.bots[0].visible,"cloak restored")
	tap(KEY_G)
	var hud = arena.get_node("HUD")
	hud.press(hud.pivot()+Vector2(44,0),1,true)
	seek_frames(3)
	pose("Walk")
	check(game.pos!=game.HOME,"stick")
	hud.press(hud.pivot(),1,false)
	hud.press(Vector2(512,405),2,true)
	check(arena.pinned,"touch aim")
	tap(KEY_ESCAPE)
	check(not arena.pinned,"auto aim")
	for i in 5:
		tap(KEY_G)
		hud.press(hud.button(i),2,true)
		check(game.cooldown(hud.CODES[i])>0,"touch "+str(i))
	tap(KEY_G)
	seek_frames(600)
	check(history("MARISA_IDLE",600) and history("MARISA_RESPAWN",6),"idle and reset voices")
	for i in 4:
		tap(KEY_H)
		seek_frames(14)
		pose("HitReaction")
	check(game.hp==300 and history("MARISA_LOW",654),"low threshold")
	tap(KEY_K)
	seek_frames(75)
	pose("DeathFall")
	seek_frames(30)
	check(hero.state==&"DeathFall" and not hero.player.is_playing(),"fall held")
	check(sound.voice.stream==null and not sound.voice.playing,"silent voice")
	record()
	tap(KEY_G)
	check(game.hp==1200 and game.enemies.size()==1 and arena.bots.size()==1 and game.fx.is_empty(),"reset")
	for i in 10:
		tap(KEY_T)
	check(game.enemies.size()==8,"dummy cap")
	tap(KEY_P)
	seek_frames(146)
	for d in game.enemies:
		for other in game.enemies:
			if d.id<other.id:
				check(d.p.distance_to(other.p)>1.14,"separation")
	tap(KEY_G)
	check(game.enemies.size()==1 and not game.pursuit and arena.bots.size()==1,"crowd reset")
	check(audio.size()==15 and voices.size()==11 and clips.size()==7,"coverage")
	check(voices.get("MARISA_CAUGHT")==24,"trap voice offset")
	var result := {"cases":cases,"checks":checks,"voice_ids":voices.keys(),"sfx":audio.keys(),"clips":clips.keys(),
		"shapes":shapes,"meshes":parts.size(),"errors":errors,"godot":Engine.get_version_info().string}
	print(result)
	var out := FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE)
	out.store_string(JSON.stringify(result,"  ")+"\n")
	out.close()
	sound.reset()
	# Fixed-FPS tests can outpace the audio driver. Drain its stop requests.
	for i in 26:
		OS.delay_msec(10)
		await process_frame
	arena.queue_free()
	for i in 5:
		await process_frame
	quit(int(not errors.is_empty()))
