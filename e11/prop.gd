extends "res://e11/sculpt.gd"
## Placeholder models only. Origin at feet, local +Z forward.
const DARK = Color("233049")
const STEEL = Color("8295ae")
const BRASS = Color("f8bd69")
const LIGHT = Color("fff3cf")
const FLAGS = [Color("51e5ff"),Color("ff525e"),Color("ec87ff")]

func build(kind: String, team: int) -> void:
	var tint: Color = FLAGS[team]
	var o := Vector3.ZERO
	if kind in ["tower","base"]:
		var core := kind=="base"
		var r := 1.75 if core else 1.08
		prism(o,r,r*0.91,0.35,DARK)
		prism(Vector3.UP*0.35,r*0.94,r*0.76,0.18,BRASS)
		prism(Vector3.UP*0.53,r*0.78,r*0.54,0.46,STEEL)
		var n := 6 if core else 3
		for i in n:
			var p := Vector3.RIGHT.rotated(Vector3.UP,TAU*i/n)*r*0.8
			prism(p+Vector3.UP*0.3,0.32,0.18,1.46,DARK,5)
			prism(p+Vector3.UP*1.76,0.24,0.12,0.22,BRASS,5)
			prism(p+Vector3.UP*1.98,0.13,0,0.84,tint,5)
		var y := 2.4 if core else 2.05
		var a := r*0.6
		prism(Vector3.UP,0.03,a,y-1,tint.darkened(0.25),6)
		prism(Vector3.UP*y,a,0,1.36,tint.lightened(0.24),6)
		ring(Vector3.UP*y,r*0.98,0.066,BRASS)
		ring(Vector3.UP*(y+0.22),r*0.82,0.066,tint)
	elif kind=="siege":
		slab(o,Vector3(0.85,0.45,1.08),DARK)
		for s in [-1,1]:
			slab(Vector3(s*0.46,0.05,0),Vector3(0.18,0.42,1.18),STEEL)
			prism(Vector3(s*0.34,0.39,0.05),0.16,0,0.53,tint,4)
		slab(Vector3(0,0.48,0.29),Vector3(0.35,0.34,0.99),BRASS)
		slab(Vector3(0,0.51,0.8),Vector3(0.26,0.24,0.07),tint)
	elif kind in ["melee","ranged"]:
		prism(o,0.41,0.24,0.59,tint,6)
		prism(Vector3.UP*0.54,0.29,0.21,0.3,DARK,6)
		prism(Vector3.UP*0.83,0.32,0.13,0.22,tint,6)
		slab(Vector3(0,0.65,0.25),Vector3(0.32,0.08,0.06),LIGHT)
		if kind=="melee":
			slab(Vector3(-0.25,0.2,0.35),Vector3(0.45,0.61,0.13),STEEL)
			prism(Vector3(0.38,0.32,0.27),0.12,0,0.94,LIGHT,4)
		else:
			prism(Vector3(0.37,0.06,0.15),0.05,0.05,1.17,BRASS,5)
			prism(Vector3(0.37,1.23,0.15),0.19,0,0.26,LIGHT,4)
	else:
		var k := 2.15 if kind=="guardian" else (1.45 if kind=="elite" else 0.9)
		prism(o,0.28*k,0.62*k,0.74*k,Color("53486e"),6)
		prism(Vector3.UP*0.74*k,0.62*k,0.29*k,0.41*k,Color("9874ad"),6)
		for s in [-1,1]:
			prism(Vector3(s*0.44,0.74,0)*k,0.23*k,0,0.82*k,BRASS,5)
			prism(Vector3(s*0.58,0,0.15)*k,0.19*k,0.32*k,0.58*k,DARK,5)
			prism(Vector3(s*0.58,0.58,0.15)*k,0.33*k,0,0.48*k,tint,5)
		slab(Vector3(0,0.68,0.52)*k,Vector3(0.57,0.17,0.17)*k,LIGHT)
	finish()
