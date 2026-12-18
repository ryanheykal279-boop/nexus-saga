extends "res://e12/actors/forge.gd"

func build(kind: String, part: String) -> ArrayMesh:
	var weapon := part=="Weapon"
	match kind:
		"melee","ranged":
			if weapon:
				if kind=="melee":
					sabre()
				else:
					staff()
			elif part=="Boot":
				boot()
			else:
				footman(kind=="ranged")
		"siege":
			if weapon:
				mortar()
			else:
				chariot()
		"guardian":
			if weapon:
				gauntlets()
			else:
				colossus()
		"elite":
			panther()
		"wisp":
			manta()
	return finish()

func boot() -> void:
	tube(O,-Y*.32,.091,.073,INK,5)
	tube(-Y*.24,-Y*.44,.1,.07,STONE,5)
	tube(-Y*.44,-Y*.55+Z*.05,.102,.103,ROCK,6,1.47,INK,Y)
	tube(-Y*.28,-Y*.23,.097,.11,GOLD,5)

func footman(mage: bool) -> void:
	# Split mantle, winged pauldrons and a belt over a fitted brigandine.
	var hem := Vector3(0,.17 if mage else .39,-.16)
	tube(hem,Y*.67,.293,.157,SHADOW,7,.99,HUE,Y)
	column(.59,.84,.17,.249,ROCK,6,SLATE)
	column(.599,.663,.176,.199,COPPER,6,BRASS)
	var neck := Y*1.008
	tube(Y*.68,neck,.164,.282,MID,6,.81,HUE)
	tube(Y*.9,neck,.257,.29,GOLD,6,.83,BRASS)
	lozenge(Y*.974+Z*.234,.093,.147,.1,HUE,HOT,4,.58)
	for s in [-1,1]:
		var arm := Vector3(s*.27,.957,0)
		var hand := Vector3(s*.305,.759,.21)
		tube(arm,hand,.115,.073,INK,5)
		tube(hand-Y*.035,hand+Y*.092,.077,.096,STONE,5)
		tube(arm-Y*.049,arm+Y*.051,.159,.166,BRASS,5,.94,GOLD)
		tube(arm+Y*.051,arm+Y*.168+X*s*.07,.171,.054,HUE if mage else SLATE,5,.95,PEARL,Y)
		var tail := Vector3(.202*s,hem.y,-.49 if mage else -.36)
		tube(neck,tail,.185,.011,HUE,4,.71,MID)
		tube(neck-X*.05*s,tail-Y*.064,.092,0,MID,4,1,BRASS)
	# Face guard underneath a swept hood or crested sallet.
	var brow := Vector3(0,1.236,.05)
	tube(neck,brow,.127,.2,INK,7)
	for s in [-1,1]:
		tube(brow+Vector3(.018*s,-.036,.16),brow+Vector3(.162*s,.017,.108),.033,.015,HOT,4)
	if mage:
		tube(neck-Z*.094,brow-Z*.079,.293,.274,SHADOW,7,.97,HUE,Y)
		tube(brow-Z*.079,brow-Z*.341+Y*.233,.274,.069,HUE,7,1,MID,Y)
		tube(brow-Z*.341+Y*.233,brow-Z*.632+Y*.143,.069,0,MID,5)
		tube(brow-Z*.05,brow+Y*.054,.267,.238,BRASS,7,.97,GOLD,Y)
		lozenge(brow+Y*.054+Z*.226,.047,.089,.11,HUE,HOT)
	else:
		tube(neck-Z*.059,brow-Z*.054,.182,.228,STONE,7,.92,ROCK)
		tube(brow,brow+Y*.044,.24,.218,BRASS,7,1,GOLD)
		tube(brow+Y*.044,brow+Y*.198,.218,.069,STONE,7,1,PEARL)
		tube(brow+Z*.22+Y*.123,brow+Z*.25-Y*.14,.064,0,BRASS,4)
		var crown := brow+Y*.165
		tube(crown,crown+Y*.19,.062,.116,SHADOW,6,1.49,HUE)
		tube(crown+Y*.19,crown+Y*.047-Z*.455,.117,.052,HUE,5,.96,MID)
		tube(crown+Y*.047-Z*.455,crown-Y*.201-Z*.52,.056,0,MID,4)
		place(Vector3(-.32,.802,.291),-.26)
		lozenge(O,.315,.451,.321,COPPER,BRASS,4,.33)
		lozenge(Z*.042,.269,.358,.267,SHADOW,HUE,4,.29)
		lozenge(Z*.082,.131,.212,.166,GOLD,EDGE,4,.42)
		lozenge(Z*.13,.086,.13,.082,MID,HOT,4,.29)

