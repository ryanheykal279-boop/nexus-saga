extends RefCounted
## Positions and timers only. Rendering and sound subscribe to the battle.
const LURE := 7.0
const HORN_DELAY := 0.55
const DASH_TIME := 0.2
var shots := []
# Free list only limits idle memory. Never drop live projectiles.
const STORED_SHOTS := 16
var _available: Array[Dictionary] = []
var _unlocked := {}
var traps := []
var zones := []
var dash := {}
var echo := {}

func fire(w, spec: Dictionary, goal: Vector2, lock: Dictionary) -> void:
	var p: Vector2 = w.hero.p
	var heading := p.direction_to(goal)
	if heading != Vector2.ZERO:
		w.heading = heading
	w.action.emit(spec.code)
	match spec.code:
		"A","E","P":
			# Only a basic attack homes. A lob always travels to its selected endpoint.
			var shot: Dictionary = {} if _available.is_empty() else _available.pop_back()
			shot.p = p
			shot.from = p
			shot.goal = goal
			shot.lock = lock if spec.code=="A" else _unlocked
			shot.code = spec.code
			shot.speed = 24.0 if spec.code=="A" else 15.0
			shot.radius = spec.size
			shots.append(shot)
		"Q":
			if traps.size()==2:
				traps.pop_front()
			traps.append({p=goal, time=10.0, radius=spec.size})
		"F","S":
			dash = {from=p, goal=goal, age=0.0, code=spec.code}
			if spec.code=="F":
				pop_echo(w)
				var life: float = w.hero.max_hp*0.25
				echo = {p=p,time=4.0,hp=life,max_hp=life,kind="echo",id=-1,team=0,
					structure=false,radius=w.hero.radius,hit=0.0}
		"R":
			zones.append({p=goal, from=p, time=4.0, delay=HORN_DELAY, radius=spec.size})
		"H":
			w.hero.hp = minf(w.hero.max_hp,w.hero.hp+310)
			w.flash(goal,1.5,"heal",p,"H")
			w.feedback.emit("H","hit",goal)

func pop_echo(w) -> void:
	if echo.is_empty():
		return
	var p: Vector2 = echo.p
	echo = {}
	w.blast(p,3.0,300,"F")

func lures(p: Vector2) -> bool:
	return not echo.is_empty() and p.distance_squared_to(echo.p)<=LURE*LURE

func in_zone(p: Vector2) -> bool:
	for z in zones:
		if z.delay<=0 and z.time>0 and p.distance_squared_to(z.p)<=z.radius*z.radius:
			return true
	return false

func step(w, dt: float) -> void:
	if not dash.is_empty():
		dash.age += dt
		var next: Vector2 = dash.from.lerp(dash.goal,minf(1.0,dash.age/DASH_TIME))
		w.hero.p = w.field.trace(w.hero.p,next-w.hero.p,w.structures,w.hero.radius)
		if dash.age >= DASH_TIME-0.000001:
			if dash.code=="S":
				w.feedback.emit("S","hit",w.hero.p)
			dash = {}
	if not echo.is_empty():
		echo.time -= dt
		echo.hit = maxf(0.0,echo.hit-dt/0.16)
		if echo.time<=0.000001 or echo.hp<=0:
			pop_echo(w)
	for i in range(shots.size()-1,-1,-1):
		var s: Dictionary = shots[i]
		if s.code=="A" and s.lock.hp>0:
			s.goal = s.lock.p
		s.p = s.p.move_toward(s.goal,dt*s.speed)
		# Repeated float32 vector steps can fall micrometres short on the impact frame.
		if s.p.distance_to(s.goal)>0.0001:
			continue
		s.p = s.goal
		shots.remove_at(i)
		if s.code!="A":
			w.blast(s.p,s.radius,400,s.code)
		elif s.lock.hp>0:
			w.hurt(s.lock,90 if w.jester else 120,w.hero)
			w.flash(s.p,0.75,"hit",s.from,"A")
			w.feedback.emit("A","hit",s.p)
		else:
			w.feedback.emit("A","miss",s.p)
		# Retire only once all impact callbacks have finished. In particular,
		# do not retain the victim, its path or parent state in the free list.
		s.lock = _unlocked
		if _available.size()<STORED_SHOTS:
			_available.append(s)
	for i in range(traps.size()-1,-1,-1):
		var t: Dictionary = traps[i]
		t.time -= dt
		if t.time<=0.000001:
			traps.remove_at(i)
			w.feedback.emit("Q","miss",t.p)
		elif not w.nearest_enemy(t.p,t.radius,false).is_empty():
			traps.remove_at(i)
			w.blast(t.p,t.radius,300,"Q")
	for i in range(zones.size()-1,-1,-1):
		var z: Dictionary = zones[i]
		if z.delay>0:
			z.delay -= dt
			if z.delay>0.000001:
				continue
			z.time += z.delay
			z.delay = 0.0
			w.blast(z.p,z.radius,900,"R")
		else:
			z.time -= dt
		if z.time<=0.000001:
			zones.remove_at(i)
