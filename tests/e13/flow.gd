extends SceneTree
## End-to-end input and game-state checks for source or extracted Android assets.
## Run with --headless --fixed-fps 60 --quit-after 5000 and a fresh XDG_DATA_HOME.
## Uses only game resources, so --script may point outside a --main-pack ZIP.
const Words = preload("res://e12/ui/locale.gd")
const Prefs = preload("res://e13/prefs.gd")
const Safe = preload("res://e13/safe.gd")
const Score = preload("res://e13/combat/score.gd")
const SCREENS := ["splash","logo","loading","main","profile","settings","language",
	"graphics","audio","lobby","select","detail","skills","skins","mode","prep",
	"match","pause","victory","defeat"]
# Cutouts are simulated in viewport units, ordered left, top, right, bottom.
const WINDOWS := {
	Vector2i(1280,720): Vector4.ZERO,
	Vector2i(1440,720): Vector4(84,12,16,24),
	Vector2i(800,450): Vector4(44,8,8,26),
	Vector2i(1024,768): Vector4(16,30,60,20),
}
var seen := {}
var checks := 0
var start_time := 0

func _initialize() -> void:
	start_time = Time.get_ticks_msec()
	run.call_deferred()

func check(ok: bool, label: String) -> void:
	checks += 1
	print("PASS " if ok else "FAIL ",label)
	if not ok:
		print("E13 FLOW FAIL at check ",checks)
		quit(1)

func frames(count := 3) -> void:
	for i in count:
		await process_frame

func touch(at: Vector2, down: bool, finger := 0, cancelled := false) -> void:
	var event := InputEventScreenTouch.new()
	event.position = at
	event.pressed = down
	event.index = finger
	event.canceled = cancelled
	root.push_input(event,true)

func drag(at: Vector2, motion: Vector2, finger := 0) -> void:
	var event := InputEventScreenDrag.new()
	event.position = at
	event.relative = motion
	event.index = finger
	root.push_input(event,true)

func tap(at: Vector2, offset := Vector2.ZERO) -> void:
	touch(at,true)
	if not offset.is_zero_approx():
		drag(at+offset,offset)
	touch(at+offset,false)

func key(code: int, unicode := 0) -> void:
	for pressed in [true,false]:
		var event := InputEventKey.new()
		event.keycode = code
		event.pressed = pressed
		event.unicode = unicode
		root.push_input(event,true)

func resize_to(pixels: Vector2i) -> void:
	Safe.simulated = WINDOWS[pixels]
	root.size = pixels
	await frames()

func safe_rect() -> Rect2:
	var border := Safe.simulated
	var lo := Vector2(border.x,border.y)
	var hi := Vector2(border.z,border.w)
	return Rect2(lo,root.get_visible_rect().size-lo-hi).grow(0.1)

func fits(rects: Dictionary) -> bool:
	var safe := safe_rect()
	for id in rects:
		var rect: Rect2 = rects[id]
		if not rect.has_area() or not safe.encloses(rect):
			print(root.size," outside safe area ",safe," control ",id," at ",rect)
			return false
		for other in rects:
			if other!=id and rects[other].has_point(rect.get_center()):
				print(root.size," ambiguous controls ",id," and ",other)
				return false
	return not rects.is_empty()

func page_bounds(app) -> bool:
	var page = app.page
	var rects := {}
	var transform: Transform2D = page.get_global_transform()
	for id in page.hits:
		rects[id] = transform * page.hits[id]
	if page.has_node("Search"):
		rects["Search"] = page.get_node("Search").get_global_rect()
	if app.route=="loading" and rects.is_empty():
		return app.progress<1 or not app.stage.ready_for_hero()
	return page.is_visible_in_tree() and fits(rects)

func visit(app, route: String) -> void:
	check(app.route==route,"%s route (observed %s)" % [route,app.route])
	if seen.has(route):
		return
	seen[route] = true
	var valid := page_bounds(app)
	var initial := root.size
	for pixels in WINDOWS:
		await resize_to(pixels)
		valid = page_bounds(app) and valid
	await resize_to(initial)
	check(valid,route+" controls inside 16:9, 18:9, tablet and small safe areas")

