extends "res://e12/land/batch.gd"

const JOINT := Color("38484e")
const BASALT := Color("303d53")
const GILT := Color("d3a459")
const GOLD := Color("ffdd88")
const IRON := Color("526379")
const PALE := Color("d8d5b6")
const MOSS := Color("6c8871")
const TEAM := [Color("42deff"),Color("ff5a74")]
var dice := RandomNumberGenerator.new()

func build(field) -> void:
	dice.seed = 88296
	for path in field.lanes:
		for i in range(1,path.size()):
			var a: Vector2 = path[i-1]
			var b: Vector2 = path[i]
			var axis := (b-a).normalized()
			var left := axis.orthogonal()
			var right := left
			if i>1:
				left = _miter(left,(a-path[i-2]).normalized().orthogonal())
			if i+1 < path.size():
				right = _miter(right,(path[i+1]-b).normalized().orthogonal())
			if a.x < 0 and b.x > 0:
				var l := Vector2(-5.4,a.y)
				var r := Vector2(5.4,b.y)
				_pave(a,l,left,axis.orthogonal())
				_pave(r,b,axis.orthogonal(),right)
				_pave(l,r,axis.orthogonal(),axis.orthogonal(),true)
				_bridge(Vector2(0,a.y))
			else:
				_pave(a,b,left,right)
	for team in 2:
		var sign_x := 2*team-1
		for z in [-22,0,22]:
			_tower(Vector2(sign_x*(18 if not z else 21),z),TEAM[team])
		_palace(Vector2(35*sign_x,0),TEAM[team])

func _miter(a: Vector2, b: Vector2) -> Vector2:
	return (a+b)/(1+a.dot(b))

# Faceted, individually weathered slabs with a narrow sunlit arris and a
# cool right-hand bevel. The interlocking stones stop short of the curb.
func _tile(a: Vector2,b: Vector2,c: Vector2,d: Vector2, tint: Color, y := 0.0) -> void:
	var start := points.size()
	var ring := [a,b,c,d]
	var mid := (a+b+c+d)*0.25
	for k in 4:
		var p: Vector2 = ring[k]
		var edge: Vector2 = ring[(k+1)%4]-p
		var lit := edge.y-edge.x
		var bevel := tint.lightened(.34) if lit < 0 else tint.darkened(.28)
		var r := dice.randf_range(.018,.08)
		for corner: Vector2 in [p+edge.normalized()*r, p+edge*(1.-r/edge.length())]:
			var axis := (mid-corner).normalized()
			var base := corner+axis*.013
			var top := corner+axis*dice.randf_range(.046,.085)
			vertex(base,Terrain.height(base)+y-.036,bevel.darkened(.19))
			vertex(top,Terrain.height(top)+y,tint.lightened(.085) if lit<0 else tint.darkened(.05))
	for i in 8:
		var u := start+i*2
		var v := start+((i+1)%8)*2
		join(u,v,v+1,u+1)
		if i>0 and i<7:
			face(start+1,u+1,v+1)

func _pave(a: Vector2,b: Vector2,l: Vector2,r: Vector2,bridge := false) -> void:
	var length := a.distance_to(b)
	var count := ceili(length/(0.6 if bridge else 1.23))
	for i in count:
		var t := i*1.0/count
		var u := (i+1.0)/count
		var p := a.lerp(b,t)
		var q := a.lerp(b,u)
		var m := l.lerp(r,t)
		var n := l.lerp(r,u)
		polygon([p-m*2.88,q-n*2.88,q+n*2.88,p+m*2.88],-.052,JOINT)
		for side: float in [-1.,1.]:
			var ma := m*side
			var nb := n*side
			var c := BASALT if bridge else Color("818f87")
			if i%5==1 and not bridge:
				c = MOSS
			_tile(p+ma*2.46,q+nb*2.46,q+nb*2.92,p+ma*2.92,c,.048 if bridge else 0.012)
			var gold := GOLD if bridge else GILT.darkened(.18)
			polygon([p+ma*2.35,q+nb*2.35,q+nb*2.42,p+ma*2.42],.011,gold)
			if bridge:
				polygon([p+ma*2.63,q+nb*2.63,q+nb*2.72,p+ma*2.72],.056,GILT)
				var x := p+ma*2.87
				var y := q+nb*2.87
				var start := points.size()
				for pt in [x,y]:
					vertex(pt,Terrain.height(pt),BASALT)
					vertex(pt,-.58,Color("152935"))
				join(start,start+1,start+3,start+2)
	var courses := [-2.46,-1.31,-.48,.48,1.31,2.46]
	for row in 5:
		var e0: float = courses[row]
		var e1: float = courses[row+1]
		var x := 0.0
		while x<length:
			var w := dice.randf_range(1.13,2.16) if not bridge else 0.9
			if x==0 and row%2:
				w *= .5
			if length-x-w<.53:
				w = length-x
			var t := x/length
			var u := minf((x+w)/length,1.0)
			var p := a.lerp(b,t)
			var q := a.lerp(b,u)
			var m := l.lerp(r,t)
			var n := l.lerp(r,u)
			var tint := Color("c6b391") if bridge else Color("99a699")
			tint = tint.lerp(Color("61798b"),dice.randf_range(.02,.24))
			if row==0 or row==4:
				tint = tint.darkened(.13)
			tint = tint.darkened(dice.randf_range(0,.11))
			_tile(p+m*e0,q+n*e0,q+n*e1,p+m*e1,tint)
			x += w

