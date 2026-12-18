extends RefCounted
## Static arena simulation. Team 0 Azure, 1 Crimson, 2 wild.
signal action(code: String)
signal created(unit: Dictionary)
signal removed(id: int)
signal finished(won: bool, center: Vector2)
signal spawned
const Field = preload("res://e11/field.gd")
const Aim = preload("res://e11/targeting.gd")
const Arsenal = preload("res://e11/arsenal.gd")
const FORMATION = [["melee",-0.6,0.0],["melee",0.6,0.0],["ranged",0.42,1.25],["siege",-0.42,2.5]]
# life, attack, reach, interval, speed, footprint
const STATS = {
	"hero":[1200,120,6,0.8,6.5,0.46],
	"base":[4200,0,0,0,0,1.68],
	"tower":[2100,155,8.4,1.15,0,1.0],
	"melee":[410,46,1.45,1.05,2.85,0.34],
	"ranged":[255,56,4.6,1.3,2.85,0.34],
	"siege":[580,84,5.0,1.85,2.85,0.47],
	"wisp":[490,105,1.7,1.1,3.7,0.45],
	"elite":[990,156,2.1,1.35,4.1,0.65],
	"guardian":[2000,230,3.2,1.7,3.1,1.0]
}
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
		cd=0.0, stun=0.0, slow=0.0, aggro=0.0, marks=0, mark_time=0.0, face=Vector2.RIGHT if team==0 else Vector2.LEFT,
		structure=kind in ["tower","base"], minion=kind in ["melee","ranged","siege"]}
	units.append(u)
	if u.structure:
		structures.append(u)
	created.emit(u)
	return u

func start(marisa: bool) -> void:
	jester = marisa
	aim = Aim.new(marisa)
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
	if not locked.is_empty() and locked.hp>0 and locked.p.distance_to(hero.p)<=reach and (structures or not locked.structure):
		return locked
	return nearest_enemy(hero.p,reach,structures)

func nearest_enemy(p: Vector2, reach: float, structures: bool) -> Dictionary:
	var choice := {}
	var best := reach*reach
	for u in units:
		if u.team==0 or u.hp<=0 or (u.structure and not structures):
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

func flash(p: Vector2, radius: float, kind: String, source := Vector2.ZERO) -> void:
	fx.append({p=p,r=radius,kind=kind,source=source,time=0.36})

func mark(u: Dictionary, count: int) -> void:
	if not jester or u.hp<=0:
		return
	u.marks = mini(3,u.marks+count)
	u.mark_time = 4.0
	if u.marks>=2 and not u.structure:
		u.slow = 2.0

func blast(p: Vector2,r: float,damage: int,stun: float) -> void:
	flash(p,r,"burst")
	action.emit("impact")
	for u in units:
		if u.team!=0 and u.hp>0 and p.distance_to(u.p)<=r:
			if not u.structure:
				u.stun = maxf(u.stun,stun)
			hurt(u,damage,hero)
			mark(u,2 if damage==900 else 1)

func hurt(u: Dictionary, value: float, source: Dictionary) -> void:
	if ended or u.hp<=0 or value<=0:
		return
	if u.kind=="hero" and spawn_left>0:
		return
	if source.kind=="hero":
		if jester and u.marks==3 and u.mark_time>0:
			value = roundf(value*1.15)
		if buff>0:
			value *= 1.35
		u.aggro = 3.0
	u.hp = maxf(0,u.hp-value)
	if u.hp>0:
		return
	flash(u.p,u.radius*2,"break")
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

func attack(u: Dictionary, victim: Dictionary) -> void:
	u.face = u.p.direction_to(victim.p)
	if u.cd>0:
		return
	u.cd = u.rate
	var heavy: bool = u.kind=="siege" and victim.structure
	flash(victim.p,0.4,("turret" if u.kind=="tower" else "beam") if u.team==1 else "bolt",u.p)
	hurt(victim,u.damage*(1.65 if heavy else 1.0),u)

func tower_step(tower: Dictionary) -> void:
	var chosen := {}
	var best := INF
	for u in units:
		if u.hp<=0 or u.team!=1-tower.team or u.structure:
			continue
		var d: float = tower.p.distance_to(u.p)
		if d>tower.reach:
			continue
		if u.kind=="hero":
			threat = tower
			if spawn_left>0:
				continue
			d += 100 # Lane soldiers tank first.
		if d<best:
			best = d
			chosen = u
	if not chosen.is_empty():
		attack(tower,chosen)

