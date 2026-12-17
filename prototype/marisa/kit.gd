extends RefCounted
## Marisa-only practice simulation. All deadlines are absolute 60 Hz ticks.
signal cue(event: String, point: Vector2)
signal action(code: String, point: Vector2)
const MAG := 200
const LIFE := 1200
const MANA := 500
const HP := 3600
const HOME := Vector2(-3.45,1.0)
const LIMIT := Vector2(12.5,4.8)
# Cooldown and windup in ticks. Reach is measured to the centre of a cast.
const SKILLS := {
	"A":{"name":"Basic Attack","cost":0,"cd":48,"delay":24,"reach":6.0,"size":0.0},
	"Q":{"name":"Hidden Trap","cost":0,"cd":480,"delay":18,"reach":7.5,"size":1.05},
	"E":{"name":"Splitting Dynamite","cost":40,"cd":360,"delay":36,"reach":7.5,"size":2.5},
	"F":{"name":"Mirror Feint","cost":60,"cd":720,"delay":0,"reach":5.5,"size":3.0},
	"R":{"name":"Horn of Catastrophe","cost":150,"cd":2700,"delay":54,"reach":8.0,"size":5.5}
}
var tick := 0
var pos := HOME
var hp := LIFE
var mana := MANA
var ready_at := {}
var enemies := []
var traps := []
var mirror := {}
var zone := {}
var pending := {}
var dash := {}
var fx := []
var logbook := []
var pursuit := false
var last_input := 0
var serial := 0

func log_event(msg: String) -> void:
	logbook.push_front("%05.2f   %s" % [tick/60.0,msg])
	if logbook.size() > 80:
		logbook.pop_back()

func reset() -> void:
	tick=0
	hp=LIFE
	mana=MANA
	pos=HOME
	last_input=0
	serial=0
	pursuit=false
	for list in [enemies,traps,fx,logbook]:
		list.clear()
	for data in [ready_at,zone,mirror,dash,pending]:
		data.clear()
	add_enemy(Vector2(0.65,-0.45))
	log_event("Arena dipulihkan")
	cue.emit("reset",pos)

func add_enemy(point: Vector2) -> Dictionary:
	if enemies.size()>=8:
		log_event("Had 8 sasaran • G untuk pulih")
		return {}
	serial+=1
	var d := {"id":serial,"p":point.clamp(-LIMIT,LIMIT),"hp":HP,"marks":0,
		"until":{},"next_hit":0,"hidden":false,"hits":0,"last":0}
	enemies.append(d)
	log_event("Sasaran %02d" % serial)
	return d

func active(d: Dictionary, status: String) -> bool:
	return d.until.get(status,0)>tick

func apply(d: Dictionary, status: String, duration: int) -> void:
	d.until[status]=maxi(tick+duration,d.until.get(status,0))

func visible_enemy(d: Dictionary) -> bool:
	return d.hp>0 and (not d.hidden or active(d,"sight"))

func nearest(point: Vector2, reach: float, sight := true) -> Dictionary:
	var target := {}
	for d in enemies:
		if d.hp<=0 or (sight and not visible_enemy(d)):
			continue
		var dist := point.distance_to(d.p)
		if dist<=reach:
			reach=dist
			target=d
	return target

func in_zone(d: Dictionary) -> bool:
	return not zone.is_empty() and tick<zone.end and d.p.distance_to(zone.p)<=SKILLS.R.size

func slow(d: Dictionary) -> float:
	if in_zone(d) or active(d,"heavy"):
		return 0.4
	if active(d,"full"):
		return 0.3
	return 0.15 if active(d,"partial") else 0.0

func speed_factor(d: Dictionary) -> float:
	return 0.7 if in_zone(d) else 1.0

func mark(d: Dictionary, amount: int) -> void:
	d.marks=mini(3,d.marks+amount)
	apply(d,"mark",240)
	if d.marks==2:
		apply(d,"partial",120)
	elif d.marks==3:
		apply(d,"full",120)
		apply(d,"sight",120)
	if d.marks>=2:
		cue.emit("slow",d.p)
	cue.emit("mark",d.p)
	effect("mask",d.p,27,0.65)
	log_event("M%d   Deception ×%d" % [d.id,d.marks])