# A narrow torus with a highlight on the sunward lip. The shared inlay work
# follows the curvature of the crown, including the bridge's medallion.
func _trim(p: Vector2, radius: float, width: float, y: float, c: Color, n: int) -> void:
	for i in n+1:
		var v := Vector2.from_angle(i*TAU/n)
		var a := p+v*(radius-width)
		var b := p+v*radius
		var sun := .16*(v.x+v.y)
		vertex(a,Terrain.height(a)+y,c.darkened(.11-sun))
		vertex(b,Terrain.height(b)+y,c.lightened(.09-sun))
		var k := points.size()
		if i:
			join(k-4,k-3,k-1,k-2)

func _kite(p: Vector2, arm: Vector2, width: float,y: float,c: Color) -> void:
	var cross := arm.orthogonal().normalized()*width
	polygon([p-arm,p+cross,p+arm],y,c.lightened(.18))
	polygon([p-arm,p-cross,p+arm],y,c.darkened(.21))

func _star(p: Vector2, r: float,c: Color,y: float) -> void:
	for i in 8:
		var arm := Vector2.from_angle(TAU*i/8)
		var l := r if i%2==0 else r*.64
		var mid := p+arm*l*.45
		_kite(mid,arm*l*.55,r*.164,y,BASALT)
		_kite(mid,arm*l*.49,r*.103,y+.003,c)
	_kite(p,Vector2.UP*r*.29,r*.29,y+.008,GOLD)
	_kite(p,Vector2.UP*r*.17,r*.17,y+.012,BASALT)

func _bridge(p: Vector2) -> void:
	_trim(p,1.72,.22,.027,BASALT,48)
	_trim(p,1.67,.11,.031,GOLD,48)
	_trim(p,1.43,.047,.029,GILT,48)
	_star(p,1.9,GOLD,.035)
	for s: float in [-1.,1.]:
		var v := Vector2(s,0)
		for i in 2:
			var centre := p+v*(3.2+i*2.09)
			var r := PI*.24
			var offset := centre-v*2.54
			band(offset,2.4,2.59,.023,BASALT,16,v.angle()-r,2*r)
			band(offset,2.45,2.54,.027,GOLD,16,v.angle()-r,2*r)
		_kite(p+v*3.12,v*1.03,.33,.032,BASALT)
		_kite(p+v*3.12,v*.87,.22,.037,GILT)
		_kite(p+v*3.12,v*.61,.105,.042,PALE)
		for j: float in [-1.,1.]:
			_post(p+Vector2(4.16*s,j*2.73))
			for n in 3:
				var anchor := p+Vector2((n*1.18+.65)*s,j*2.69)
				_kite(anchor,v*.39,.155,.074,GOLD)
				_kite(anchor,v*.25,.092,.079,BASALT)
		_seal(p+v*10.3,v,TEAM[0 if s<0 else 1])

func _seal(p: Vector2, v: Vector2, team: Color) -> void:
	# The engraved arrows on either side of the ford lead toward mid-river.
	var c := team.lerp(Color("9caa96"),.57)
	for i in 2:
		var o := p+v*i*.31
		for j: float in [-1.,1.]:
			var end := o+v*.56+v.orthogonal()*j
			polygon([o,end,end+v*.06,o+v*.18],.013,Color("60716c"))
			polygon([o+v*.046,end,end+v*.044,o+v*.12],.015,GILT)
	_kite(p-v*.32,v*.64,.31,.019,IRON)
	_kite(p-v*.32,v*.51,.235,.023,PALE)
	_kite(p-v*.32,v*.32,.136,.025,c)

