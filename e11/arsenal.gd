extends RefCounted
## Attack effects hold unit dictionaries, never nodes that might have been freed.
var shots := []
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
		"A":
			shots.append({p=p, goal=goal, lock=lock, code="A", speed=24.0})
		"Q":
			if traps.size() == 2:
				traps.pop_front()
			traps.append({p=goal, time=10.0, radius=spec.size})
		"E","P":
			shots.append({p=p, goal=goal, lock={}, code=spec.code, speed=15.0})
		"F","S":
			dash = {from=p, goal=goal, age=0.0}
			if spec.code == "F":
				if not echo.is_empty():
					w.blast(echo.p,3.0,300,0.5)
				echo = {p=p, time=4.0}
		"R":
			zones.append({p=goal, time=4.0, delay=0.55, radius=spec.size})
		"H":
			w.hero.hp = minf(w.hero.max_hp,w.hero.hp+310)
			w.flash(goal,1.5,"heal")

func step(w, dt: float) -> void:
	if not dash.is_empty():
		dash.age += dt
		var next: Vector2 = dash.from.lerp(dash.goal,minf(1.0,dash.age/0.2))
		w.hero.p = w.field.trace(w.hero.p,next-w.hero.p,w.units,0.46)
		if dash.age >= 0.2:
			dash = {}
	if not echo.is_empty():
		echo.time -= dt
		if echo.time <= 0:
			w.blast(echo.p,3.0,300,0.5)
			echo = {}
	for s in shots.duplicate():
		if s.code == "A" and s.lock.hp > 0:
			s.goal = s.lock.p
		s.p = s.p.move_toward(s.goal,dt*s.speed)
		if s.p == s.goal:
			shots.erase(s)
			if s.code == "A":
				w.hurt(s.lock,90 if w.jester else 120,w.hero)
				w.flash(s.p,0.75,"hit")
			else:
				w.blast(s.p,2.5 if s.code=="E" else 2.8,400,0.0)
	for t in traps.duplicate():
		t.time -= dt
		if t.time <= 0:
			traps.erase(t)
		elif not w.nearest_enemy(t.p,t.radius,false).is_empty():
			traps.erase(t)
			w.blast(t.p,t.radius,300,1.4)
	for z in zones.duplicate():
		if z.delay > 0:
			z.delay -= dt
			if z.delay <= 0:
				w.blast(z.p,z.radius,900,1.5)
		else:
			z.time -= dt
			if z.time <= 0:
				zones.erase(z)
			else:
				for u in w.units:
					if u.team != 0 and u.p.distance_to(z.p) <= z.radius:
						u.slow = 0.5