func click(app, id: String, expected := "") -> void:
	var page = app.page
	if not page.hits.has(id):
		check(false,"Missing "+app.route+" control "+id+" among "+str(page.hits.keys()))
		await process_frame
		return
	tap(page.get_global_transform() * page.hits[id].get_center())
	await frames()
	if expected!="":
		await visit(app,expected)

func intro(app) -> void:
	await visit(app,"splash")
	key(KEY_ENTER)
	await frames()
	await visit(app,"logo")
	await click(app,"skip","loading")
	key(KEY_ENTER)
	for i in 1400:
		if app.route=="main":
			break
		OS.delay_msec(1)
		await process_frame
	await frames()
	await visit(app,"main")
	check(app.progress>=1 and app.stage.ready_for_hero(),"Entry waits for the game and hero preview")
	check(app.hero==0 and Words.language==0 and Prefs.matches==0,"Fresh profile starts with Hana and Bahasa Melayu")

func preferences(app) -> void:
	var point: Vector2 = app.page.get_global_transform() * app.page.hits.profile.get_center()
	touch(point,true)
	touch(point,false,0,true)
	await frames()
	check(app.route=="main","Cancelled touch does not open a page")
	await click(app,"profile","profile")
	await click(app,"hero1")
	check(app.hero==1 and Prefs.hero==1 and app.stage.hero==1,"Profile updates the preferred hero")
	await click(app,"hero0")
	key(KEY_TAB)
	key(KEY_ENTER)
	await frames()
	await visit(app,"main")
	await click(app,"language","language")
	await click(app,"lang2")
	check(Words.language==2 and Words.get_text("won")=="勝利","Japanese strings")
	await click(app,"lang0")
	check(Words.language==0 and Words.get_text("won")=="Kemenangan","Malay strings")
	await click(app,"lang1")
	check(Words.language==1 and Words.get_text("won")=="Victory","English strings")
	key(KEY_ESCAPE)
	await frames()
	await visit(app,"main")
	await click(app,"settings","settings")
	await click(app,"graphics","graphics")
	await click(app,"msaa0")
	await click(app,"cap30")
	await click(app,"motion1")
	check(root.msaa_3d==Viewport.MSAA_DISABLED and Engine.max_fps==30 and Prefs.reduced,
		"Disabled MSAA, 30 FPS limit and reduced motion applied")
	await click(app,"back","settings")
	await click(app,"audio","audio")
	await click(app,"quieter")
	var volume: int = Prefs.volume
	check(volume>0 and volume<100 and is_equal_approx(db_to_linear(AudioServer.get_bus_volume_db(0)),volume*0.01),
		"Volume changes the Master bus gain")
	await click(app,"mute")
	check(Prefs.muted and AudioServer.is_bus_mute(0),"Mute changes the Master bus")
	check(Prefs.saved and FileAccess.file_exists(Prefs.FILE),"Settings written to user storage")
	Prefs.muted = false
	Prefs.volume = 0
	Prefs.fps = 60
	Prefs.msaa = Viewport.MSAA_2X
	Prefs.reduced = false
	Words.language = 0
	Prefs.load_settings()
	check(Prefs.muted and Prefs.volume==volume and Prefs.fps==30 and Prefs.msaa==Viewport.MSAA_DISABLED
		and Prefs.reduced and Words.language==1,"Settings and language restored from disk")
	await click(app,"mute")
	await click(app,"louder")
	check(not AudioServer.is_bus_mute(0) and Prefs.volume==100,"Master audio restored")
	await click(app,"sample")
	check(is_instance_valid(app.page.sample) and app.page.sample.stream!=null,"Test sound loads a stream")
	await click(app,"back","settings")
	await click(app,"graphics","graphics")
	await click(app,"msaa1")
	await click(app,"cap60")
	await click(app,"motion0")
	check(root.msaa_3d==Viewport.MSAA_2X and Engine.max_fps==60 and not Prefs.reduced,
		"2x MSAA, 60 FPS limit and full motion restored")
	await click(app,"back","settings")
	await click(app,"back","main")

