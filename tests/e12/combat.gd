extends SceneTree
const Battle = preload("res://e12/battle.gd")
var total := 0
var failures := []
# E11 combat suite adapted for the visible first strike, then E12 status tests.
const FRAME := 1.0/60.0

func advance(w, frames: int) -> void:
	for i in frames:
		w.step(FRAME,Vector2.ZERO)


func _initialize() -> void:
	run.call_deferred()

func check(ok: bool, description: String) -> void:
	total += 1
	print("PASS " if ok else "FAIL ",description)
	if not ok:
		failures.append(description)

func fresh():
	var w := Battle.new()
	w.start(true)
	w.spawn_left = 0
	w.hero.p = Vector2.ZERO
	return w

func cast(w,slot: int,drag: Vector2) -> bool:
	return w.aim.begin(w,slot,3,Vector2.ZERO) and w.aim.release(w,3,drag)

func test_casts() -> void:
	var w = fresh()
	check(not cast(w,1,Vector2.ZERO) and w.arsenal.traps.is_empty(),"no default trap or auto cast without target")
	w.aim.auto_target = false
	check(not cast(w,2,Vector2(160,0)) and w.mana==500 and w.aim.remaining[2]==0,"outside joystick cancels at zero cost")
	check(not cast(w,1,Vector2.ZERO),"manual requires a direction")
	w.mana = 5
	check(not cast(w,2,Vector2.RIGHT*78),"insufficient mana blocked")
	w.mana = 500
	check(cast(w,2,Vector2(55.2,73.6)),"untargeted projectile on manual vector")
	var shot = w.arsenal.shots[0]
	check(shot.goal.is_equal_approx(Vector2(4.5,6)),"predicted landing matches aim")
	w.arsenal.step(w,0.1)
	check(shot.p.is_equal_approx(Vector2(0.9,1.2)),"dynamite follows trajectory")
	var victim = w.add_unit("melee",1,shot.goal)
	w.arsenal.step(w,0.45)
	check(w.arsenal.shots.is_empty() and victim.hp==10,"explosion at selected impact")
	check(not cast(w,2,Vector2(40,0)) and w.mana==460,"cooldown blocks repeated cast")
	w = fresh()
	var near = w.add_unit("melee",1,Vector2(3,0))
	var other = w.add_unit("siege",1,Vector2(0,6))
	w.locked = other
	check(cast(w,4,Vector2.ZERO) and w.arsenal.zones[0].p==other.p,"auto Horn prefers lock")
	w.arsenal.step(w,0.6)
	check(other.hp==0 and near.hp==near.max_hp,"Horn radius and delay")
	w = fresh()
	w.aim.auto_target = false
	check(cast(w,4,Vector2(0,-92)) and w.arsenal.zones[0].p==Vector2(0,-8),"manual Horn direction")
	w.hero.p = Vector2(8,2)
	check(not cast(w,1,Vector2(0,37)),"trap rejected in wall")
	check(cast(w,3,Vector2(0,92)),"dash starts")
	var end: Vector2 = w.arsenal.dash.goal
	w.arsenal.step(w,0.21)
	check(w.hero.p.y<3.7 and w.hero.p.y>3.4 and w.hero.p.is_equal_approx(end),"dash stops before wall at preview")
	w = fresh()
	w.hero.p = Vector2(15,0)
	check(cast(w,3,Vector2(92,0)),"dash toward tower")
	w.arsenal.step(w,0.21)
	check(w.hero.p.x<16.55 and w.hero.p.x>16.3,"tower blocks dash")
	w = fresh()
	var enemy = w.add_unit("siege",1,Vector2(5,0))
	check(cast(w,1,Vector2.ZERO) and w.arsenal.traps[0].p==enemy.p,"trap auto-target")
	w.arsenal.step(w,0.05)
	check(enemy.hp==280 and enemy.stun>0,"trap triggered and immobilised enemy")

