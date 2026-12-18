extends RefCounted
## Static arena simulation. Team 0 Azure, 1 Crimson, 2 wild.
signal action(code: String)
signal created(unit: Dictionary)
signal removed(id: int)
signal finished(won: bool, center: Vector2)
signal spawned
const Field = preload("res://e12/field.gd")
const Aim = preload("res://e12/targeting.gd")
const Arsenal = preload("res://e12/arsenal.gd")
const Previous = preload("res://e11/battle.gd")
const FORMATION = Previous.FORMATION
const STATS = Previous.STATS
const WINDUP := 0.18
const OFFSETS := [-33,-32,-31,-1,0,1,31,32,33]
signal feedback(code: String, outcome: String, point: Vector2)
var _groups := {}
var _neighbours := {}
var _occupied := []
var _effects := []
var _empty := {}
var rules = preload("res://e11/rules.tres").duplicate()
var field = Field.new()
var aim
var arsenal := Arsenal.new()
var units := []
var structures := []
var cores := []
var jester := false
var towers := []
var camps := []
var fx := []
var hero := {}
var locked := {}
var sequence := 0
var mana := 500.0
var heading := Vector2.RIGHT
var moving := false
var age := 0.0
var wave := 0
var wave_in := 0.0
var buff := 0.0
var spawn_left := 0.0
var respawn := 0.0
var ended := false
var won := false
var threat := {}
var danger := {}
var objective := {}
var concealed := false
var exposed := 0.0

func add_unit(kind: String, team: int, p: Vector2) -> Dictionary:
	sequence += 1
	var s: Array = STATS[kind]
	var u := {id=sequence, kind=kind, team=team, p=p, hp=float(s[0]), max_hp=float(s[0]),
		damage=s[1], reach=float(s[2]), rate=s[3], speed=s[4], radius=s[5],
		cd=0.0, stun=0.0, slow=0.0, aggro=0.0, marks=0, mark_time=0.0,
		air=0.0, root=0.0, sight=0.0, heavy=0.0, passive=0.0, hidden=false,
		hit=0.0, windup=0.0, strike=0.0, engaging=false, aim_at=p,
		face=Vector2.RIGHT if team==0 else Vector2.LEFT,
		structure=kind in ["tower","base"], minion=kind in ["melee","ranged","siege"]}
	units.append(u)
	if u.structure:
		structures.append(u)
	created.emit(u)
	return u

func start(marisa: bool) -> void:
	jester = marisa
	aim = Aim.new(marisa)
	aim.rejected.connect(feedback.emit)
	wave_in = rules.first_wave
	for team in 2:
		var sign_x := 1 if team==1 else -1
		cores.append(add_unit("base",team,Vector2(sign_x*35,0)))
		for y in [-22,0,22]:
			towers.append(add_unit("tower",team,Vector2(sign_x*(18 if y==0 else 21),y)))
	for entry in field.camps:
		var camp := {p=entry[0],kind=entry[1],mob={},timer=3.0,wind=0.0}
		camps.append(camp)
		if entry[1]=="guardian":
			objective = camp
	hero = add_unit("hero",0,field.SPAWN)
	begin_spawn()

func begin_spawn() -> void:
	hero.p = field.SPAWN
	hero.hp = hero.max_hp
	mana = 500
	heading = Vector2.RIGHT
	spawn_left = rules.spawn_seconds
	respawn = 0
	spawned.emit()

func can_act() -> bool:
	return not ended and spawn_left <= 0 and hero.hp>0 and arsenal.dash.is_empty()

func pick_target(reach: float, structures := true) -> Dictionary:
	if not locked.is_empty() and locked.hp>0 and visible_enemy(locked) and locked.p.distance_to(hero.p)<=reach and (structures or not locked.structure):
		return locked
	return nearest_enemy(hero.p,reach,structures,true)

func visible_enemy(u: Dictionary) -> bool:
	return not u.hidden or u.sight>0

func nearest_enemy(p: Vector2, reach: float, structures: bool, visible_only := false) -> Dictionary:
	var choice := _empty
	var best := reach*reach
	for u in units:
		if u.team==0 or u.hp<=0 or (u.structure and not structures) or (visible_only and not visible_enemy(u)):
			continue
		var d := p.distance_squared_to(u.p)
		if d <= best:
			choice = u
			best = d
	return choice

func execute(data: Dictionary, goal: Vector2, target: Dictionary) -> void:
	exposed = 2.0
	arsenal.fire(self,data,goal,target)

func basic() -> bool:
	if aim.slot != -1 or not aim.available(self,0):
		return false
	var target := pick_target(aim.specs[0].reach)
	if target.is_empty():
		return false
	aim.remaining[0] = aim.specs[0].cd
	execute(aim.specs[0],target.p,target)
	return true