func hud_bounds(scene, route: String) -> bool:
	var ui = scene.ui
	var rects := {}
	match route:
		"match":
			for i in 5:
				rects["tool"+str(i)] = ui.tool(i)
			rects.map = ui.map_box()
			rects.vitals = ui.vitals_box()
			rects.stick = Rect2(ui.joy()-Vector2.ONE*70,Vector2.ONE*140)
			for i in scene.sim.aim.specs.size():
				var radius: Vector2 = Vector2.ONE*ui.radius(i)
				rects["action"+str(i)] = Rect2(ui.button(i)-radius,radius*2)
		"pause":
			for id in ["resume","settings","replay","menu","main"]:
				rects[id] = ui.pause_button(id)
		"victory","defeat":
			rects.replay = ui.result_button(true)
			rects.select = ui.result_button(false)
			rects.main = ui.main_button()
	return fits(rects)

func visit_hud(scene, route: String) -> void:
	var valid := true
	for pixels in WINDOWS:
		await resize_to(pixels)
		valid = hud_bounds(scene,route) and valid
	await resize_to(Vector2i(1280,720))
	check(valid,route+" controls inside 16:9, 18:9, tablet and small safe areas")
	seen[route] = true

func pause_and_settings(scene) -> void:
	var w = scene.sim
	var ui = scene.ui
	var stamp: float = w.age
	tap(ui.tool(0).get_center())
	await frames()
	check(paused and w.age==stamp,"Touch pause freezes simulation")
	await visit_hud(scene,"pause")
	tap(ui.pause_button("settings").get_center())
	await frames()
	check(paused and is_instance_valid(scene.overlay),"Pause opens settings over the match")
	await visit(scene.overlay,"settings")
	await click(scene.overlay,"language","language")
	await click(scene.overlay,"lang2")
	await click(scene.overlay,"back","settings")
	await click(scene.overlay,"back")
	check(paused and w.age==stamp and scene.overlay==null and ui.txt("won")=="勝利",
		"Settings return to paused match in Japanese")
	tap(ui.pause_button("resume").get_center())
	await frames()
	check(not paused and w.age>stamp,"Resume continues the same match")
	key(KEY_L)
	key(KEY_L)
	check(ui.txt("won")=="Victory","In-match language shortcut cycles to English")
	key(KEY_P)
	await frames()
	check(paused,"Keyboard pause")
	key(KEY_ESCAPE)
	await frames()
	check(not paused,"Escape resumes")
	tap(ui.tool(4).get_center())
	await frames()
	check(paused and scene.overlay!=null and scene.overlay.route=="settings","HUD settings shortcut")
	key(KEY_ESCAPE)
	await frames()
	check(paused and scene.overlay==null,"Escape closes only the settings overlay")
	key(KEY_P)
	await frames()
	check(not paused,"Keyboard resume")

func movement(scene) -> void:
	var w = scene.sim
	var ui = scene.ui
	for i in 110:
		if w.can_act():
			break
		await process_frame
	var joy: Vector2 = ui.joy()
	touch(joy,true)
	drag(joy+Vector2.RIGHT*64,Vector2.RIGHT*64)
	await frames(6)
	touch(joy,false)
	check(w.can_act() and w.hero.p.x>w.field.SPAWN.x and scene.pad.axis()==Vector2.ZERO,
		"Joystick moves hero after arrival and releases")
	var zoom: float = scene.camera.preferred
	tap(ui.tool(2).get_center())
	check(scene.camera.preferred>zoom,"Zoom out")
	tap(ui.tool(3).get_center())
	tap(ui.tool(1).get_center())
	check(scene.camera.preferred==zoom and not w.aim.auto_target,"Zoom in and switch to manual aim")
	key(KEY_T)
	check(w.aim.auto_target,"Keyboard restores auto targeting")