func test_directional_casts() -> void:
	var w = fresh()
	w.hero.p = Vector2(-41,-25)
	w.locked = w.add_unit("guardian",2,w.hero.p+Vector2.UP*4)
	var goal := Vector2(-36.5,-19)
	var victim = w.add_unit("guardian",2,goal)
	check(cast(w,2,Vector2(55.2,73.6)) and w.arsenal.shots[0].goal.is_equal_approx(goal),"diagonal stick overrides lock near the map edge")
	advance(w,29)
	check(victim.hp==2000 and w.arsenal.shots.size()==1,"full-range dynamite still in flight on frame 29")
	advance(w,1)
	check(w.arsenal.shots.is_empty() and victim.hp==1600 and victim.marks==1 and w.locked.hp==2000,"diagonal dynamite lands on frame 30 and applies one mask")
	w.aim.auto_target = false
	check(w.aim.begin(w,1,1001,goal,true) and not w.aim.release(w,2,goal),"another pointer cannot release a keyboard cast")
	check(w.aim.release(w,1001,goal) and w.arsenal.traps[0].p==goal,"keyboard crown lands at the ground cursor")

func test_armies() -> void:
	var w = fresh()
	w.hero.p = Vector2(14,0)
	var tower = w.towers[4]
	var soldier = w.add_unit("melee",0,Vector2(13,0))
	w.tower_step(tower)
	check(tower.cd==0.18 and tower.aim_at==soldier.p and soldier.hp==410,"tower warns before first shot and tracks soldier")
	w.step(0.09,Vector2.ZERO)
	check(is_equal_approx(tower.windup,0.5) and soldier.hp==410 and w.hero.hp==1200,"tower half charged, no early hit")
	w.step(0.09,Vector2.ZERO)
	check(tower.strike==1 and tower.windup==0 and tower.cd==1.15 and soldier.hit==1,"tower fires at 180 ms and starts full cooldown")
	check(soldier.hp==255 and w.hero.hp==1200 and w.threat==tower,"tower warning and minion priority")
	w.tower_step(tower)
	check(soldier.hp==255,"tower cooldown")
	soldier.hp = 0
	w.step(1.1,Vector2.ZERO)
	check(tower.windup>0 and w.hero.hp==1200 and tower.aim_at==w.hero.p,"next tower shot charges during cooldown")
	w.step(0.05,Vector2.ZERO)
	check(w.hero.hp==1045,"tower attacks hero")
	w.hurt(tower,2200,w.hero)
	w.step(0.01,Vector2.ZERO)
	check(not w.units.has(tower) and not w.field.blocked(tower.p,w.units,0.4),"destroyed tower removed and passable")
	w = fresh()
	w.rules.first_wave = 0.1
	w.rules.wave_seconds = 8.0
	w.wave_in = w.rules.first_wave
	w.step(0.11,Vector2.ZERO)
	var troops := []
	var slots := {}
	for u in w.units:
		if u.minion:
			troops.append(u)
			slots[u.p] = true
	check(w.wave==1 and w.wave_in==8 and troops.size()==24 and slots.size()==24,"configured wave, six distinct formations")
	check(troops[0].kind=="melee" and troops[2].kind=="ranged" and troops[3].kind=="siege","three minion classes")
	var start: Vector2 = troops[0].p
	for i in 60:
		w.step(1.0/60,Vector2.ZERO)
	check(troops[0].p.y<start.y-1 and troops[4].p.x>-28 and troops[8].p.y>0,"top mid bottom paths")
	var red = troops[12]
	red.p = Vector2(1,0)
	w.hurt(red,50,w.hero)
	w.soldier(red,0.05)
	w.step(0.09,Vector2.ZERO)
	check(red.windup>0 and w.hero.hp==1200,"retaliation warns before first hit")
	w.step(0.09,Vector2.ZERO)
	check(w.hero.hp<1200,"minion retaliates")
	var siege = troops[3]
	siege.p = Vector2(19,-22)
	w.soldier(siege,0.05)
	w.step(0.16,Vector2.ZERO)
	check(siege.windup>0 and w.towers[3].hp==2100,"siege anticipates projectile")
	w.step(0.02,Vector2.ZERO)
	check(is_equal_approx(w.towers[3].hp,2100-84*1.65) and siege.cd==1.85,"siege retains structure bonus and interval")
	check(w.towers[3].hp<2100,"siege damages opposing tower")
	var melee = troops[0]
	melee.p = Vector2.ZERO
	w.soldier(melee,0.05)
	w.step(0.10,Vector2.ZERO)
	check(melee.windup>0 and red.hp==360,"melee anticipates strike")
	w.step(0.08,Vector2.ZERO)
	check(red.hp<360,"minion attacks minion")
	w.hurt(red,9999,w.hero)
	w.step(0.05,Vector2.ZERO)
	check(not w.units.has(red),"dead minion removed")
	w = fresh()
	w.hero.p = Vector2(-32,0)
	for i in 450:
		w.step(0.05,Vector2.ZERO)
	check(w.wave==2 and w.sequence>=63,"second natural wave")
	var valid := true
	for u in w.units:
		if u.minion:
			valid = valid and w.field.inside(u.p) and not w.field.blocked(u.p,w.units,u.radius)
	check(valid,"lane units remain on traversable ground")

