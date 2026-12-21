extends SceneTree
## Recreate both battle scenes and the menu, retaining only weak references.
const P = preload("res://e13/prefs.gd")
var discarded:Array[WeakRef]=[]
var failures:=0

func _initialize()->void:
	run.call_deferred()

func check(ok:bool,label:String)->void:
	if not ok: failures+=1
	print("PASS " if ok else "FAIL ",label)

func run()->void:
	var floor_count:=0
	var warmed:=0
	for cycle in 4:
		for which in ["marisa","hana","main"]:
			if which=="main": P.entry="main"
			change_scene_to_file("res://e13/"+which+".tscn")
			await scene_changed
			var s=current_scene
			discarded.append(weakref(s))
			if which=="main":
				for i in 4:
					s.choose(i%2)
					s.stage.present(i%2,Vector2(640,360),480)
					discarded.append(weakref(s.stage.actor))
					await process_frame
				for i in 180:
					if s.arena!=null and s.arena.resource_path==s.MATCHES[s.hero]: break
					await process_frame
				check(s.arena!=null and s.arena.resource_path.ends_with("marisa.tscn"),"Latest requested arena")
			else:
				discarded.append(weakref(s.actors))
				if s.jester: discarded.append(weakref(s.effects.echo))
				s.settings()
				await process_frame
				P.set_preset(cycle)
				s.close_settings()
				check(s.effects.quality==cycle and s.wild._detail==cycle and s.map.noise_atlas.get_width()==[128,192,288,384][cycle],"Apply quality after pause "+which)
				s.pause_game(false)
				s.set_physics_process(false)
				for i in 130: s._physics_process(1./60)
				s._process(1./60)
				if s.jester:
					for entry in [[0.38,&"Walk"],[0.85,&"Run"],[0.52,&"Run"],[0.43,&"Walk"],[0.0,&"Idle"]]:
						if entry[0]==0.38: s.actors.marisa._start(&"Idle",0)
						s.actors.stride=entry[0]
						s.sim.moving=entry[0]>0
						s.actors.sync(s.sim,s.camera,1./60)
						check(s.actors.marisa.state==entry[1],"Gait at "+str(entry[0]))
				else:
					for span in [14,25,29]:
						s.camera.size=span
						s.actors.sync(s.sim,s.camera,0)
						check(s.actors.hana.control.current in [0,1,2] and s.actors.hana.actor.mesh!=null,"Hana gameplay LOD at "+str(span))
			unload_current_scene()
			for i in 4: await process_frame
			for ref in discarded:
				if ref.get_ref()!=null: failures+=1
			discarded.clear()
		var nodes:=int(Performance.get_monitor(Performance.OBJECT_NODE_COUNT))
		var orphans:=int(Performance.get_monitor(Performance.OBJECT_ORPHAN_NODE_COUNT))
		var memory:=int(Performance.get_monitor(Performance.MEMORY_STATIC))
		if cycle==0:
			floor_count=nodes
			warmed=memory
		print("cycle=",cycle," nodes=",nodes," orphan=",orphans," static=",memory," delta=",memory-warmed)
		check(nodes==floor_count and orphans==0,"Node baseline restored")
	print("LIFECYCLE failures=",failures)
	quit(int(failures>0))
