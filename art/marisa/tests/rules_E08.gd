extends SceneTree
const KIT := preload("res://prototype/marisa/kit.gd")
var game := KIT.new()
var errors := []
var checks := 0
var matrix := 0
var cues := []
var point := Vector2.ZERO
var victim: Dictionary

func check(ok: bool, test: String) -> void:
	checks+=1
	if not ok:
		errors.append(test)
		push_error(test)

func fresh() -> void:
	game.reset()
	victim=game.enemies[0]
	point=victim.p
	cues.clear()

func wait_ticks(n: int) -> void:
	for i in n:
		game.step()

func passive() -> void:
	fresh()
	game.mark(victim,1)
	check(victim.marks==1 and game.slow(victim)==0.0,"first")
	wait_ticks(230)
	game.mark(victim,1)
	check(victim.marks==2 and game.slow(victim)==0.15,"second")
	wait_ticks(119)
	check(game.slow(victim)==0.15,"second at 119")
	wait_ticks(1)
	check(game.slow(victim)==0 and victim.marks==2,"second at 120")
	victim.hidden=true
	check(not game.visible_enemy(victim),"cloak")
	game.mark(victim,2)
	check(game.visible_enemy(victim) and victim.marks==3 and game.slow(victim)==0.30,"full sight")
	wait_ticks(120)
	check(not game.visible_enemy(victim) and game.slow(victim)==0.0,"sight expires")
	game.damage(victim,100,"A")
	check(victim.last==115,"bonus applies for remaining mark life")
	wait_ticks(119)
	check(victim.marks==3,"mark held")
	wait_ticks(1)
	game.damage(victim,100,"A")
	check(victim.marks==0 and victim.last==100 and victim.until.is_empty(),"mark expires")

func trap() -> void:
	fresh()
	var other := game.add_enemy(point+Vector2(0.6,0))
	game.cast("Q",point)
	wait_ticks(17)
	check(victim.marks==0,"windup")
	wait_ticks(1)
	check(game.traps.is_empty() and victim.marks==1 and other.marks==0 and victim.hp==KIT.HP,"single trigger")
	check(game.active(victim,"stun") and game.slow(victim)==0.4,"control")
	game.pursuit=true
	wait_ticks(71)
	check(victim.p==point and game.active(victim,"stun"),"stun movement")
	wait_ticks(1)
	check(not game.active(victim,"stun") and is_equal_approx(victim.p.distance_to(point),2.35*0.6/60.0),"stun expiry and slow")
	wait_ticks(48)
	check(game.slow(victim)==0 and cues.count("trap")==1,"trap slow expires")
	fresh()
	game.cast("Q",game.pos)
	wait_ticks(480)
	game.cast("Q",game.pos+Vector2.LEFT*2)
	wait_ticks(18)
	check(game.traps.size()==2,"two traps")
	wait_ticks(119)
	check(game.traps.size()==2,"last tick")
	wait_ticks(1)
	check(game.traps.size()==1,"trap lifetime 600")
	wait_ticks(480)
	check(game.traps.is_empty() and not cues.has("trap"),"no ghost activation")
	fresh()
	game.cast("Q",point+Vector2.RIGHT*1.5)
	wait_ticks(60)
	check(game.traps.size()==1,"armed")
	victim.p+=Vector2.RIGHT*0.6
	wait_ticks(2)
	check(victim.marks==1 and cues.count("trap")==1,"step onto trap")

func mirror() -> void:
	fresh()
	var home := game.pos
	game.cast("F",point)
	wait_ticks(14)
	check(is_equal_approx(game.pos.distance_to(home),5.5) and game.dash.is_empty(),"dash")
	check(game.mirror.p==home and victim.p.distance_to(home)<point.distance_to(home),"lure")
	wait_ticks(200)
	check(game.mirror.is_empty() and victim.last==300 and victim.marks==1 and game.hp==KIT.LIFE,"destroyed by dummy")
	wait_ticks(90)
	check(victim.hits==1 and cues.count("clone_burst")==1,"destroyed clone detonates once")
	fresh()
	victim.p=home+Vector2(1,0)
	game.apply(victim,"stun",310)
	game.cast("F",point)
	wait_ticks(239)
	check(not game.mirror.is_empty() and victim.hits==0,"clone 239")
	wait_ticks(1)
	check(game.mirror.is_empty() and victim.hits==1 and game.slow(victim)==0.4,"clone 240")
	wait_ticks(120)
	check(game.slow(victim)==0,"clone slow expiry")
	fresh()
	game.cast("F",point)
	wait_ticks(108)
	game.cast("R",victim.p)
	wait_ticks(132)
	check(victim.hits==2 and victim.marks==3 and game.active(victim,"root"),"combo root")
	wait_ticks(35)
	check(game.active(victim,"root"),"root held 35")
	wait_ticks(1)
	check(not game.active(victim,"root"),"root expires at 36")