func flash(p: Vector2, radius: float, kind: String, source := Vector2.ZERO,
		code := "", amount := 0.0, team := 0, attacker := 0) -> void:
	var event: Dictionary = {} if _effects.is_empty() else _effects.pop_back()
	event.p = p
	event.r = radius
	event.kind = kind
	event.source = source
	event.time = 0.36
	event.code = code
	event.amount = amount
	event.team = team
	event.attacker = attacker
	fx.append(event)

func mark(u: Dictionary, count: int) -> void:
	if not jester or u.hp<=0:
		return
	u.marks = mini(3,u.marks+count)
	u.mark_time = 4.0
	if u.marks>=2 and not u.structure:
		u.passive = 2.0
		u.slow = maxf(u.slow,2.0)
		if u.marks==3:
			u.sight = 2.0

func slow(u: Dictionary) -> float:
	if u.structure or u.team==0:
		return 0.0
	if u.heavy>0 or arsenal.in_zone(u.p):
		return 0.4
	if u.passive>0:
		return 0.30 if u.marks==3 else 0.15
	return 0.0

func blast(p: Vector2, r: float, damage: int, code: String) -> void:
	if ended:
		return
	flash(p,r,"burst",hero.p,code)
	action.emit("impact")
	var connected := false
	for u in units:
		if u.team==0 or u.hp<=0 or p.distance_squared_to(u.p)>r*r:
			continue
		connected = true
		if not u.structure:
			match code:
				"R":
					u.air = 1.5
					u.stun = 1.5
				"Q", "F":
					u.heavy = 2.0
					u.slow = 2.0
					if code=="Q":
						u.stun = maxf(1.2,u.stun)
					elif u.marks>=2:
						u.root = 0.6
		hurt(u,damage,hero)
		mark(u,2 if code=="R" else 1)
		if ended:
			break
	feedback.emit(code,"hit" if connected else "miss",p)

func hurt(u: Dictionary, value: float, source: Dictionary) -> void:
	if ended or u.hp<=0 or value<=0:
		return
	if u.kind=="hero" and spawn_left>0:
		return
	if source.kind=="hero":
		if jester and u.marks==3 and u.mark_time>0:
			# E08 rounds half points up. Multiplying by 1.15 loses the half on 90.
			value = roundf(value*115/100.0)
		if buff>0:
			value *= 1.35
		u.aggro = 3.0
	u.hit = 1.0
	flash(u.p,u.radius,"damage",source.p,source.kind,minf(value,u.hp),source.team,source.id)
	u.hp = maxf(0,u.hp-value)
	if u.hp>0:
		return
	if u.kind=="echo":
		arsenal.pop_echo(self)
		return
	flash(u.p,u.radius*2,"break",source.p,u.kind,0.0,u.team,source.id)
	if u.kind=="base":
		ended = true
		won = u.team==1
		moving = false
		aim.cancel()
		finished.emit(won,u.p)
	elif u.kind=="hero":
		respawn = rules.respawn_seconds
		moving = false
		aim.cancel()
		locked = {}
		arsenal.dash = {}
		action.emit("death")
	elif u.team==2:
		if u.kind=="guardian":
			buff = rules.buff_seconds
		mana = minf(500,mana+85)
		hero.hp = minf(hero.max_hp,hero.hp+90) if hero.hp>0 else 0

func spawn_wave() -> void:
	wave += 1
	wave_in = rules.wave_seconds
	for team in 2:
		for lane in 3:
			for item in FORMATION:
				var path: PackedVector2Array = field.route(team,lane,item[1])
				var p: Vector2 = path[0]+path[0].direction_to(path[1])*(4.75-item[2])
				var u := add_unit(item[0],team,p)
				u.route = path
				u.index = 1
				u.lane = lane

func hero_visible() -> bool:
	return hero.hp>0 and spawn_left<=0 and (not concealed or exposed>0)

# Recovery and anticipation overlap, so attack-to-attack intervals stay at
# their E11 values. The first swing on entering combat is also telegraphed.
func attack(u: Dictionary, victim: Dictionary) -> void:
	u.face = u.p.direction_to(victim.p)
	u.aim_at = victim.p
	if not u.engaging:
		u.cd = maxf(WINDUP,u.cd)
		u.engaging = true
	if u.cd>0:
		u.windup = maxf(0,1-u.cd/WINDUP)
		return
	u.windup = 0.0
	u.strike = 1.0
	u.cd = u.rate
	var heavy: bool = u.kind=="siege" and victim.structure
	var kind := ("turret" if u.kind=="tower" else "beam") if u.team==1 else "bolt"
	flash(victim.p,0.4,kind,u.p,u.kind,0.0,u.team,u.id)
	hurt(victim,u.damage*(1.65 if heavy else 1.0),u)

