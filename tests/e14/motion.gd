extends SceneTree
## Test the live E14 router and physics path with independent touch IDs.
const Prefs = preload("res://e13/prefs.gd")
const STEP := 1.0/60
var scene
var checked := 0
var failed := 0

func _initialize() -> void:
	run.call_deferred()

func check(ok: bool, label: String) -> void:
	print("PASS " if ok else "FAIL ",label)
	checked+=1
	if not ok: failed+=1

func touch(id:int, p:Vector2, down:bool, cancelled:=false) -> void:
	var e:=InputEventScreenTouch.new()
	e.index=id
	e.position=p
	e.pressed=down
	e.canceled=cancelled
	root.push_input(e,true)

func drag(id:int, p:Vector2) -> void:
	var e:=InputEventScreenDrag.new()
	e.index=id
	e.position=p
	root.push_input(e,true)

func advance(n:int) -> void:
	for i in n: scene._physics_process(STEP)

func joystick() -> void:
	var joy:Vector2=scene.ui.joy()
	var pad=scene.pad
	touch(1,joy,true)
	drag(1,joy+Vector2(4,2))
	advance(1)
	check(pad.axis()==Vector2.ZERO and scene.drive==Vector2.ZERO,"Center jitter stays still")
	drag(1,joy+Vector2.RIGHT*6)
	advance(1)
	check(pad.axis().x>0.1 and scene.sim.moving,"Slow walk just beyond dead zone")
	drag(1,joy+Vector2.RIGHT*96)
	advance(1)
	check(scene.drive.x>0.1 and scene.drive.x<1,"Acceleration starts on first physics step")
	advance(3)
	check(scene.drive==Vector2.RIGHT,"Full throw reaches maximum speed within four steps")
	drag(1,joy+Vector2.LEFT*64)
	advance(1)
	check(scene.drive.x<0,"Reversal cancels old momentum immediately")
	advance(4)
	touch(1,joy,false)
	advance(1)
	check(scene.drive.x>-1 and scene.drive.x<0,"Lift releases joystick and brakes")
	advance(2)
	check(scene.drive==Vector2.ZERO and not scene.sim.moving,"Rest within three steps")
	# A wheel event shares the mouse pointer but should not reapply
	# the dead-zone mapping to the previous mouse position.
	var click:=InputEventMouseButton.new()
	click.position=joy+Vector2.RIGHT*31
	click.button_index=MOUSE_BUTTON_LEFT
	click.pressed=true
	root.push_input(click,true)
	var saved:Vector2=pad.axis()
	var wheel:=InputEventMouseButton.new()
	wheel.position=click.position
	wheel.button_index=MOUSE_BUTTON_WHEEL_UP
	wheel.pressed=true
	root.push_input(wheel,true)
	check(saved.x>0.1 and saved==pad.axis(),"Mouse wheel during stick drag cannot change axis")
	click.pressed=false
	root.push_input(click,true)

func multi() -> void:
	var joy:Vector2=scene.ui.joy()
	var attack:Vector2=scene.ui.button(0)
	var e:Vector2=scene.ui.button(2)
	var pad=scene.pad
	var w=scene.sim
	var aim=w.aim
	aim.auto_target=false
	touch(2,joy,true)
	drag(2,joy+Vector2(27,0))
	var saved:Vector2=pad.axis()
	touch(3,e,true)
	drag(3,e+Vector2.RIGHT*60)
	touch(4,attack,true)
	check(pad.move_id==2 and aim.owner==3 and aim.valid and pad.basic_id==4,"Move, aim and attack have independent owners")
	touch(2,attack,true)
	touch(5,attack,true)
	touch(6,joy,true)
	touch(5,attack,false)
	touch(6,joy,false)
	check(pad.move_id==2 and pad.axis()==saved and pad.basic_held and aim.owner==3,"Duplicate and spare fingers cannot steal controls")
	touch(4,attack,false,true)
	check(not pad.basic_held and pad.move_id==2 and aim.owner==3,"System attack cancellation leaves aim and movement")
	drag(3,e+Vector2.RIGHT*(aim.CANCEL+5))
	check(not aim.valid and aim.offset==Vector2.ZERO,"Exiting the ring clears stale preview")
	drag(3,e+Vector2.RIGHT*95)
	check(aim.valid and absf(aim.offset.length()-aim.specs[2].reach)<0.001,"Returning to ring restores bounded range")
	touch(3,e,false,true)
	check(aim.slot<0 and pad.axis()==saved and w.mana==500,"OS cancel consumes no mana and preserves move")
	touch(3,e,true)
	drag(3,e+Vector2.RIGHT*72)
	var esc:=InputEventKey.new()
	esc.keycode=KEY_ESCAPE
	esc.pressed=true
	root.push_input(esc,true)
	esc.pressed=false
	root.push_input(esc,true)
	touch(3,e,false)
	check(aim.owner==-1 and pad.move_id==2 and w.arsenal.shots.is_empty() and not paused,"Escape releases only aim")
	touch(3,e,true)
	drag(3,e+Vector2.RIGHT*72)
	advance(2)
	scene.pause_game(true)
	check(scene.drive==Vector2.ZERO and pad.axis()==Vector2.ZERO and aim.owner<0,"Pause clears capture and braking inertia")
	scene.pause_game(false)
	touch(3,e+Vector2.RIGHT*72,false)
	check(w.arsenal.shots.is_empty() and aim.remaining[2]==0,"Stale release after pause cannot cast")

