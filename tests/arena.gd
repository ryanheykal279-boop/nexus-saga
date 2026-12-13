extends SceneTree

const TRAINING := preload("res://game/arena/training.tscn")
var arena
var checks := 0
var failures := 0

func _initialize() -> void:
	run.call_deferred()

func check(condition: bool, description: String) -> void:
	checks += 1
	if not condition:
		failures += 1
		push_error(description)

func touch(finger: int, point: Vector2, down: bool) -> void:
	var event := InputEventScreenTouch.new()
	event.index = finger
	event.position = point
	event.pressed = down
	root.push_input(event, true)

func run() -> void:
	arena = TRAINING.instantiate()
	root.add_child(arena)
	await process_frame
	arena.set_physics_process(false)
	var hud: ArenaHud = arena.hud
	var stick := hud.controls.center()
	var hero: Fighter = arena.hero
	var guardian: Fighter = arena.guardian
	var animator: AnimationPlayer = arena.visuals.animators[hero]
	var skeleton: Skeleton3D = hero.find_children("*", "Skeleton3D", true, false)[0]
	check(skeleton.get_bone_count() == 3, "Imported skin skeleton")
	for clip in ["Idle", "Move", "Cast"]:
		check(animator.has_animation(clip) and animator.get_animation(clip).length > 0, clip)
	animator.play("Idle")
	animator.seek(0.0, true)
	var core := skeleton.find_bone("Core")
	var start := skeleton.get_bone_pose_position(core)
	animator.seek(1.0, true)
	check(start.distance_to(skeleton.get_bone_pose_position(core)) > 0.04, "Animated bone pose")
	for language in 3:
		hud.copy.language = language
		for key in ArenaText.COPY:
			for ch in hud.copy.label(key):
				if not ArenaHud.FONT.has_char(ch.unicode_at(0)):
					check(false, "Missing glyph " + ch)
	check(hud.copy.label("won") == "勝利", "Language switch")
	var before := hero.position
	touch(4, stick + Vector2(80, 0), true)
	touch(7, hud.controls.action_pos(0), true)
	arena._physics_process(0.1)
	check(guardian.health < guardian.max_health, "Multitouch attack")
	check(hero.position.distance_to(before) > 0.4, "Multitouch walk")
	check(animator.current_animation == "Cast", "Cast animation")
	touch(7, hud.controls.action_pos(0), false)
	check(hud.controls.stick_id == 4 and not hud.controls.attacking(), "Independent release")
	var drag := InputEventScreenDrag.new()
	drag.index = 4
	drag.position = stick + Vector2.UP * 80
	root.push_input(drag, true)
	check(hud.controls.movement().y < -0.9, "Touch drag")
	touch(4, stick, false)
	check(hud.controls.movement() == Vector2.ZERO, "Stop on release")
	touch(5, Vector2(hud.size.x-52,52), true)
	var frozen: float = arena.clock
	arena._physics_process(0.5)
	check(arena.paused and arena.clock == frozen, "Freeze during pause")
	touch(5, hud._dialog_button().get_center(), true)
	check(not arena.paused, "Resume")
	before = hero.position
	touch(2, hud.controls.action_pos(2), true)
	arena._physics_process(0.01)
	check(before.distance_to(hero.position) > 3.5, "Dash touch")
	hero.damage(9999)
	arena.ai_cooldown = 10.0 # Isolate respawn from an immediate guardian hit.
	arena._physics_process(3.9)
	check(not hero.visible and hero.health == 0, "Respawn delay")
	arena._physics_process(0.2)
	check(hero.visible and hero.health == hero.max_health, "Respawn")
	guardian.damage(9999)
	hero.position = Vector3(10,0,0)
	arena.enemy_base.health = 1
	touch(3,hud.controls.action_pos(0),true)
	arena._physics_process(0.02)
	check(arena.winner == Fighter.Team.AZURE, "Destruction of opponent base wins")
	frozen = arena.clock
	arena._physics_process(1.0)
	check(arena.clock == frozen, "Victory stops simulation")
	arena.free()
	arena = TRAINING.instantiate()
	root.add_child(arena)
	arena.home.damage(1000)
	check(arena.winner == Fighter.Team.CRIMSON, "Destruction of own base loses")
	arena.free()
	# Play an entire training round using only touch, with normal HP and cooldowns.
	arena = TRAINING.instantiate()
	root.add_child(arena)
	arena.set_physics_process(false)
	hud = arena.hud
	touch(1, hud.controls.action_pos(0), true)
	var axis := Vector2(arena.camera.basis.z.z, arena.camera.basis.z.x).normalized()
	touch(0, hud.controls.center() + axis * 81, true)
	for frame in 1800:
		if arena.hero.position.x > 10 and hud.controls.stick_id != -1:
			touch(0, hud.controls.center(), false)
		if frame % 123 == 0:
			touch(2, hud.controls.action_pos(1), true)
			touch(2, hud.controls.action_pos(1), false)
		arena._physics_process(1.0 / 30.0)
		if arena.winner != -1:
			break
	check(arena.winner == Fighter.Team.AZURE, "Complete training match by touch")
	arena.free()
	print("Arena: %d/%d passed" % [checks - failures, checks])
	quit(1 if failures else 0)
