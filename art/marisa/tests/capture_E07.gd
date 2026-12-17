extends SceneTree
## Godot --fixed-fps 20 --script /path/to/capture_E07.gd -- OUTPUT_DIR [only_one_name]
const SHOTS := [
	["top_down_gameplay", 0, "Idle", 0.25, 0.4],
	["three_quarter_gameplay", 1, "Idle", 0.6, 0.05],
	["close_up", 2, "Idle", 0.55, 0.0],
	["move_run", 1, "Run", 0.1, 0.37],
	["basic_attack", 1, "BasicAttack", 0.5, -1.10],
	["skill_cast", 1, "SkillCast1", 0.9, -0.05],
	["walk", 1, "Walk", 0.50, -1.34],
	["hit_reaction", 1, "HitReaction", 0.2, 0.0],
	["death_fall", 1, "DeathFall", 1.5, 0.72],
	["blink", 2, "Idle", 1.35, 0.15],
]
func _initialize() -> void:
	capture.call_deferred()

func capture() -> void:
	var args := OS.get_cmdline_user_args()
	var arena = load("res://prototype/marisa/MarisaTestArena_E07.tscn").instantiate()
	root.add_child(arena)
	var hero = arena.hero
	hero.frozen = true
	var count := 0
	for row in SHOTS:
		if args.size() > 1 and args[1] != row[0]:
			continue
		hero.actor.rotation.y = row[4]
		hero.state = row[2]
		hero.player.play(row[2],0.0)
		hero.player.seek(row[3],true)
		hero.player.pause()
		arena.set_view(row[1])
		for t in 3:
			await process_frame
		await RenderingServer.frame_post_draw
		var frame := root.get_texture().get_image()
		if frame.save_png(args[0].path_join(row[0]+".png")) != OK:
			quit(1)
			return
		print(row[0], "  ", frame.get_size(), "  ", hero.position)
		count += 1
	quit(0 if count > 0 else 1)