func sabre() -> void:
	var tip := Vector3(.1,.64,.65)
	var guard := tip*.187
	tube(-guard,guard,.034,.034,COPPER,5)
	tube(guard-Z*.14+Y*.14,guard+Z*.14-Y*.14,.037,.037,BRASS,4)
	tube(guard,tip*.75,.069,.092,SLATE,4,.53,PEARL)
	tube(tip*.75,tip,.092,0,PEARL,4,.53,IVORY)
	tube(guard+X*.063,tip*.8+X*.065,.026,.016,LIGHT,4)
	lozenge(guard,.089,.092,.089,GOLD,EDGE,4)

func staff() -> void:
	var top := Y*.607+Z*.186
	tube(-top*1.14,top,.032,.039,COPPER,6,1,BRASS)
	lozenge(top-Y*.123,.086,.17,.152,BRASS,GOLD)
	for s in [-1,1]:
		var p: Vector3 = top+Z*.217*s
		tube(top-Y*.107,p,.057,.031,BRASS,4)
		tube(p,top+Y*.248,.031,0,EDGE,4)
	jewel(top+Y*.075,.113,.142,.179,5)

func chariot() -> void:
	tube(-Z*.52+Y*.431,Z*.461+Y*.431,.496,.362,STONE,8,.56,ROCK)
	for s in [-1,1]:
		for i in [-1,1]:
			var p := Vector3(.328*s,.309,.301*i)
			var dir: Vector3 = X*.176*s
			tube(p,p+dir,.294,.29,INK,8)
			tube(p+dir,p+dir*1.23,.29,.241,GOLD,8,1,BRASS)
			tube(p+dir*1.23,p+dir*1.32,.235,.125,STONE,8,1,ROCK)
			tube(p+dir*1.32,p+dir*1.47,.125,.069,MID,6,1,HOT)
		var cheek := Vector3(.39*s,.594,-.2)
		tube(cheek+Z*.72,cheek-Z*.274,.133,.178,BRASS,6,1.22,MID)
		tube(cheek+Y*.063+Z*.647,cheek+Y*.056-Z*.274,.119,.181,HUE,6,1.22,SHADOW)
		tube(cheek-Z*.21,cheek-Z*.51+Y*.486,.152,0,GOLD,5,1,EDGE)
		lozenge(cheek+Y*.186,.136,.231,.339,HUE,LIGHT,4)
	column(.418,.702,.38,.353,INK)
	column(.702,.783,.353,.308,BRASS)

func mortar() -> void:
	var dir := Vector3(0,.28,1)
	tube(-dir*.542,dir*.622,.267,.208,ROCK,8,1,STONE)
	tube(-dir*.632,-dir*.503,.187,.279,COPPER,8,1,BRASS)
	tube(-dir*.71,-dir*.632,.087,.168,LIGHT,6)
	tube(-dir*.398,dir*.061,.273,.246,HUE,8,1,SHADOW)
	for slide in [-.421,.038,.452]:
		tube(dir*slide,dir*(slide+.081),.289,.263,GOLD,8,1,EDGE)
	tube(dir*.536,dir*.631,.273,.263,MID,8,1,HUE)
	tube(dir*.631,dir*.7,.272,.234,GOLD,8,1,BRASS)
	tube(dir*.7,dir*.711,.189,.18,INK,8)
	tube(dir*.711,dir*.733,.129,.122,HOT,8)

func manta() -> void:
	# A blind ray wrapped around a single incandescent amber eye.
	var c := Y*.72
	lozenge(c,.359,.342,.516,ROCK,SHADOW,6)
	lozenge(c+Z*.307,.268,.236,.201,GOLD,EDGE,6,.46)
	lozenge(c+Z*.375,.101,.178,.169,INK,COPPER,4,.65)
	for s in [-1,1]:
		var p := Vector3(.437*s,.971,-.121)
		tube(c,p,.095,.153,HUE,4,1,LIGHT)
		tube(p,p+Vector3(s*.459,.291,-.291),.153,0,MID,4,1,HOT)
		tube(p,p+Vector3(s*.202,-.271,-.41),.141,0,SHADOW,4,1,HUE)
		tube(c+X*.149*s,c+Vector3(.287*s,-.486,.241),.103,0,BRASS,4,1,IVORY)
	tube(c-Z*.158,c-Z*.711,.13,.064,SHADOW,5)
	tube(c-Z*.711,Y*.881-Z*1.031,.064,0,MID,5,1,HOT)