func test_routes() -> void:
	var w = fresh()
	w.hero.p = Vector2(0,25)
	w.spawn_wave()
	for i in 345:
		w.step(0.05,Vector2.ZERO)
	var lanes := {}
	var clear := true
	for u in w.units:
		if u.minion:
			lanes[u.lane+u.team*3] = true
			clear = clear and absf(u.p.x)<10
	check(clear and lanes.size()==6,"both armies pass friendly towers on all three lanes")
	w = Battle.new()
	w.start(true)
	var goals = [Vector2(-26,2),Vector2(16,2),Vector2(30,0)]
	var index := 0
	for frame in 1800:
		var drift := Vector2.ZERO
		if index<goals.size():
			if w.hero.p.distance_to(goals[index])<0.2:
				index+=1
			else:
				drift = w.hero.p.direction_to(goals[index])
		w.step(1.0/30,drift)
		if w.can_act():
			if w.hero.p.distance_to(w.cores[1].p)<=8:
				w.locked = w.cores[1]
			w.basic()
			for n in [2,4,1]:
				cast(w,n,Vector2.ZERO)
		if w.ended:
			break
	check(w.won and w.cores[1].hp==0,"spawn to victory via steering and legal attacks (%.2fs)"%w.age)
	w = fresh()
	w.hurt(w.hero,1500,w.towers[4])
	check(not w.can_act() and w.respawn>0,"dead hero locked")
	for i in 125:
		w.step(0.05,Vector2.ZERO)
	check(w.hero.hp==w.hero.max_hp and w.spawn_left>0 and w.hero.p==w.field.SPAWN,"respawn protected at home")
	w.step(1.6,Vector2.ZERO)
	check(w.can_act(),"control restored after respawn")
	w.hero.p = w.field.bushes[0]
	w.step(0.02,Vector2.ZERO)
	check(w.concealed and not w.hero_visible(),"bush hides idle hero from retaliation")
	check(cast(w,2,Vector2.LEFT*50) and w.hero_visible(),"casting breaks concealment")

func test_jungle() -> void:
	var w = fresh()
	var c = w.camps[0]
	w.jungle(c,0.1)
	check(c.timer>0 and c.mob.is_empty(),"spawn warning before camp")
	c.timer = 0
	w.jungle(c,0.01)
	w.hero.p = c.p+Vector2.RIGHT
	w.jungle(c,0.1)
	check(c.wind>0 and w.hero.hp==1200,"telegraph before damage")
	w.hero.p = c.p+Vector2.RIGHT*4
	w.jungle(c,0.7)
	check(w.hero.hp==1200,"escape avoids damage")
	c.mob.cd = 0
	w.hero.p = c.p+Vector2.RIGHT
	w.jungle(c,0.1)
	w.jungle(c,0.7)
	check(w.hero.hp<1200 and w.mana<500,"wild damage and mana loss")
	c.mob.hp = 10
	c.mob.p += Vector2.RIGHT
	w.hero.p = Vector2.ZERO
	w.jungle(c,4)
	check(c.mob.hp==c.mob.max_hp and c.mob.p==c.p,"leash reset and heal")
	w.hurt(c.mob,9999,w.hero)
	w.jungle(c,0.1)
	check(c.mob.is_empty() and c.timer==w.rules.camp_seconds,"dead camp timer")
	w.jungle(c,27)
	check(not c.mob.is_empty() and c.mob.hp==c.mob.max_hp,"camp respawn")
	w.objective.timer = 0
	w.jungle(w.objective,0.1)
	w.hurt(w.objective.mob,9999,w.hero)
	check(w.buff==w.rules.buff_seconds,"guardian grants temporary buff")
	w.buff = 0.01
	w.step(0.02,Vector2.ZERO)
	check(w.buff==0,"buff expiry")

