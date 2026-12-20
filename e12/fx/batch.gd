extends MeshInstance3D
## Two persistent batches: alpha for cutouts/ribbons, additive for soft light.
## Only stream vertices when there are actually particles in this frame.
var batch := ImmediateMesh.new()
var brush := ShaderMaterial.new()
var writing := false
var submitted := 0
var right := Vector3.RIGHT
var up := Vector3.UP

func setup(additive: bool) -> void:
	brush.shader = preload("shine.gdshader") if additive else preload("pieces.gdshader")
	brush.render_priority = 6 if additive else 5
	cast_shadow = SHADOW_CASTING_SETTING_OFF
	mesh = batch

func begin(camera: Camera3D) -> void:
	batch.clear_surfaces()
	right = camera.basis.x
	up = camera.basis.y
	writing = false
	submitted = 0

func finish() -> void:
	if writing:
		batch.surface_end()

func _point(v: Vector3,x: float,y: float) -> void:
	batch.surface_set_uv(Vector2(x,y))
	batch.surface_add_vertex(v)

func quad(p: Vector3,x: Vector3,y: Vector3,c: Color,kind := 0) -> void:
	if c.a<=0.0 or x.is_zero_approx() or y.is_zero_approx():
		return
	submitted += 1
	if not writing:
		batch.surface_begin(Mesh.PRIMITIVE_TRIANGLES,brush)
		writing = true
	batch.surface_set_uv2(Vector2(kind,0))
	batch.surface_set_color(c)
	_point(p-x-y,-1,-1)
	_point(p-x+y,-1,1)
	_point(p+x+y,1,1)
	_point(p+x+y,1,1)
	_point(p+x-y,1,-1)
	_point(p-x-y,-1,-1)

func ribbon(a: Vector3,b: Vector3,width: float,c: Color) -> void:
	var dir := b-a
	var w := right.cross(up).cross(dir).normalized()
	quad((a+b)*0.5,dir*0.5,w*width,c,4)

func sprite(p: Vector3,r: float,c: Color,kind := 0,angle := 0.0,ratio := 1.0) -> void:
	var x := (right*cos(angle)+up*sin(angle))*r*ratio
	var y := (up*cos(angle)-right*sin(angle))*r
	quad(p,x,y,c,kind)