func tower_step(tower: Dictionary) -> void:
	var chosen := _empty
	var best := INF
	for u in units:
		if u.hp<=0 or u.team!=1-tower.team or u.structure:
			continue
		var d: float = tower.p.distance_squared_to(u.p)
		if d>tower.reach*tower.reach:
			continue
		if u.kind=="hero":
			threat = tower
			if spawn_left>0:
				continue
			d += 100 # Lane soldiers tank first.
		if d<best:
			best = d
			chosen = u
	if tower.team==1 and arsenal.lures(tower.p) and (chosen.is_empty() or chosen.kind=="hero"):
		chosen = arsenal.echo
	if not chosen.is_empty():
		attack(tower,chosen)
	else:
		tower.engaging = false
		tower.windup = 0.0

# Reuse a bucket and a neighbourhood per visited 8 m cell; the map is bounded.
func cell(p: Vector2) -> int:
	return floori(p.x/8.0)+floori(p.y/8.0)*32

func neighbours() -> Dictionary:
	for i in _occupied:
		_groups[i].clear()
		_neighbours[i].clear()
	_occupied.clear()
	for unit in units:
		if unit.team==2 or unit.hp<=0:
			continue
		var index := cell(unit.p)
		if not _groups.has(index):
			_groups[index] = []
			_neighbours[index] = []
		if _groups[index].is_empty():
			_occupied.append(index)
		_groups[index].append(unit)
	for index in _occupied:
		var nearby: Array = _neighbours[index]
		for offset in OFFSETS:
			if _groups.has(index+offset):
				nearby.append_array(_groups[index+offset])
	return _neighbours

func soldier(u: Dictionary,dt: float, nearby := units) -> void:
	var chosen := _empty
	var best := INF
	var spacing := Vector2.ZERO
	for v in nearby:
		if v.hp<=0 or v.team==2 or u.id==v.id:
			continue
		var d2: float = u.p.distance_squared_to(v.p)
		var gap: float = u.radius+v.radius+0.20
		if d2<gap*gap and not v.structure:
			var d := sqrt(d2)
			var away: Vector2 = v.p.direction_to(u.p) if d>0.001 else Vector2.from_angle(u.id)
			spacing += away*(gap-d)
		if u.team==v.team:
			continue
		if v.kind=="hero" and (u.aggro<=0 or not hero_visible()):
			continue
		var reach: float = u.reach + (v.radius if v.structure else 0.0) + (2 if v.kind=="hero" else 0)
		if d2<=reach*reach:
			var priority: float = sqrt(d2)+(10 if v.structure else (-10 if v.kind=="hero" else 0))
			if priority<best:
				chosen = v
				best = priority
	if u.team==1 and arsenal.lures(u.p):
		chosen = arsenal.echo
	var drift := Vector2.ZERO
	if not chosen.is_empty() and u.p.distance_to(chosen.p)<=u.reach+(chosen.radius if chosen.structure else 0):
		attack(u,chosen)
	else:
		u.engaging = false
		u.windup = 0.0
		if not chosen.is_empty():
			drift = u.p.direction_to(chosen.p)
		elif u.has("route") and u.index<u.route.size():
			var goal: Vector2 = u.route[u.index]
			if u.p.distance_to(goal)<0.42:
				u.index += 1
			else:
				drift = u.p.direction_to(goal)
	if u.root>0:
		return
	if drift!=Vector2.ZERO:
		u.face = drift
	var speed: float = u.speed*(1.0-slow(u))
	# Exponential correction keeps formations stable across physics frame rates.
	var push := (spacing*(1.0-exp(-10.0*dt))).limit_length(2.5*dt)
	var next: Vector2 = u.p + drift*speed*dt + push
	if not field.blocked(next,structures,u.radius):
		u.p = next