func marisa(scene) -> void:
	var w = scene.sim
	var ui = scene.ui
	check(w.aim.specs.map(func(x): return x.code)==["A","Q","E","F","R"]
		and scene.actors.marisa.skeleton.get_bone_count()>0,"Marisa rig and ability order")
	var e: Vector2 = ui.button(2)
	touch(e,true)
	drag(e+Vector2.UP*48,Vector2.UP*48)
	check(w.aim.slot==2 and w.aim.valid and w.arsenal.shots.is_empty(),"E aims before release")
	touch(e+Vector2.LEFT*180,false)
	check(w.aim.slot==-1 and ui.outcome=="cancelled","Release beyond ring cancels aim")
	touch(e,true)
	key(KEY_ESCAPE)
	touch(e,false)
	check(not paused and w.aim.slot==-1,"Escape cancels held aim before pausing")
	touch(e,true)
	touch(e,false,0,true)
	check(w.aim.slot==-1 and w.aim.remaining[2]==0 and w.mana==500 and w.arsenal.shots.is_empty(),
		"All three cancellations leave mana, projectiles and cooldown untouched")
	var origin: Vector2 = w.hero.p
	tap(ui.button(1),Vector2.UP*26)
	await frames()
	check(w.arsenal.traps.size()==1 and scene.effects.crowns[0].is_visible_in_tree(),"Q places Hidden Trap")
	var victim = w.add_unit("guardian",2,origin+Vector2.UP*2)
	await frames(2)
	check(victim.hp==1700 and victim.stun>0 and victim.marks==1,"Trap stuns and marks")
	tap(e,Vector2.UP*26)
	check(w.arsenal.shots.size()==1 and w.arsenal.shots[0].code=="E","E launches Splitting Dynamite")
	await frames(14)
	check(victim.hp==1300 and victim.marks==2 and w.arsenal.shots.is_empty(),"Dynamite adds a second mark")
	tap(ui.button(3),Vector2.RIGHT*92)
	await frames(16)
	var echo = scene.effects.echo
	check(w.arsenal.echo.get("hp")==300 and w.arsenal.echo.get("p")==origin
		and w.hero.p.distance_to(origin)>5.4 and echo.is_visible_in_tree()
		and echo.skeleton!=scene.actors.marisa.skeleton and echo.player.is_playing(),
		"F dashes and leaves an independently animated 25% HP Mirror Feint clone")
	w.hurt(w.arsenal.echo,300,victim)
	await frames(4)
	check(w.arsenal.echo.is_empty() and not echo.is_visible_in_tree() and victim.hp==1000
		and victim.marks==3 and victim.root>0 and w.slow(victim)==0.4,"Mirror bursts, roots, slows and marks")
	var target = w.add_unit("guardian",2,w.hero.p+Vector2.RIGHT*4)
	tap(ui.button(4),Vector2.RIGHT*46)
	await frames(19)
	check(scene.effects.horn.is_visible_in_tree() and scene.effects.giant.is_visible_in_tree()
		and target.hp==2000,"R summons the horn and giant before impact")
	await frames(18)
	check(target.hp==1100 and target.air>0 and target.marks==2 and w.arsenal.in_zone(target.p)
		and ui.response=="R" and ui.outcome=="hit","Horn of Catastrophe launches target and activates Carnival")

func hana(scene) -> void:
	var w = scene.sim
	var ui = scene.ui
	check(w.aim.specs.map(func(x): return x.code)==["A","P","S","H"] and scene.effects.echo==null
		and scene.actors.hana.actor.mesh!=null and scene.actors.hana.actor.is_visible_in_tree(),
		"Hana mesh and original kit without a mirror")
	w.hero.hp = 100
	tap(ui.button(3))
	check(w.hero.hp==410 and ui.response=="H" and w.aim.remaining[3]>0,"Restore heals 310 HP")
	tap(ui.button(1),Vector2.RIGHT*61)
	check(w.arsenal.shots.size()==1 and w.arsenal.shots[0].code=="P","Pulse projectile")
	var origin: Vector2 = w.hero.p
	tap(ui.button(2),Vector2.RIGHT*92)
	await frames(14)
	check(w.hero.p.distance_to(origin)>3.7 and w.arsenal.echo.is_empty(),"Step lands without a clone")
	var target = w.add_unit("guardian",2,w.hero.p+Vector2.RIGHT*4)
	tap(ui.project(target.p,1.0))
	touch(ui.button(0),true)
	check(scene.pad.basic_held and w.arsenal.shots.any(func(shot): return shot.code=="A" and shot.lock==target),
		"Hana Strike tracks the selected target")
	touch(ui.button(0),false)