func test_masks() -> void:
	var w = fresh()
	var target = w.add_unit("guardian",2,Vector2(3,0))
	target.hidden = true
	w.mark(target,1)
	check(target.marks==1 and w.slow(target)==0 and w.pick_target(6).is_empty(),"first mask has no slow or reveal")
	advance(w,230)
	w.mark(target,1)
	advance(w,119)
	check(target.marks==2 and w.slow(target)==0.15,"second mask refreshes stack duration and slows by 15%")
	advance(w,1)
	check(target.marks==2 and w.slow(target)==0 and not w.visible_enemy(target),"partial slow expires after two seconds")
	w.mark(target,2)
	check(target.marks==3 and w.slow(target)==0.30 and target.sight==2,"three-mask cap and 30% slow")
	check(w.pick_target(6)==target and w.basic(),"true sight unlocks hidden target")
	advance(w,8)
	check(target.hp==1896 and target.marks==3,"basic damage 90 to 104 with full mask bonus")
	advance(w,112)
	check(w.pick_target(6).is_empty() and w.slow(target)==0,"true sight and slow expire at 120 frames")
	w.hurt(target,100,w.hero)
	check(target.hp==1781,"15% damage bonus persists after sight expires")
	advance(w,119)
	check(target.marks==3,"masks active through frame 239")
	advance(w,1)
	w.hurt(target,100,w.hero)
	check(target.marks==0 and target.hp==1681,"mask bonus expires at four seconds")

func test_traps() -> void:
	var w = fresh()
	var target = w.add_unit("guardian",2,Vector2(4,3))
	target.hidden = true
	check(cast(w,1,Vector2(50,30)) and w.arsenal.traps.size()==1,"place hidden crown without a lock")
	advance(w,1)
	check(target.stun==1.2 and w.slow(target)==0.4 and target.marks==1,"crown detects hidden unit and applies stun, slow and mask")
	advance(w,71)
	check(target.stun>0 and target.hp==1700 and w.arsenal.traps.is_empty(),"trap triggers once and keeps E11 damage")
	advance(w,1)
	check(target.stun==0 and w.slow(target)==0.4,"trap stun ends after 72 frames")
	advance(w,48)
	check(w.slow(target)==0,"trap slow ends after 120 frames")
	w = fresh()
	for i in 3:
		# Inject a third placement to test FIFO eviction independently of the 8s cooldown.
		w.execute(w.aim.specs[1],Vector2(i+1,0),{})
	check(w.arsenal.traps.size()==2 and w.arsenal.traps.front().p.x==2,"two crown limit evicts oldest")
	w.arsenal.step(w,9.99)
	check(w.arsenal.traps.size()==2,"untriggered crowns stay armed through 9.99 seconds")
	w.arsenal.step(w,0.01)
	check(w.arsenal.traps.is_empty(),"crowns expire at ten seconds")

func test_mirror() -> void:
	var w = fresh()
	var target = w.add_unit("melee",1,Vector2(-3,0))
	check(cast(w,3,Vector2.RIGHT*92) and w.arsenal.echo.p==Vector2.ZERO and w.arsenal.echo.hp==300,"clone remains at source with 25% health")
	advance(w,12)
	check(w.hero.p.is_equal_approx(Vector2(5.5,0)) and target.p.x>-3,"full dash and clone lure")
	advance(w,40)
	check(w.arsenal.echo.hp==254 and w.hero.hp==1200,"clone draws a soldier attack with no hero damage")
	w.hurt(w.arsenal.echo,254,target)
	check(w.arsenal.echo.is_empty() and target.hp==110 and target.root==0 and target.marks==1,"destroyed clone bursts, no root below two marks")
	advance(w,2)
	check(target.hp==110 and w.slow(target)==0.4,"one burst and heavy slow")
	w = fresh()
	target = w.add_unit("guardian",2,Vector2(1,1))
	cast(w,3,Vector2.LEFT*92)
	advance(w,120)
	w.mark(target,2)
	advance(w,119)
	check(w.arsenal.echo.time>0 and target.hp==2000,"clone survives until expiry")
	advance(w,1)
	check(w.arsenal.echo.is_empty() and target.hp==1700 and target.root==0.6 and target.marks==3,"expired clone bursts once and binds a marked enemy")
	advance(w,35)
	check(target.root>0 and target.stun==0,"root holds movement without stunning")
	advance(w,1)
	check(target.root==0 and w.slow(target)==0.40,"root expires after 36 frames")
	advance(w,84)
	check(w.slow(target)==0 and target.hp==1700,"clone slow expires after 120 frames")

