extends SceneTree
## Fixed simulation ticks. Each image starts in a fresh practice state.
const SHOTS := {
	"arena":[0,[]],
	"basic":[0,[["A",13]]],
	"debug":[0,[["T",0],["Q",37],["E",66],["L",0]]],
	"trap_hidden":[0,[["pin",Vector2(-1.1,1.3)],["Q",84]]],
	"trap_active":[1,[["Q",34]]],
	"cards":[0,[["E",19]]],
	"burst":[0,[["T",0],["E",49]]],
	"dash":[0,[["F",10]]],
	"mirror":[0,[["F",83]]],
	"horn":[1,[["R",30]]],
	"impact":[0,[["T",0],["T",0],["pin",Vector2(0.65,-0.45)],["R",65]]],
	"carnival":[0,[["E",72],["R",161]]],
	"mark_1":[1,[["Q",92]]],
	"mark_2":[1,[["R",149]]],
	"mark_3":[1,[["E",69],["R",150]]],
	"clone_root":[0,[["F",108],["R",145]]],
	"close_up":[2,[]]
}
var arena
func _initialize() -> void:
	run.call_deferred()

func run() -> void:
	var args := OS.get_cmdline_user_args()
	arena=load("res://prototype/marisa/MarisaTestArena_E08.tscn").instantiate()
	root.add_child(arena)
	arena.testing=true
	var count := 0
	for h in [arena.hero,arena.clone]:
		h.player.callback_mode_process=AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	for name in SHOTS:
		if args.size()>1 and name!=args[1]:
			continue
		arena.reset_stage()
		arena.debug=false
		arena.clone.perform(&"Idle",Vector2.ZERO)
		var plan: Array = SHOTS[name]
		for task in plan[1]:
			if task[0]=="pin":
				arena.pinned=true
				arena.point=task[1]
				continue
			if task[0]=="L":
				arena.debug=true
				continue
			arena.command(task[0])
			for i in task[1]:
				arena.advance()
				arena.hero.player.advance(1.0/60.0)
				arena.clone.player.advance(1.0/60.0)
		arena.set_view(plan[0])
		for i in 3:
			await process_frame
		await RenderingServer.frame_post_draw
		var im := root.get_texture().get_image()
		if im.save_png(args[0].path_join(str(name)+".png"))!=OK:
			quit(1)
			return
		print(name," ",im.get_size()," tick=",arena.game.tick," fx=",arena.game.fx.size()," log=",arena.game.logbook.front())
		count+=1
	quit(0 if count>0 else 1)
