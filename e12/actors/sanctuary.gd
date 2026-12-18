extends "res://e12/actors/forge.gd"
## Meridian batteries and the two celestial engines.
const H = {"tower":3.35,"base":2.79}

func build(kind: String, part: String) -> ArrayMesh:
	var core := kind=="base"
	var h: float = H[kind]
	match part:
		"BaseMesh":
			pedestal(core)
		"TeamCrystal":
			jewel(O,0.92 if core else 0.45,1.47 if core else 1.04,1.72 if core else 1.76,8)
			if core:
				for i in 4:
					place(radial(PI*i/2.0,.14,0),PI*i/2.0)
					tube(Z*.85,Z*.74+Y*.52,.11,0,EDGE,4)
					tube(Z*.85,Z*.74-Y*.51,.11,0,GOLD,4)
		"Emitter":
			orrery(core)
		"Decor":
			if core:
				pylons()
			else:
				fins()
		"Fractures":
			fracture(h,core)
	return finish()

func pedestal(core: bool) -> void:
	var r := 1.0 if core else 0.65
	var n := 12 if core else 8
	column(-.11,.19,1.88*r,1.82*r,INK,n,ROCK)
	column(.19,.25,1.82*r,1.75*r,GOLD,n,BRASS)
	column(.25,.41,1.75*r,1.59*r,STONE,n,SLATE)
	column(.41,.43,1.57*r,1.57*r,ROCK,n)
	column(.43,.49,1.48*r,1.48*r,SHADOW,n,LIGHT)
	column(.49,.56,1.53*r,1.45*r,COPPER,n,BRASS)
	column(.56,.7,1.45*r,1.24*r,STONE,n,ROCK)
	for i in n:
		var a := TAU*i/n
		place(radial(a,1.56*r,.46),a)
		tube(Z*.24*r-Y*.25,O,.26*r,.19*r,ROCK,4,.79,STONE,Y)
		tube(O,-Z*.21*r+Y*.14,.19*r,.15*r,BRASS,4,.79,GOLD,Y)
		lozenge(Z*.18*r-Y*.063,.071,.12,.097,MID,HOT,4)
	place(O)
	if core:
		column(.7,.78,1.25,1.20,GOLD,12,EDGE)
		column(.78,.82,1.16,1.12,INK,12)
		band(Y*.83,1.04,.042,LIGHT)
		band(Y*.83,.86,.035,BRASS)
		for i in 12:
			var a := TAU*i/12
			place(radial(a,.76,.84),a)
			triangle(-X*.064,X*.064,Z*.19,EDGE)
		place(O)
		column(.8,1.01,.65,.48,STONE,8,BRASS)
		column(1.01,1.13,.48,.38,HUE,8,HOT)
	else:
		column(.64,1.45,.74,.51,ROCK,8,STONE)
		column(1.45,1.56,.52,.6,COPPER,8,EDGE)
		column(1.56,1.84,.62,.7,SHADOW,8,HUE)
		column(1.84,1.96,.7,.89,ROCK,8,STONE)
		column(1.96,2.06,.89,.86,GOLD,8,EDGE)
		column(2.06,2.12,.77,.72,INK,8)
		band(Y*2.13,.64,.06,LIGHT)
		column(2.12,2.31,.49,.24,MID,6,HOT)
		for i in 8:
			var a := TAU*i/8
			place(radial(a,.67,.68),a)
			tube(O,Y*.81-Z*.19,.201,.105,INK,4,.81,SLATE,Y)
			tube(Z*.135,Z*.036+Y*.2,.07,.083,GOLD,4)
			tube(Z*.128+Y*.13,Y*.7-Z*.074,.066,.024,HOT,4,1,HUE)

