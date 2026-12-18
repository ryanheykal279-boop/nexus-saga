extends Node3D
## One shared seal, two sprite batches and one instanced debris mesh.
## All poses are functions of match time, including respawn and replay.
const Terrain = preload("res://e12/terrain.gd")
const Batch = preload("res://e12/fx/batch.gd")
const SKY := Color("4aeaff")
const PLUM := Color("c05aff")
const SCARLET := Color("ff4769")
const GOLD := Color("ffc875")
const PEARL := Color("fff5dd")
const COUNT := 42
var shards := MultiMeshInstance3D.new()
var glyph := MeshInstance3D.new()
var brush := ShaderMaterial.new()
var sparks := Batch.new()
var bloom := Batch.new()

func setup() -> void:
	add_child(sparks)
	add_child(bloom)
	sparks.setup(false)
	bloom.setup(true)
	brush.shader = preload("mandala.gdshader")
	brush.render_priority = 3
	var plane := PlaneMesh.new()
	plane.size = Vector2(2,2)
	glyph.mesh = plane
	glyph.material_override = brush
	glyph.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(glyph)
	var stone := PrismMesh.new()
	stone.size = Vector3(0.44,0.72,0.34)
	stone.left_to_right = 0.32
	var glaze := StandardMaterial3D.new()
	glaze.vertex_color_use_as_albedo = true
	glaze.roughness = 0.31
	glaze.metallic = 0.26
	stone.material = glaze
	var pool := MultiMesh.new()
	pool.transform_format = MultiMesh.TRANSFORM_3D
	pool.use_colors = true
	pool.mesh = stone
	pool.instance_count = COUNT
	shards.multimesh = pool
	shards.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	shards.hide()
	add_child(shards)

func _begin(cam: Camera3D, point: Vector2, tint: Color, r: float, t: float, style: int) -> Vector3:
	show()
	sparks.begin(cam)
	bloom.begin(cam)
	var center := Vector3(point.x,Terrain.height(point)+0.10,point.y)
	glyph.position = center
	glyph.scale = Vector3(r,1,r)
	brush.set_shader_parameter("phase",t)
	brush.set_shader_parameter("style",style)
	brush.set_shader_parameter("tint",tint)
	return center

func _finish() -> void:
	sparks.finish()
	bloom.finish()

func _orbit(a: float, r: float, h: float) -> Vector3:
	return Vector3(cos(a)*r,h,sin(a)*r)

func arrival(cam: Camera3D, point: Vector2, marisa: bool, t: float) -> void:
	if t>=1:
		hide()
		return
	var color := PLUM if marisa else SKY
	var pulse := sin(t*PI)
	var center := _begin(cam,point,color,2.1+0.68*smoothstep(0,0.6,t),t,int(marisa))
	var h := 3.2*pow(1.0-t,3.0)
	var flash := exp(-pow((t-0.51)*10.0,2.0))
	bloom.sprite(center+Vector3.UP*(h+0.64),3.1,Color(color,pulse*0.67+flash))
	bloom.sprite(center+Vector3.UP*2.2,5.2,Color(color,pulse*0.54),0,0,0.3)
	for i in 12:
		var a := i*TAU/12+t*2.9
		var r := 1.6+0.41*cos(t*TAU)+0.34*(i%2)
		var p := center+_orbit(a,r,h+0.92+0.34*sin(a*3.0+t*4.0)+0.44*(i%2))
		var accent := GOLD if marisa and i%2==0 else PEARL
		if marisa:
			sparks.sprite(p,0.38*pulse,Color(accent,pulse),0 if i%2==0 else 2,
				0.55*sin(a*2.0),0.62+0.25*cos(t*8.0+a))
		else:
			sparks.sprite(p,0.34*pulse,Color(SKY,pulse),2,-0.74*cos(a),0.50)
		bloom.sprite(p,0.76,Color(color,pulse))
		# Fine luminous trails spiral into the landing.
		var prev := p
		for j in range(1,7):
			var tail := p+_orbit(a-j*0.054,r,j*0.045)-_orbit(a,r,0)
			sparks.ribbon(prev,tail,0.018,Color(color,pulse*(1-j/7.0)))
			prev = tail
	for i in 29:
		var life := fposmod(t*1.23+i*0.37,1.0)
		var pos := center+_orbit(2.4*i+t,2.38-life*0.55,life*3.8)
		sparks.sprite(pos,(0.09+i%4*0.045)*pulse,Color(PEARL,sin(PI*life)),1)
	_finish()

func shatter(cam: Camera3D, core: Dictionary, finale: float) -> void:
	if finale>=2.3:
		hide()
		return
	var t := finale-0.65
	var color := SCARLET if core.team==1 else SKY
	var base := _begin(cam,core.p,color,7.3,clampf(t/0.86,0.0,1.0),2)
	var heart := base+Vector3.UP*2.6
	shards.visible = t>=0
	glyph.visible = t>=0
	if t<0:
		var wind := smoothstep(-0.65,0.0,t)
		bloom.sprite(heart,3.8,Color(color,wind))
		bloom.sprite(heart,2.0,Color(PEARL,wind*wind))
		for i in 21:
			var v := _orbit(i*2.4,1.0,0.65*cos(i*3.4))
			var end := heart+v*(0.6+(1-wind)*(3.0+i%4*0.67))
			sparks.ribbon(end,end+v*0.52,0.025,Color(PEARL,wind))
		_finish()
		return
	var flare := exp(-t*5.4)
	bloom.sprite(heart,10.0,Color(color,flare))
	bloom.sprite(heart,5.7,Color(PEARL,flare))
	bloom.sprite(heart,1.8,Color(PEARL,flare),0,0,7.5)
	bloom.sprite(heart,11.0,Color(color,exp(-t*3.0)),0,0,0.18)
	var fade := 1.0-smoothstep(0.6,1.48,t)
	for i in COUNT:
		var speed := 3.8+i%8*0.73
		var v := _orbit(i*2.4,speed,2.0+float(i%7)*0.93)
		var pos := heart+v*t-Vector3.UP*(10.7*t*t)
		var local := maxf(0.0,pos.y-base.y)
		var scale_factor := fade*(0.39+0.16*(i%5))*smoothstep(0.0,0.55,local)
		var chunk := GOLD if i%4==0 else color.lightened((i%3)*0.16)
		var basis3 := Basis.from_euler(Vector3(t*7+i,i+t*9,t*5)).scaled(Vector3.ONE*scale_factor)
		shards.multimesh.set_instance_transform(i,Transform3D(basis3,pos))
		shards.multimesh.set_instance_color(i,chunk)
		if scale_factor<=0.01:
			continue
		bloom.sprite(pos,scale_factor*1.3,Color(chunk,fade))
		var tip := pos
		for k in range(1,5):
			var u := maxf(0,t-0.026*k)
			var end := heart+v*u-Vector3.UP*(10.7*u*u)
			sparks.ribbon(end,tip,0.017*(5-k),Color(chunk,0.23*fade*(5-k)))
			tip = end
	for i in 75:
		var p := heart+_orbit(i*2.4,(2.9+i%11*0.56)*t,0.72*sin(7*i)+(i%4-1)*t-2.4*t*t)
		sparks.sprite(p,(0.12+0.045*(i%5))*fade,Color(PEARL,fade),1)
	_finish()