func jungle(c: Dictionary,dt: float) -> void:
	if c.mob.is_empty():
		c.timer -= dt
		if c.timer<=0:
			c.mob = add_unit(c.kind,2,c.p)
			c.timer = 0
		return
	var mob: Dictionary = c.mob
	if mob.hp<=0:
		c.timer = rules.guardian_seconds if c.kind=="guardian" else rules.camp_seconds
		c.mob = {}
		c.wind = 0
		return
	var lure: bool = arsenal.lures(mob.p) and c.p.distance_to(arsenal.echo.p)<8.5
	var victim: Dictionary = arsenal.echo if lure else hero
	var d: float = mob.p.distance_to(victim.p)
	var awake: bool = lure or (hero.hp>0 and spawn_left<=0 and (d<5 or mob.aggro>0) and c.p.distance_to(hero.p)<8.5)
	mob.windup = 0.0
	if mob.stun>0:
		c.wind = 0
		return
	if not awake:
		c.wind = 0
		if mob.root<=0:
			mob.p = mob.p.move_toward(c.p,dt*4.0*(1-slow(mob)))
		if mob.p==c.p:
			mob.hp = minf(mob.max_hp,mob.hp+dt*mob.max_hp*0.3)
		return
	if not lure:
		danger = mob
	mob.face = mob.p.direction_to(victim.p)
	mob.aim_at = victim.p
	if c.wind>0:
		c.wind -= dt
		if c.wind<=0:
			mob.cd = mob.rate
			mob.strike = 1.0
			flash(mob.p,mob.reach,"claw",mob.p,mob.kind,0.0,mob.team,mob.id)
			if d<=mob.reach:
				if not lure:
					mana = maxf(0,mana-(55 if c.kind=="guardian" else 26))
				hurt(victim,mob.damage,mob)
		else:
			mob.windup = 1.0-c.wind/0.62
	elif d<=mob.reach:
		if mob.cd<=0:
			c.wind = 0.62
	elif mob.root<=0:
		var motion: Vector2 = mob.face*mob.speed*dt*(1.0-slow(mob))
		mob.p = field.trace(mob.p,motion,structures,mob.radius*0.65)

func _left(timer: float, dt: float) -> float:
	return 0.0 if timer<=dt+0.000001 else timer-dt

func _tick_unit(u: Dictionary,dt: float) -> void:
	var zone: bool = u.team!=0 and not u.structure and arsenal.in_zone(u.p)
	if u.cd>0:
		u.cd = maxf(0,u.cd-dt*(0.70 if zone else 1.0))
		if u.cd<0.000001:
			u.cd = 0.0
	if u.marks>0:
		u.mark_time -= dt
		if u.mark_time<=0.000001:
			u.marks = 0
			u.mark_time = 0.0
	u.hit = maxf(0,u.hit-dt/0.16)
	u.strike = maxf(0,u.strike-dt/0.15)
	u.aggro = _left(u.aggro,dt)
	u.stun = _left(u.stun,dt)
	u.air = _left(u.air,dt)
	u.root = _left(u.root,dt)
	u.sight = _left(u.sight,dt)
	u.heavy = _left(u.heavy,dt)
	u.passive = _left(u.passive,dt)
	u.slow = maxf(u.heavy,u.passive)
	if zone:
		u.slow = maxf(u.slow,dt)

func step(dt: float,axis: Vector2) -> void:
	if ended:
		return
	age += dt
	exposed = maxf(0,exposed-dt)
	buff = maxf(0,buff-dt)
	aim.tick(dt)
	wave_in -= dt
	if wave_in<=0:
		spawn_wave()
	threat = _empty
	danger = _empty
	for i in range(fx.size()-1,-1,-1):
		var event: Dictionary = fx[i]
		event.time -= dt
		if event.time<=0:
			_effects.append(event)
			fx.remove_at(i)
	if hero.hp<=0:
		respawn -= dt
		if respawn<=0:
			begin_spawn()
	elif spawn_left>0:
		spawn_left = maxf(0,spawn_left-dt)
	else:
		hero.hp = minf(hero.max_hp,hero.hp+dt*(95 if hero.p.distance_to(field.SUN)<6 else 6))
		mana = minf(500,mana+dt*12)
		moving = axis.length_squared()>0.01 and arsenal.dash.is_empty()
		if moving:
			heading = axis.normalized()
			var delta: Vector2 = axis.limit_length()*hero.speed*dt
			hero.p = field.trace(hero.p,Vector2(delta.x,0),structures,hero.radius)
			hero.p = field.trace(hero.p,Vector2(0,delta.y),structures,hero.radius)
	concealed = field.brush(hero.p)
	for u in units:
		_tick_unit(u,dt)
	arsenal.step(self,dt)
	if ended:
		return
	for c in camps:
		jungle(c,dt)
	var groups := neighbours()
	for u in units:
		if u.hp<=0:
			continue
		if u.stun>0:
			u.engaging = false
			u.windup = 0.0
			continue
		if u.kind=="tower":
			tower_step(u)
		elif u.minion:
			soldier(u,dt,groups[cell(u.p)])
		if ended:
			return
	for i in range(units.size()-1,-1,-1):
		var dead: Dictionary = units[i]
		if dead.hp<=0 and dead.kind!="hero":
			if locked.get("id")==dead.id:
				locked = {}
			removed.emit(dead.id)
			units.remove_at(i)