func fins() -> void:
	# Paired wing guards with a forked, upward-sweeping outside edge.
	for s in [-1,1]:
		place(O,s*PI/2)
		var a := Vector3(0,.55,.92)
		var b := Vector3(0,1.06,.77)
		var c := Vector3(0,1.74,.69)
		var d := Vector3(0,2.12,.91)
		var e := Vector3(0,2.69,1.07)
		var f := Vector3(0,3.53,1.2)
		tube(a,b,.32,.26,STONE,5,1.09,ROCK,Y)
		tube(b,c,.26,.18,ROCK,5,1.09,SLATE,Y)
		tube(c,d,.22,.36,BRASS,5,1.09,COPPER,Y)
		tube(d,e,.36,.21,PEARL,5,1.09,SLATE,Y)
		tube(e,f,.21,0,BRASS,5,1.09,EDGE,Y)
		tube(c+Z*.13,d+Z*.23,.094,.216,GOLD,5,.94,BRASS,Y)
		tube(d+Z*.23,e+Z*.12,.216,.12,SHADOW,5,.94,HUE,Y)
		tube(e+Z*.12,f,.12,0,HUE,5,.94,LIGHT,Y)
		tube(d,e-Z*.24,.19,.09,MID,4,.95,HOT,Y)
		tube(e-Z*.24,f-Z*.14,.09,0,LIGHT,4)
		for k in [-1,1]:
			var p: Vector3 = d+X*.305*k
			tube(p-Y*.26,p,.01,.096,GOLD,4)
			tube(p,p+Y*.36+Z*.11,.096,0,BRASS,4)
			lozenge(p+X*k*.038,.067,.12,.19,HUE,HOT,4)
	for a in [0.,PI]:
		place(Vector3(0,1.83,.76).rotated(Y,a),a)
		lozenge(O,.35,.79,.55,COPPER,BRASS,4,.46)
		lozenge(Z*.09,.283,.58,.43,ROCK,STONE,4,.46)
		lozenge(Z*.14,.216,.51,.36,SHADOW,HUE,4,.46)
		lozenge(Z*.237,.102,.20,.25,MID,HOT,4,.46)

func pylons() -> void:
	for i in 6:
		var a := PI*(i+.5)/3
		place(radial(a,1.53,0),a)
		var k := 1.0 if i%3==1 else .70
		var foot := Y*.38+Z*.22
		var elbow := Y*1.09+Z*.042
		var cap := Y*(2*k)-Z*.13
		var tip := Y*(3.02*k)+Z*.27
		tube(foot,elbow,.47,.36,ROCK,6,1,STONE,Y)
		tube(elbow,cap,.36,.27,SLATE,6,1,PEARL,Y)
		tube(elbow-Z*.26,tip-Z*.22,.163,0,GOLD,5,1,EDGE)
		tube(cap-Y*.24,cap,.34,.35,COPPER,6,1,BRASS)
		tube(cap,tip,.35,0,SHADOW,6,1,LIGHT,Y)
		lozenge(elbow+Z*.29,.249,.42,.45,GOLD,BRASS,4,.67)
		lozenge(elbow+Z*.38,.156,.32,.36,MID,HOT,4,.6)
		for j in [-1,1]:
			tube(cap+X*j*.22,tip+X*j*.22-Y*.14,.11,0,GOLD,5,.84,EDGE)
			tube(foot+X*j*.21,elbow+X*j*.31,.109,.054,GOLD,4,.67,BRASS)
		place(O)
		for j in 6:
			var ang := a+PI*(j+.5)/18
			tube(radial(ang-PI/36,1.52,1.02),radial(ang+PI/36,1.52,1.02),.04,.04,BRASS,4)

func orrery(core: bool) -> void:
	var r := 1.13 if core else .69
	var tilt := .49 if core else .165
	band(O,r+.02,.065,GOLD,tilt)
	band(O,r-.05,.018,HOT,tilt)
	band(O,r+.13,.018,BRASS,-tilt)
	for i in 8:
		var a := PI*i/4
		place(radial(a,r,0).rotated(X,tilt),a)
		lozenge(O,.109,.15,.15,GOLD,EDGE,4)
		if i%2==0:
			tube(O,Z*.25,.09,0,BRASS,4)
			jewel(Z*.125,.056,.09,.09,4)
		if core and i%2:
			jewel(Z*.31+Y*.41,.09,.26,.28,5)

func fracture(h: float, core: bool) -> void:
	var radius := .94 if core else .46
	var high := 1.72 if core else 1.76
	var low := 1.47 if core else 1.04
	for i in 7:
		var last := Y*(h-low)
		for j in range(-5,7):
			var a := TAU*i/7+sin(i*9+j*73)*.32
			var pos := radial(a,radius*(1.0-absf(j)/6.0)+.075,h+j*(high if j>0 else low)/6)
			tube(last,pos,.024,.041,HOT,3)
			last = pos