func lock_and_hit() -> void:
	var w=scene.sim
	var cam=scene.camera
	w.hero.p=Vector2(-6.2,0.0)
	cam.arrive(w.hero.p)
	var one=w.add_unit("siege",1,w.hero.p+Vector2(3,0))
	var two=w.add_unit("siege",1,one.p+Vector2(0.06,0))
	scene.actors.sync(w,cam,0)
	var point:Vector2=cam.unproject_position(scene.actors.anchor(two))
	touch(4,point,true)
	touch(4,point,false)
	check(w.locked==two,"Health bar can lock the nearest enemy")
	scene.lock_at(scene.ui.project(one.p,1.0))
	check(w.locked==two,"Near-tie keeps the existing lock")
	two.hidden=true
	scene.lock_at(scene.ui.project(one.p,1.0))
	check(w.locked==one,"A hidden target cannot keep priority")
	w.aim.auto_target=true
	var attack:Vector2=scene.ui.button(0)
	touch(5,attack,true)
	touch(5,attack,false)
	check(scene.ui.hit_confirm==0 and not w.arsenal.shots.is_empty(),"No early impact pulse on attack input")
	advance(12)
	check(one.hp<one.max_hp and scene.ui.hit_confirm>0,"Basic attack pulse begins at confirmed contact")
	scene.ui._process(0.25)
	check(scene.ui.hit_confirm==0,"Impact pulse expires")

func camera() -> void:
	var cam=scene.camera
	cam.preferred=18
	cam.arrive(Vector2.ZERO)
	cam.follow(Vector2.ZERO,1.0,false)
	cam.follow(Vector2(5.5,0),STEP,true)
	check(cam.focus.x>1.4 and cam.focus.x<5.5 and cam.size>18,"Dash catch-up stays smooth and widens the view")
	var before:float=cam.size
	cam.follow(Vector2(5.5,0),STEP,false)
	check(is_equal_approx(cam.size,before),"Aim release briefly holds framing")
	cam.follow(Vector2(5.5,0),1.0,false)
	check(absf(cam.size-18.0)<0.05,"Framing settles to manual zoom")
	Prefs.reduced=true
	cam.arrive(Vector2.ZERO)
	var pos:Vector3=cam.position
	cam.horn(Vector2(4,0))
	cam.impact(0.5)
	cam.follow(Vector2.ZERO,STEP,true,Vector2.ONE)
	check(cam.position.is_equal_approx(pos) and cam.size==cam.preferred,"Reduced motion suppresses automatic zoom, shake and horn lead")
	Prefs.reduced=false

func run() -> void:
	change_scene_to_file("res://e13/marisa.tscn")
	await scene_changed
	scene=current_scene
	scene.set_process(false)
	scene.set_physics_process(false)
	advance(105)
	joystick()
	multi()
	lock_and_hit()
	camera()
	unload_current_scene()
	await process_frame
	print("E14 motion checks=",checked," failures=",failed)
	quit(int(failed>0))