func panther() -> void:
	var hips := Vector3(0,.718,-.501)
	var neck := Y*.903+Z*.256
	var skull := neck+Vector3(0,.133,.351)
	tube(hips,neck,.317,.448,ROCK,7,1.06,SHADOW)
	tube(neck,skull,.411,.314,STONE,6,1.12,ROCK)
	tube(skull,skull-Y*.104+Z*.347,.314,.141,ROCK,6,.96,INK)
	for s in [-1,1]:
		for p: Vector3 in [hips,neck]:
			var joint: Vector3 = p+X*.327*s
			var knee := Vector3(.356*s,.34,p.z+(.116 if p==neck else -.152))
			var toe := Vector3(.382*s,.044,knee.z+.137)
			tube(joint,knee,.207,.129,SHADOW,6,.94,ROCK)
			tube(knee,toe,.152,.136,ROCK,6,1.25,MID)
			tube(toe+Y*.149,toe+Z*.182,.139,.082,IVORY,5)
		var p: Vector3 = skull+X*.214*s
		tube(p,p+Vector3(.222*s,.414,-.246),.146,0,MID,5,1,LIGHT)
		tube(p+Y*.12+Z*.15,p-X*.125*s+Z*.292,.062,.021,HOT,4)
		tube(p+Z*.179,p+Z*.351-Y*.386,.073,0,IVORY,5)
		tube(neck+X*.296*s,neck+Vector3(.81*s,.469,-.371),.231,0,MID,5,1,HOT)
		tube(neck+X*.32*s,neck+Vector3(.72*s,.137,-.546),.219,0,SHADOW,5,1,HUE)
	for i in 4:
		var p := neck.lerp(hips,i*.23)+Y*.31
		tube(p,p+Vector3(0,.367,-.354),.168,0,HUE,4,1,LIGHT)
	tube(hips,hips-Z*.722+Y*.183,.102,.062,ROCK)
	tube(hips-Z*.722+Y*.183,hips-Z*.97+Y*.66,.062,0,HUE,4,1,HOT)

func colossus() -> void:
	# Broken rings, suspended basalt and a corroded ivory mask.
	column(.172,1.475,.18,.621,SHADOW,6,HUE)
	column(.598,.824,.41,.477,COPPER,6,BRASS)
	column(.936,1.741,.484,.931,ROCK,7,SLATE)
	column(1.741,2.056,.93,.634,STONE,7,ROCK)
	band(Y*2.38-Z*.681,1.32,.082,GOLD,1.09)
	band(Y*2.38-Z*.68,1.19,.023,LIGHT,1.09)
	var skull := Vector3(0,2.129,.334)
	lozenge(skull,.538,.562,.611,INK,ROCK,6)
	lozenge(skull+Z*.321,.483,.592,.483,GOLD,IVORY,5,.639)
	lozenge(skull+Z*.607,.126,.461,.374,SHADOW,HOT,4)
	jewel(Y*1.257+Z*.702,.234,.42,.331,5)
	for s in [-1,1]:
		var cheek: Vector3 = skull+Z*.561+X*.143*s
		var horn: Vector3 = skull+X*.639*s
		tube(cheek,cheek+Vector3(.311*s,.169,-.117),.098,.029,INK,4)
		tube(cheek+Z*.053,cheek+Vector3(.219*s,.119,-.037),.056,.034,HOT,4)
		tube(skull,horn,.219,.164,COPPER,6,1,BRASS)
		tube(horn,horn+Vector3(.266*s,.768,-.21),.164,0,BRASS,6,1,IVORY)
		var arm := Vector3(1.087*s,1.674,0)
		lozenge(arm,.511,.586,.541,INK,STONE,5)
		tube(arm,arm+Y*.158,.572,.519,COPPER,5,1,BRASS)
		for i in 3:
			var d := arm+Vector3((i-1)*.26*s,.262,-.13)
			tube(d,d+Vector3((.24+i*.118)*s,1.034-i*.211,-.54),.234,0,SHADOW,5,1,HOT)

func gauntlets() -> void:
	for s in [-1,1]:
		var wrist := Vector3(s*1.167,-.549,.409)
		tube(X*s*1.118,wrist,.216,.387,SHADOW,6,1,HUE)
		tube(wrist,wrist-Y*.141,.408,.454,BRASS,6,1,COPPER)
		tube(wrist-Y*.141,wrist-Y*.614,.454,.342,STONE,6,1,ROCK)
		for i in 3:
			var d := wrist+Vector3((i-1)*.18,-.41,.16)
			tube(d,d+Vector3(0,-.488,.173),.128,0,IVORY,4)
		lozenge(wrist+Z*.393-Y*.241,.156,.278,.221,MID,HOT)