func finish(scene, won: bool) -> void:
	var w = scene.sim
	var team := int(won)
	var label := "victory" if won else "defeat"
	var matches: int = Prefs.matches
	var wins: int = Prefs.wins
	var core = w.cores[team]
	w.hurt(core,9999,w.hero if won else w.towers[4])
	check(w.ended and w.won==won and scene.final_point==core.p and not scene.effects.visible
		and Score.core(w,team)==0,label+" starts at the destroyed core")
	tap(scene.ui.result_button(true).get_center())
	await frames(55)
	check(current_scene==scene and scene.stage.shards.is_visible_in_tree(),
		"Result navigation locked during shatter")
	await frames(70)
	check(scene.finale>1.85 and Prefs.matches==matches+1 and Prefs.wins==wins+int(won),
		label+" recorded exactly once")
	await visit_hud(scene,label)

func battle(jester: bool) -> void:
	var scene = current_scene
	var w = scene.sim
	check(scene.jester==jester and Words.language==1 and w.spawn_left>0 and scene.stage.visible,
		"Selected hero arrives in the arena")
	check(w.aim.auto_target==(not jester),"Starting aim applied to the match")
	if not w.aim.auto_target:
		key(KEY_T)
	await visit_hud(scene,"match")
	await pause_and_settings(scene)
	await movement(scene)
	if jester:
		await marisa(scene)
	else:
		await hana(scene)
	w.hurt(w.towers[4],9999,w.hero)
	check(Score.towers(w,0)==1 and Score.towers(w,1)==0,"Destroying one enemy tower scores for Azure")
	await finish(scene,true)
	tap(scene.ui.result_button(true).get_center())
	await frames(6)
	scene = current_scene
	check(scene.jester==jester and scene.sim!=w and not scene.sim.ended and scene.sim.cores[1].hp==4200
		and scene.sim.arsenal.echo.is_empty() and scene.sim.mana==500 and Score.towers(scene.sim,0)==0,
		"Replay resets the same hero, core, mana, score and clone state")
	await finish(scene,false)
	if jester:
		tap(scene.ui.result_button(false).get_center())
	else:
		tap(scene.ui.main_button().get_center())
	await frames(6)
	await visit(current_scene,"select" if jester else "main")
	check(not paused and current_scene.hero==int(jester),"Return retains the selected hero")

func preview(app, index: int) -> void:
	var stage = app.stage
	check(app.hero==index and stage.hero==index and stage.ready_for_hero() and stage.actor.is_visible_in_tree()
		and stage.viewport.get_camera_3d()==stage.camera and stage.height>0,
		("Hana" if index==0 else "Marisa")+" preview actor and live camera")
	var middle: Vector2 = stage.center
	tap(middle,Vector2.RIGHT*76)
	var angle: float = stage.angle
	check(absf(angle)>0.2,"Drag rotates the preview")
	touch(middle,true)
	touch(middle+Vector2.RIGHT*80,true,1)
	drag(middle+Vector2.RIGHT*120,Vector2.RIGHT*40,1)
	touch(middle+Vector2.RIGHT*120,false,1)
	touch(middle,false)
	check(stage.zoom_factor>1 and is_equal_approx(angle,stage.angle),"Two-finger pinch magnifies without rotating")
	await click(app,"reset")
	check(stage.angle==0 and stage.zoom_factor==1,"Reset restores preview framing")
	var wheel := InputEventMouseButton.new()
	wheel.button_index = MOUSE_BUTTON_WHEEL_UP
	wheel.position = middle
	wheel.pressed = true
	root.push_input(wheel,true)
	check(stage.zoom_factor>1,"Mouse wheel magnifies preview")
	await click(app,"reset")
	await click(app,"zoom_out")
	check(stage.zoom_factor<1,"Touch zoom out")
	await click(app,"zoom_in")
	check(is_equal_approx(stage.zoom_factor,1),"Touch zoom in")