func effect(kind: String, p: Vector2, duration: int, radius := 1.0, text := "", origin := Vector2.ZERO) -> void:
	fx.append({"kind":kind,"p":p,"start":tick,"end":tick+duration,"radius":radius,"text":text,"origin":origin})

func damage(d: Dictionary, amount: int, source: String) -> void:
	var bonus: bool = d.marks==3 and active(d,"mark")
	var value := roundi(amount*115/100.0) if bonus else amount
	d.hp=maxi(0,d.hp-value)
	d.hits+=1
	d.last=value
	effect("number",d.p,50,1.0,("%d!" if bonus else "%d") % value)
	log_event("%s   −%d %s  •  M%d" % [source,value,"MAG" if source!="A" else "ATK",d.id])

func blast(source: String, centre: Vector2) -> void:
	var radius: float = SKILLS[source].size
	effect(source,centre,43 if source=="R" else 32,radius)
	cue.emit({"R":"impact","E":"dynamite","F":"clone_burst"}[source],centre)
	if source=="R":
		zone={"p":centre,"end":tick+240}
		cue.emit("zone",centre)
	for d in enemies:
		if d.hp<=0 or d.p.distance_to(centre)>radius:
			continue
		var bind: bool = d.marks>=2
		match source:
			"E":
				damage(d,240+roundi(0.8*MAG),source)
			"F":
				damage(d,180+roundi(0.6*MAG),source)
				apply(d,"heavy",120)
				cue.emit("slow",d.p)
				if bind:
					apply(d,"root",36)
			"R":
				damage(d,600+roundi(1.5*MAG),source)
				apply(d,"stun",90)
				apply(d,"air",90)
				cue.emit("stun",d.p)
				cue.emit("slow",d.p)
		if d.hp>0:
			mark(d,2 if source=="R" else 1)

func cooldown(code: String) -> int:
	return maxi(ready_at.get(code,0)-tick,0)

func reject(reason: String) -> bool:
	log_event(reason)
	return false

func aim(code: String, point: Vector2) -> Vector2:
	var dir := point-pos
	if code=="F":
		dir=(dir.normalized() if dir.length()>0.01 else Vector2.RIGHT)*5.5
	return (pos+dir.limit_length(SKILLS[code].reach)).clamp(-LIMIT,LIMIT)

func cast(code: String, point: Vector2) -> bool:
	if hp==0:
		return reject("G untuk pulih")
	if not pending.is_empty() or not dash.is_empty():
		return reject("Sedang melancar")
	var spec: Dictionary = SKILLS[code]
	if cooldown(code)>0:
		return reject("%s   %.1f s" % [spec.name,cooldown(code)/60.0])
	if mana<spec.cost:
		return reject("Mana tidak cukup")
	var p := aim(code,point)
	var target := {}
	if code=="A":
		target=nearest(point,1.4)
		if target.is_empty() or pos.distance_to(target.p)>spec.reach:
			target=nearest(pos,spec.reach)
		if target.is_empty():
			return reject("Tiada sasaran dalam jarak")
		p=target.p
	mana-=spec.cost
	ready_at[code]=tick+spec.cd
	last_input=tick
	log_event(spec.name)
	action.emit(code,p)
	cue.emit({"A":"basic","Q":"trap_cast","E":"card_cast","F":"dash","R":"horn"}[code],pos)
	if code=="F":
		mirror={"p":pos,"end":tick+240,"hp":int(LIFE*0.25)}
		dash={"from":pos,"to":p,"start":tick,"end":tick+14}
		effect("trail",p,26,1.0,"",pos)
	else:
		pending={"code":code,"p":p,"target":target,"start":tick,"end":tick+spec.delay}
		if code in ["A","E"]:
			effect("card",p,spec.delay,1.0,code,pos)
		if code=="R":
			effect("horn",pos,54,1.0,"",p)
	return true

