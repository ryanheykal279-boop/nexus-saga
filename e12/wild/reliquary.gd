extends "res://e12/wild/botany.gd"
## Inlaid shards of a collapsed astral observatory surround each camp.

const BRONZE := Color("85614f")
const IVORY := Color("eac390")
const SHADOW := Color("182436")
const SLATE := Color("526371")

func paving(o: Vector3, a: float,b: float,inner: float,outer: float,t: Color) -> void:
	var u := ray(a)
	var v := ray(b)
	strip(o+u*inner,o+v*inner,o+u*outer,o+v*outer,t,t)

func gem(o: Vector3,h: float,w: float,out: Vector3,col: Color) -> void:
	var mid := o+Vector3.UP*h*0.63+out*0.7
	var tip := o+Vector3.UP*h+out
	for i in 5:
		var u := ray(i*TAU/5)
		var v := ray((i+1)*TAU/5)
		var t := col.darkened(0.23+u.x*0.21)
		strip(o+u*w*0.58,o+v*w*0.58,mid+u*w,mid+v*w,t.darkened(0.64),t)
		point(mid+u*w,t)
		point(mid+v*w,t)
		point(tip,col.lightened(0.53))

func warning(ember: Color) -> void:
	var apex := Vector3.UP*1.23
	limb(Vector3.DOWN*0.1,apex,0.18,0.086,BRONZE,6)
	limb(apex*0.46,apex*0.54,0.24,0.21,IVORY,6)
	limb(apex*0.8,apex,0.18,0.26,IVORY,6)
	for side in [-1,1]:
		var wing := Vector3(0.43*side,0.3,0)
		var tip := Vector3(0.47*side,0.71,0)
		limb(apex*0.91,apex+wing,0.12,0.09,IVORY,4)
		limb(apex+wing,apex+tip,0.09,0.001,IVORY,4)
	gem(apex,0.81,0.21,Vector3.ZERO,ember)

func arena(kind: String) -> void:
	var boss := kind == "guardian"
	var ember := Color("de85ff") if boss else (Color("ff8a48") if kind=="elite" else Color("60ede9"))
	var radius := 3.26 if boss else 2.29
	var n := 32 if boss else 24
	for i in n:
		var a := TAU*i/n
		var b := a+TAU/n
		var u := ray(a)
		var v := ray(b)
		var stone := SLATE.darkened(r(0,0.17))
		var center := Vector3.ZERO
		strip(u*radius-Vector3.UP*0.58,v*radius-Vector3.UP*0.58,u*radius,v*radius,SHADOW,SLATE)
		point(center,SLATE.darkened(0.58))
		point(u*radius,SHADOW)
		point(v*radius,SHADOW)
		paving(center+Vector3.UP*0.006,a+0.004,b-0.004,0.51*radius,0.79*radius,stone.darkened(0.35))
		paving(center+Vector3.UP*0.013,a,b,0.6*radius,0.615*radius,BRONZE)
		paving(center+Vector3.UP*0.014,a,b,0.74*radius,0.756*radius,IVORY)
		paving(center+Vector3.UP*0.004,a,b,0.8*radius,0.84*radius,ember)
		var o := center+Vector3.UP*r(0.036,0.054)
		var offset := r(0,0.084)
		paving(o,a+0.004,b-0.004,0.855*radius,radius+offset,stone)
		strip(u*(radius+offset),v*(radius+offset),o+u*(radius+offset),o+v*(radius+offset),SHADOW,SLATE)
		paving(o+Vector3.UP*0.006,a+0.009,b-0.009,0.86*radius,0.892*radius,BRONZE if i%2 else IVORY)
		if i%4==0:
			var axis := ray(a+PI/n)
			var wing := ray(a+PI/n+PI/2)*0.115
			var peak := o+axis*radius*0.93+Vector3.UP*0.024
			tri(peak-wing,peak+wing,peak+axis*0.11,IVORY)
			tri(peak-wing,peak+wing,peak-axis*0.29,ember)
	# Inlaid star, with a negative space in its centre.
	for i in 8:
		var u := ray(TAU*i/8)
		var v := ray(TAU*i/8+PI/4)
		var mid := (u+v).normalized()*radius
		var o := Vector3.UP*0.021
		paving(o,TAU*i/8,TAU*(i+1)/8,radius*0.22,radius*0.26,BRONZE)
		var peak := mid*(0.71 if i%2==0 else 0.48)
		tri(o+u*radius*0.26,o+mid*0.31,o+peak,IVORY)
		tri(o+v*radius*0.26,o+mid*0.31,o+peak,BRONZE)
	# Jagged pairs at the back leave both lateral approaches open.
	for side in [-1,1]:
		var foot := Vector3(0.65*side,0,-0.76)*radius
		if boss:
			gem(foot,1.68,0.35,Vector3(0.34*side,0,-0.3),ember)
		gem(foot,0.76,0.21,Vector3(0,0,-0.34),ember)
		gem(foot,0.49,0.14,Vector3(0.42*side,0,0.1),ember)