func filters(app) -> void:
	var page = app.page
	check(page.results()==[0,1],"Hana and Marisa available")
	tap(page.get_node("Search").get_global_rect().get_center())
	await frames()
	for letter in "mar":
		key(letter.to_upper().unicode_at(0),letter.unicode_at(0))
	await frames()
	check(page.results()==[1] and app.hero==1,"Touch focuses Search and keyboard input finds Marisa")
	key(KEY_X,120)
	await frames()
	check(page.results().is_empty() and not page.hits.has("ready"),"No search matches disables Ready")
	await click(app,"clear_all")
	check(page.results()==[0,1] and page.query.is_empty(),"Clear restores both portraits")
	await click(app,"role")
	check(page.results()==[0] and app.hero==0,"Fighter filter selects Hana")
	await click(app,"role")
	check(page.results()==[1] and app.hero==1,"Mage filter selects Marisa")
	await click(app,"universe")
	check(page.results().is_empty(),"Incompatible world and role yield no results")
	await click(app,"clear")
	await click(app,"universe")
	check(page.results()==[0] and app.hero==0,"Alterra Saga filter selects Hana")
	await click(app,"universe")
	check(page.results()==[1] and app.hero==1,"Unassigned world filter selects Marisa")
	await click(app,"universe")
	check(page.results().is_empty(),"Empty world yields no invented heroes")
	await click(app,"clear")
	key(KEY_1)
	await frames()
	check(app.hero==0 and app.stage.hero==0,"Keyboard selects Hana")
	key(KEY_2)
	await frames()
	check(app.hero==1 and app.stage.hero==1,"Keyboard selects Marisa")

func browse(app, index: int) -> void:
	await click(app,"hero"+str(index))
	await preview(app,index)
	await click(app,"ready","lobby")
	check(app.hero==index and Prefs.hero==index,"Ready confirms hero in the lobby")
	await click(app,"detail","detail")
	await click(app,"skills","skills")
	for i in range(4+index):
		await click(app,"skill"+str(i))
		check(app.page.skill==i,"Skill slot "+str(i)+" opens")
	key(KEY_RIGHT)
	await frames()
	check(app.page.skill==0,"Keyboard skill navigation wraps")
	await click(app,"back","detail")
	await click(app,"skins","skins")
	check(app.hero==index and app.stage.hero==index,"Skin showcase retains the selected hero")
	await click(app,"back","detail")
	await click(app,"back","lobby")
	await click(app,"play","mode")
	await click(app,"manual" if index==1 else "auto")
	check(Prefs.auto_aim==(index==0),"Starting aim selected")
	await click(app,"next","prep")
	for i in 600:
		if app.page.hits.has("start"):
			break
		OS.delay_msec(1)
		await process_frame
	await click(app,"start")
	await frames()
	check(current_scene.scene_file_path==("res://e13/hana.tscn" if index==0 else "res://e13/marisa.tscn"),
		"Preparation starts the selected match scene")

func run() -> void:
	if FileAccess.file_exists(Prefs.FILE):
		check(false,"Existing player profile. Use a fresh XDG_DATA_HOME for this test.")
		return
	print("Input, layout and game-state checks only. Cutouts are synthetic.")
	for pixels in WINDOWS:
		await resize_to(pixels)
		var viewport := root.get_visible_rect().size
		check(root.size==pixels and absf(viewport.aspect()-Vector2(pixels).aspect())<0.005,
			"Window %s viewport %s insets %s" % [pixels,viewport,Safe.simulated])
	await resize_to(Vector2i(1280,720))
	var path: String = ProjectSettings.get_setting("application/run/main_scene")
	check(path=="res://e13/main.tscn","Project entry is E13")
	check(change_scene_to_file(path)==OK,"Entry scene loads")
	await scene_changed
	await frames()
	var app = current_scene
	await intro(app)
	await preferences(app)
	await click(app,"play","lobby")
	await click(app,"select","select")
	await filters(app)
	await browse(app,1)
	await battle(true)
	await browse(current_scene,0)
	await battle(false)
	await click(current_scene,"profile","profile")
	Prefs.load_settings()
	check(Prefs.saved and Prefs.matches==4 and Prefs.wins==2 and Prefs.played==[2,2] and Prefs.hero==0,
		"Profile persists two matches per hero and two victories")
	check(seen.size()==SCREENS.size() and SCREENS.all(func(route): return seen.has(route)),
		"20 screens reached through navigation and match events")
	print("Screens ",seen.keys())
	unload_current_scene()
	await frames()
	print("E13 checks=",checks," elapsed_ms=",Time.get_ticks_msec()-start_time)
	print("E13 FLOW PASS")
	quit()