func test_carnival() -> void:
	var w = fresh()
	var center := Vector2(0,8)
	var target = w.add_unit("guardian",2,center)
	var edge = w.add_unit("guardian",2,center+Vector2(5.5,0))
	var other = w.add_unit("guardian",2,center+Vector2(5.51,0))
	check(cast(w,4,Vector2.DOWN*92) and w.mana==350 and w.aim.remaining[4]==45,"Horn consumes 150 mana once and sets cooldown")
	advance(w,32)
	check(target.hp==2000 and not w.arsenal.in_zone(center),"Horn telegraphs for 0.55 seconds")
	advance(w,1)
	check(target.hp==1100 and edge.hp==1100 and other.hp==2000,"Fat Clown impacts through radius 5.5 only")
	check(target.air==1.5 and target.stun==1.5 and target.marks==2 and w.slow(target)==0.40,"Horn applies airborne, stun, two masks and Carnival slow")
	edge.p.x += 0.02
	other.p = center
	other.cd = 1.0
	edge.cd = 1.0
	advance(w,30)
	check(is_equal_approx(other.cd,0.65) and is_equal_approx(edge.cd,0.5),"Carnival decreases attack speed by 30% only within zone")
	check(other.hp==2000 and w.slow(other)==0.4 and w.slow(edge)==0.15,"zone reentry slows without extra impact and exit retains only passive")
	advance(w,59)
	check(target.air>0 and target.stun>0,"airborne and stun held through 89 frames")
	advance(w,1)
	check(target.air==0 and target.stun==0,"airborne and stun expire together after 90 frames")
	advance(w,149)
	check(w.arsenal.in_zone(center) and target.marks==2,"zone and masks persist for 239 frames")
	advance(w,1)
	check(w.arsenal.zones.is_empty() and target.marks==0 and target.hp==1100 and w.slow(target)==0,"zone ends after four seconds and never repeats damage")

func test_feedback() -> void:
	var w = fresh()
	var logbook := []
	w.feedback.connect(func(code,result,_p): logbook.append(code+" "+result))
	w.aim.begin(w,2,0,Vector2.ZERO)
	w.aim.cancel()
	check(logbook==["E cancelled"] and w.mana==500,"cancel feedback once without cost")
	w.hero.p = Vector2(8,2)
	cast(w,1,Vector2.DOWN*37)
	check(logbook.back()=="Q blocked" and w.aim.remaining[1]==0,"wall rejection gives blocked feedback without cooldown")
	w.hero.p = Vector2.ZERO
	cast(w,2,Vector2.RIGHT*92)
	advance(w,30)
	var event: Dictionary = {} if w.fx.is_empty() else w.fx.back()
	check(logbook.back()=="E miss" and event.get("p")==Vector2(7.5,0),"unoccupied ground completes trajectory with miss feedback")
	advance(w,25)
	check(w.fx.is_empty(),"spent transient events removed")
	var victim = w.add_unit("melee",1,Vector2(4,0))
	w.hurt(victim,5,w.hero)
	check(not w.fx.is_empty() and is_same(w.fx.back(),event) and event.kind=="damage" and event.amount==5,"expired event reused with updated fields")
	cast(w,1,Vector2.ZERO)
	advance(w,1)
	check(logbook.back()=="Q hit" and victim.hit>0,"hit confirmation and hit reaction")
	var friendly = w.add_unit("melee",0,Vector2(-3,0))
	var peer = w.add_unit("melee",0,friendly.p)
	var cell = w.neighbours()[w.cell(friendly.p)]
	advance(w,30)
	check(friendly.p.distance_to(peer.p)>0.82,"coincident soldiers separate")
	check(is_same(cell,w.neighbours()[w.cell(Vector2(-3,0))]),"spatial buckets reused across frames")
	check(w.field.inside(Vector2(46,31)) and not w.field.inside(Vector2(46.01,31)),"expanded field matches 92 by 62 metres")

func run() -> void:
	test_casts()
	test_directional_casts()
	test_armies()
	test_jungle()
	test_routes()
	test_masks()
	test_traps()
	test_mirror()
	test_carnival()
	test_feedback()
	print("E12 checks=",total," failures=",failures)
	quit(int(not failures.is_empty()))