func resolve() -> void:
	var p: Vector2 = pending.p
	match pending.code:
		"A":
			var d: Dictionary = pending.target
			if d.hp>0:
				damage(d,90,"A")
				effect("hit",d.p,15,0.5)
		"Q":
			if traps.size()>=2:
				traps.pop_front()
			traps.append({"p":p,"start":tick,"end":tick+600})
			effect("plant",p,22,1.05)
		_:
			blast(pending.code,p)
	pending={}

func pop_clone() -> void:
	if mirror.is_empty():
		return
	var p: Vector2 = mirror.p
	mirror={}
	blast("F",p)

func hurt(value: int) -> void:
	if hp<=0:
		return
	var before := hp
	hp=maxi(0,hp-value)
	effect("wound",pos,28,0.65,"−%d" % value)
	log_event("Marisa   −%d HP" % value)
	if hp==0:
		pending={}
		dash={}
		action.emit("K",pos)
		cue.emit("death",pos)
	else:
		if pending.is_empty() and dash.is_empty():
			action.emit("H",pos)
		cue.emit("hit",pos)
		if before>LIFE*0.25 and hp<=LIFE*0.25:
			cue.emit("low",pos)

func try_walk(d: Dictionary, goal: Vector2) -> void:
	# Pick a free lane when several dummies converge on a clone.
	var delta: Vector2 = (goal-d.p).normalized()*2.35*(1.0-slow(d))/60.0
	for turn in [0.0,0.55,-0.55,1.14,-1.14,1.55,-1.55]:
		var candidate: Vector2 = (d.p+delta.rotated(turn)).clamp(-LIMIT,LIMIT)
		var blocked := false
		for peer in enemies:
			if peer.id==d.id or peer.hp<=0:
				continue
			if candidate.distance_to(peer.p)<minf(1.15,d.p.distance_to(peer.p)):
				blocked=true
				break
		if not blocked:
			d.p=candidate
			return

func update_enemy(d: Dictionary) -> void:
	if d.hp<=0 or active(d,"stun") or active(d,"air"):
		return
	var lure: bool = not mirror.is_empty() and d.p.distance_to(mirror.p)<=7.0
	if not lure and (not pursuit or hp==0):
		return
	var goal: Vector2 = mirror.p if lure else pos
	if d.p.distance_to(goal)>1.1:
		if not active(d,"root"):
			try_walk(d,goal)
	elif tick>=d.next_hit:
		d.next_hit=tick+ceili(54.0/speed_factor(d))
		effect("strike",goal,13,0.45)
		if lure:
			mirror.hp-=110
			if mirror.hp<=0:
				pop_clone()
		else:
			hurt(120)

func step() -> void:
	tick+=1
	for i in range(fx.size()-1,-1,-1):
		if fx[i].end<=tick:
			fx.remove_at(i)
	for d in enemies:
		for key in d.until.keys():
			if not active(d,key):
				d.until.erase(key)
		if not active(d,"mark"):
			d.marks=0
	if not zone.is_empty() and tick>=zone.end:
		zone={}
	if not dash.is_empty():
		var t: float = (tick-dash.start)/14.0
		pos=dash.from.lerp(dash.to,1.0-pow(1.0-t,2))
		if tick>=dash.end:
			dash={}
	if not pending.is_empty() and tick>=pending.end:
		resolve()
	if not mirror.is_empty() and tick>=mirror.end:
		pop_clone()
	for d in enemies:
		update_enemy(d)
	for i in range(traps.size()-1,-1,-1):
		var trap: Dictionary = traps[i]
		if tick>=trap.end:
			traps.remove_at(i)
			continue
		var d := nearest(trap.p,SKILLS.Q.size,false)
		if not d.is_empty():
			traps.remove_at(i)
			apply(d,"stun",72)
			apply(d,"heavy",120)
			mark(d,1)
			effect("trap",trap.p,42,1.3)
			for event in ["trap","stun","slow"]:
				cue.emit(event,trap.p)
	if hp>0 and tick-last_input>=600:
		cue.emit("idle",pos)
		last_input=tick