func ultimate() -> void:
	fresh()
	var edge := game.add_enemy(point+Vector2(5.5,0))
	var outside := game.add_enemy(point+Vector2(5.51,0))
	game.cast("R",point)
	wait_ticks(53)
	check(victim.hits==0 and game.zone.is_empty(),"telegraph")
	wait_ticks(1)
	check(victim.last==900 and edge.last==900 and outside.hits==0,"radius boundary")
	check(game.active(victim,"air") and game.active(victim,"stun") and victim.marks==2,"impact")
	check(game.slow(victim)==0.4 and game.speed_factor(victim)==0.7,"zone")
	edge.p.x+=0.1
	check(game.speed_factor(edge)==1 and game.slow(edge)==0.15,"exit retains only passive")
	outside.p=point
	check(game.speed_factor(outside)==0.7 and outside.hits==0,"enter without impact")
	wait_ticks(89)
	check(game.active(victim,"stun") and game.active(victim,"air"),"air and stun held")
	wait_ticks(1)
	check(not game.active(victim,"stun") and not game.active(victim,"air"),"air and stun 90")
	wait_ticks(149)
	check(game.in_zone(victim),"zone held")
	wait_ticks(1)
	check(game.zone.is_empty() and game.slow(victim)==0 and game.speed_factor(victim)==1 and victim.marks==0,"zone expires")
	check(victim.hits==1 and game.fx.is_empty(),"no repeat or stale fx")
	fresh()
	game.pos=point+Vector2.RIGHT
	game.pursuit=true
	game.zone={"p":point,"end":240}
	game.step()
	check(victim.next_hit==79 and game.hp==KIT.LIFE-120,"AS interval")
	wait_ticks(77)
	check(game.hp==KIT.LIFE-120,"AS delay")
	game.step()
	check(game.hp==KIT.LIFE-240,"AS next attack")

func costs() -> void:
	for code in ["A","Q","E","F","R"]:
		var cost: int = {"A":0,"Q":0,"E":40,"F":60,"R":150}[code]
		var cd: int = {"A":48,"Q":480,"E":360,"F":720,"R":2700}[code]
		fresh()
		check(game.cast(code,point) and game.mana==500-cost,code+" cost")
		check(not game.cast(code,point) and game.mana==500-cost,code+" locked")
		wait_ticks(cd-1)
		check(game.cooldown(code)==1 and not game.cast(code,victim.p),code+" cooldown")
		wait_ticks(1)
		check(game.cooldown(code)==0 and game.cast(code,victim.p) and game.mana==500-2*cost,code+" recast")
		if cost>0:
			fresh()
			game.mana=cost-1
			check(not game.cast(code,point) and game.cooldown(code)==0 and game.mana==cost-1,code+" insufficient")
	fresh()
	game.cast("R",point)
	game.hurt(1500)
	wait_ticks(100)
	check(victim.hits==0 and not game.cast("Q",point),"fall cancels unfinished cast")
	game.reset()
	check(game.mana==500 and game.hp==1200 and game.enemies.size()==1 and game.fx.is_empty() and game.ready_at.is_empty(),"reset")

func combinations() -> void:
	for code in ["A","Q","E","F","R"]:
		for count in [1,3]:
			for n in 4:
				fresh()
				victim.p=game.pos+Vector2(1.3,0)
				for i in count-1:
					game.add_enemy(victim.p+Vector2(0,0.45*(i+1)))
				for d in game.enemies:
					if n>0:
						game.mark(d,n)
				check(game.cast(code,victim.p),"matrix cast")
				if code=="F":
					game.pop_clone()
				wait_ticks(0 if code=="F" else KIT.SKILLS[code].delay)
				for d in game.enemies:
					var targeted: bool = d==victim or code not in ["A","Q"]
					var inc: int = ({"A":0,"R":2}.get(code,1)) if targeted else 0
					var dmg: int = {"A":90,"Q":0,"E":400,"F":300,"R":900}[code] if targeted else 0
					var actual: int = {0:0,90:104,400:460,300:345,900:1035}[dmg] if n==3 else dmg
					var label := "%s x%d marks%d M%d" % [code,count,n,d.id]
					check(d.hp==KIT.HP-actual and d.hits==int(actual>0),label+" damage")
					check(d.marks==mini(n+inc,3),label+" marks")
					check(game.active(d,"root")==(n>=2 and code=="F"),label+" root threshold")
				wait_ticks(360)
				check(game.fx.is_empty() and game.zone.is_empty() and game.mirror.is_empty() and victim.until.is_empty(),"cleanup "+code)
				matrix+=1

func _initialize() -> void:
	game.cue.connect(func(n,_p):cues.append(n))
	passive()
	trap()
	mirror()
	ultimate()
	costs()
	combinations()
	var report := {"rules_checked":checks,"skill_cases":matrix,"errors":errors}
	print(report)
	var f := FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE)
	f.store_string(JSON.stringify(report,"  ")+"\n")
	f.close()
	quit(int(not errors.is_empty()))