# One list per occupied cell. No pair of units farther than one cell
# apart can engage in a soldier attack (including its retaliation radius).
func cell(p: Vector2) -> int:
	return floori(p.x/8.0)+floori(p.y/8.0)*32

func neighbours() -> Dictionary:
	var groups := {}
	for unit in units:
		if unit.team==2 or unit.hp<=0:
			continue
		var index := cell(unit.p)
		if not groups.has(index):
			groups[index] = []
		groups[index].append(unit)
	var result := {}
	for index in groups:
		var nearby := []
		for offset in [-33,-32,-31,-1,0,1,31,32,33]:
			if groups.has(index+offset):
				nearby.append_array(groups[index+offset])
		result[index] = nearby
	return result

func soldier(u: Dictionary,dt: float, nearby := units) -> void:
	var chosen := {}
	var best := INF
	var spacing := Vector2.ZERO
	for v in nearby:
		if v.hp<=0 or v.team==2 or u.id==v.id:
			continue
		var d: float = u.p.distance_to(v.p)
		var gap: float = u.radius+v.radius+0.08
		if d<gap and not v.structure:
			var away: Vector2 = v.p.direction_to(u.p) if d>0.001 else Vector2.from_angle(u.id)
			spacing += away*(gap-d)*5.0
		if u.team==v.team:
			continue
		if v.kind=="hero" and (u.aggro<=0 or not hero_visible()):
			continue
		var reach: float = u.reach + (v.radius if v.structure else 0.0)
		if d <= reach+(2 if v.kind=="hero" else 0):
			var priority: float = d+ (10 if v.structure else (-10 if v.kind=="hero" else 0))
			if priority<best:
				chosen = v
				best = priority
	var drift := Vector2.ZERO
	if not chosen.is_empty():
		if u.p.distance_to(chosen.p)<=u.reach+(chosen.radius if chosen.structure else 0):
			attack(u,chosen)
		else:
			drift = u.p.direction_to(chosen.p)
	elif u.index<u.route.size():
		var goal: Vector2 = u.route[u.index]
		if u.p.distance_to(goal)<0.42:
			u.index += 1
		else:
			drift = u.p.direction_to(goal)
	if drift!=Vector2.ZERO:
		u.face = drift
	var speed: float = u.speed*(0.45 if u.slow>0 else 1.0)
	var next: Vector2 = u.p + (drift*speed+spacing.limit_length(2))*dt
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
	var d: float = mob.p.distance_to(hero.p)
	var awake: bool = hero.hp>0 and spawn_left<=0 and (d<5 or mob.aggro>0) and c.p.distance_to(hero.p)<8.5
	if not awake:
		c.wind = 0
		mob.p = mob.p.move_toward(c.p,dt*4.0)
		if mob.p==c.p:
			mob.hp = minf(mob.max_hp,mob.hp+dt*mob.max_hp*0.3)
		return
	danger = mob
	if mob.stun>0:
		c.wind = 0
		return
	mob.face = mob.p.direction_to(hero.p)
	if c.wind>0:
		c.wind -= dt
		if c.wind<=0:
			mob.cd = mob.rate
			flash(mob.p,mob.reach,"claw")
			if d<=mob.reach:
				mana = maxf(0,mana-(55 if c.kind=="guardian" else 26))
				hurt(hero,mob.damage,mob)
	elif d<=mob.reach:
		if mob.cd<=0:
			c.wind = 0.62
	else:
		var step: Vector2 = mob.face*mob.speed*dt*(0.45 if mob.slow>0 else 1.0)
		mob.p = field.trace(mob.p,step,structures,mob.radius*0.65)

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
	threat = {}
	danger = {}
	for event in fx.duplicate():
		event.time -= dt
		if event.time<=0:
			fx.erase(event)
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
	arsenal.step(self,dt)
	if ended:
		return
	for c in camps:
		jungle(c,dt)
	var groups := neighbours()
	for u in units:
		if u.hp<=0:
			continue
		u.cd = maxf(0,u.cd-dt)
		if u.marks>0:
			u.mark_time -= dt
			if u.mark_time<=0:
				u.marks = 0
		u.aggro = maxf(0,u.aggro-dt)
		u.stun = maxf(0,u.stun-dt)
		u.slow = maxf(0,u.slow-dt)
		if u.stun>0:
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