func _post(p: Vector2) -> void:
	# The lanterns stop close to ground level so a champion can pass behind.
	var base := Terrain.height(p)
	var levels := [-.68,.12,.2,.3,.64,.73,.79,1.03,1.38]
	var widths := [.57,.5,.45,.36,.31,.42,.38,.235,.0]
	var tint := [BASALT,IRON,GILT,IRON,BASALT,GOLD,BASALT,Color("68efe3")]
	for j in levels.size()-1:
		for i in 8:
			var a := Vector2.from_angle((i+.5)*TAU/8)
			var b := Vector2.from_angle((i+1.5)*TAU/8)
			var c: Color = tint[j].darkened(.22+.123*(a.x+a.y))
			if j == 7:
				c = c.lightened(.32)
			var k := points.size()
			for step in [j,j+1]:
				var h: float = base+levels[step]
				vertex(p+a*widths[step],h,c)
				vertex(p+b*widths[step],h,c)
			join(k,k+1,k+3,k+2)

func _tower(p: Vector2, c: Color) -> void:
	band(p,0,2.22,.018,JOINT,12)
	_trim(p,2.15,.37,.025,IRON,12)
	_trim(p,2.16,.075,.028,GOLD,12)
	_trim(p,1.85,.16,.03,c,12)
	_trim(p,1.62,.28,.034,BASALT,12)
	_trim(p,1.48,.073,.038,GILT,12)
	for i in 12:
		var arm := Vector2.from_angle(i*TAU/12)
		var base := p+arm*1.86
		_kite(base,arm*.43,.225,.041,BASALT)
		_kite(base,arm*.35,.148,.045,GOLD if i%3==0 else IRON)
		_kite(base,arm*.22,.096,.048,c)
	_star(p,1.45,GILT,.042)

func _palace(p: Vector2,c: Color) -> void:
	# Interlocking radial courses, fluted rim and eight compass needles.
	band(p,0,6.6,.024,BASALT,64)
	_trim(p,6.53,.35,.026,IRON,64)
	_trim(p,6.51,.084,.029,GILT,64)
	_trim(p,6.25,.056,.03,PALE,64)
	for ring in 3:
		var n := [16,24,32][ring] as int
		var inner: float = [2.6,3.95,5.42][ring]
		var outer: float = [3.92,5.27,6.18][ring]
		var stone := IRON.lerp(c,.12) if ring==2 else Color("99a6a1").lerp(c,.094)
		for i in n:
			var a := Vector2.from_angle(TAU*(i+.5*ring)/n)
			var b := a.rotated(TAU/n)
			var tint := stone.darkened(dice.randf_range(.034,.175))
			_tile(p+a*inner,p+a*outer,p+b*outer,p+b*inner,tint,.044)
	_trim(p,5.415,.084,.05,GOLD,64)
	_trim(p,5.22,.054,.051,GILT,64)
	_trim(p,4.12,.241,.05,IRON,64)
	_trim(p,4.03,.07,.053,GILT,64)
	_trim(p,2.76,.21,.05,GILT,48)
	_trim(p,2.44,.16,.043,c,48)
	_trim(p,2.25,.83,.045,IRON,48)
	_trim(p,2.12,.045,.047,GOLD,48)
	for i in 8:
		var angle := TAU*i/8
		var arm := Vector2.from_angle(angle)
		var end := p+arm*5.84
		var mid := p+arm*3.57
		_kite(mid,arm*1.51,.43,.056,BASALT)
		_kite(mid,arm*1.32,.29,.059,GILT)
		_kite(mid,arm*.95,.15,.061,c)
		_kite(end,arm*.76,.69,.052,BASALT)
		_kite(end,arm*.62,.56,.056,GOLD)
		_kite(end,arm*.52,.44,.059,IRON)
		_kite(end,arm*.34,.30,.063,c)
		band(p,5.75,5.86,.05,c,8,angle+.115,TAU/8-.23)
		var inset := p+arm.rotated(PI/8)*3.49
		# Sweep the small lunar crescents around the inner procession.
		for j in 10:
			var t := (j-5)*.25
			var a := arm.rotated(PI/8+t)
			var b := a.rotated(.25)
			var w := .115*(1.-absf(t+.125)*.8)
			polygon([inset+a*.93,inset+b*.93,inset+b*(.93-w),inset+a*(.93-w)],.054,GOLD)
	_star(p,2.25,GOLD,.05)
	# The spawn niche is aligned with the recorded hero spawn at x = ±32.
	var alcove := p-Vector2(signf(p.x)*3,0)
	band(alcove,0,1.045,.066,BASALT,32)
	_trim(alcove,.98,.124,.07,GOLD,32)
	_trim(alcove,.792,.066,.073,c,32)
	_star(alcove,.69,c,.077)
