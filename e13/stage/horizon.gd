extends Control
## Static layer. Retain these draw commands between frames, including the
## hand-shaped skyline, fluted roofs and deterministic detail along ridges.
const AURA := preload("res://e12/ui/aura.tres")
const MOUNTAINS := [
	[-41,-14,-83,-66,-114,-59,-76,-35,-18,-39,-31,-20,-8,-65,-29,-105,-67,-46,-89,-43,-20],
	[-165,-83,-69,-44,-35,-18,-30,-3,12,-13,11,22,8,-14,7,-26,-22,-58,-36,-65,-51],
	[-98,-44,-9,-27,21,57,39,70,92,52,83,49,89,69,55,21,-2,12,-19,-63,-87]
]
var rng := RandomNumberGenerator.new()

func _ready() -> void:
	mouse_filter = MOUSE_FILTER_IGNORE
	resized.connect(queue_redraw)

func _haze(p: Vector2, w: float, h: float, tint: Color) -> void:
	draw_texture_rect(AURA, Rect2(p-Vector2(w,h),Vector2(w,h)*2),false,tint)

func _mountain(layer: int, stone: Color, fog: Color) -> void:
	var points := PackedVector2Array()
	var colors := PackedColorArray()
	var heights: Array = MOUNTAINS[layer]
	var offset := 424 + layer * 29
	var dx := 82.0
	var profile := FastNoiseLite.new()
	profile.seed = 232 + layer
	profile.frequency = 0.021
	profile.fractal_octaves = 4
	var slope := 0.0
	for j in range(-300,301):
		var x := float(j*4)
		var k := clampf(x/dx+10.0,0.0,19.999)
		var base := lerpf(heights[int(k)],heights[int(k)+1],fmod(k,1.0))
		var y := offset + base + 37*profile.get_noise_1d(x) + rng.randf_range(-2.3,2.3)
		points.append(Vector2(x,y))
		slope = lerpf(slope,y,0.24) if j > -300 else y
		colors.append(stone.lerp(fog,clampf(0.12+(slope-y)*0.018,0,0.28)))
	for x in [1200,-1200]:
		points.append(Vector2(x,790))
		colors.append(fog)
	draw_polygon(points,colors)
	for i in range(3,points.size()-5,3):
		var p := points[i]
		var tangent := points[i+3]-p
		if tangent.y > 0:
			var edge := p + Vector2(rng.randf_range(-56,4),77)*rng.randf_range(0.32,1.23)
			draw_polygon([p,p+tangent,edge],[Color(fog,0.16),Color(fog,0.08),Color(fog,0)])
		if layer == 2:
			for j in 4:
				var tree := p + Vector2(j*3,3+0.25*j*tangent.y)
				var h := rng.randf_range(4,16)
				draw_colored_polygon([tree+Vector2(-2,1),tree+Vector2(0,-h),tree+Vector2(2,1)],stone)
	for i in 14:
		_haze(Vector2(rng.randf_range(-900,900),offset+rng.randf_range(-10,65)),315,rng.randf_range(12,45),Color(fog,0.23))

func _spire(origin: Vector2, h: float, w: float, dark: Color, light: Color) -> void:
	var crown := origin - Vector2(0,h*0.62)
	for sign_x in [-1,1]:
		var wing := Vector2(sign_x*w,0)
		var lit: bool = sign_x < 0
		draw_colored_polygon([origin,origin+wing,crown+wing*0.64,crown],light if lit else dark)
		for tier in [1,0]:
			var at := crown + Vector2(0,tier*h*0.128)
			var roof: Vector2 = wing * (1.3 + 0.28*tier)
			var eave: Vector2 = at + roof - Vector2(0,w*0.55)
			var pinnacle := at+Vector2(0,-h*(0.37 if tier==0 else 0.20))
			draw_colored_polygon([at,pinnacle,at+roof*0.52-Vector2(0,w),eave,at+roof*0.71],light if lit else dark)
			draw_line(pinnacle,at+roof*0.52-Vector2(0,w),Color("c5dfff70"),0.9,true)
			draw_line(eave,at,Color("f3d89a90"),0.85,true)
		for j in 3:
			var slit := crown + wing*0.38 + Vector2(0,h*(0.20+j*0.107))
			draw_line(slit,slit+Vector2(0,h*0.065),Color("b9f2ffb3"),1.25,true)
	var apex := origin + Vector2(0,-h)
	draw_line(apex+Vector2(0,6),apex-Vector2(0,8),Color("ffdab4ac"),1,true)
	_haze(apex,7,12,Color("ffdfa8a6"))

func _isle(origin: Vector2, scale_factor: float) -> void:
	draw_set_transform(size*0.5+origin-Vector2(0,360),0,Vector2.ONE*scale_factor)
	var dark := Color("1e3865")
	var light := Color("416590")
	for loc in [Vector3(-43,52,6),Vector3(-12,86,9),Vector3(39,74,7),Vector3(20,60,7)]:
		_spire(Vector2(loc.x,0),loc.y*rng.randf_range(0.83,1.36),loc.z,dark,light)
	_spire(Vector2(4,0),rng.randf_range(121,154),13,dark,light)
	for x in range(-58,64,8):
		var roof: Vector2 = Vector2(x,rng.randf_range(-34,-9))
		draw_rect(Rect2(roof,Vector2(9,-roof.y+4)),dark.lerp(light,_rand_scale(x)))
		draw_line(roof,roof+Vector2(8,0),Color("ffddabb3"),1.1,true)
	for x in range(-64,64,8):
		var shelf := Vector2(x,rng.randf_range(-7,1))
		var d := (1.0-absf(x/70.0))*rng.randf_range(48,116)
		draw_polygon([shelf,shelf+Vector2(12,0),Vector2(x*0.62+6,d),Vector2(x*0.62,d)],
			[dark,light,Color("538bb1"),dark])
		if x%24 == 0:
			draw_line(shelf+Vector2(0,3),shelf+Vector2(0,d+74),Color("c0ffff55"),1.55,true)
	for i in 6:
		_haze(Vector2(rng.randf_range(-56,56),rng.randf_range(15,73)),102,15,Color("a3e5ff39"))

func _rand_scale(x: int) -> float:
	return clampf(0.32 - x*0.005 + rng.randf_range(-0.2,0.2),0,1)

func _draw() -> void:
	rng.seed = 171
	var origin := size*0.5-Vector2(0,360)
	draw_set_transform(origin)
	for i in 420:
		var p := Vector2(rng.randf_range(-1200,1200),rng.randf_range(-240,357))
		draw_circle(p,rng.randf_range(0.45,1.25),Color("d8f6ff",rng.randf_range(0.21,0.92)),true,-1,true)
	_mountain(0,Color("6892bd"),Color("c4e9f9"))
	_isle(Vector2(-380,340),0.94)
	_isle(Vector2(352,371),0.62)
	_isle(Vector2(593,315),1.12)
	_isle(Vector2(-758,312),1.53)
	draw_set_transform(origin)
	_mountain(1,Color("294b7b"),Color("7ba5c7"))
	_mountain(2,Color("0a1b3a"),Color("132243"))
	draw_polygon([Vector2(-1200,395),Vector2(1200,395),Vector2(1200,700),Vector2(-1200,700)],
		[Color("060f2500"),Color("060f2500"),Color("050e20"),Color("050e20")])
	draw_rect(Rect2(-1200,700,2400,800),Color("050e20"))
