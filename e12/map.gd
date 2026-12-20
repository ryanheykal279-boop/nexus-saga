extends Node3D
## The Starford. Three regional mesh layers share a small mipmapped noise atlas.
const Terrain = preload("res://e12/terrain.gd")
const Batch = preload("res://e12/land/batch.gd")
const Paving = preload("res://e12/land/paving.gd")

var noise_atlas: ImageTexture
static var _source: Image

func build(field) -> void:
	# Source is deterministic and shared across restarts. Keep one 192 KiB
	# mip chain in CPU memory and one GPU texture per active arena.
	if not _source:
		var grain := FastNoiseLite.new()
		grain.seed = 512
		grain.frequency = 0.026
		grain.noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH
		grain.fractal_octaves = 5
		_source = grain.get_seamless_image(384,384)
		_source.generate_mipmaps()
	noise_atlas = ImageTexture.create_from_image(_source)
	var earth := Batch.new()
	var stream := Batch.new()
	_landscape(earth,stream)
	earth.bake(self,"Moss and silt",preload("res://e12/land/earth.gdshader"),noise_atlas)
	stream.bake(self,"Jade river",preload("res://e12/land/stream.gdshader"),noise_atlas)
	var road := Paving.new()
	road.build(field)
	road.bake(self,"Starford causeways",preload("res://e12/land/stone.gdshader"),noise_atlas)

func apply_quality(_detail: int, _shadows: int, textures: int) -> void:
	var span := Vector4i(128,192,288,384)[clampi(textures,0,3)]
	if not noise_atlas or noise_atlas.get_width()==span:
		return
	if span==384:
		noise_atlas.set_image(_source)
		return
	# Resize from the original on every change, retaining the same shared
	# ImageTexture object across all ground, river and foliage materials.
	var image := _source.duplicate() as Image
	image.clear_mipmaps()
	image.resize(span,span,Image.INTERPOLATE_BILINEAR)
	image.generate_mipmaps()
	noise_atlas.set_image(image)

func _wear(p: Vector2) -> float:
	# Camp trails running through the gaps in the enclosing rock ridges.
	var q := p.abs()
	var d := Terrain._distance(q,Vector2(4,11),Vector2(10,-1))
	d = minf(d,Terrain._distance(q,Vector2(14,10),Vector2(11,4)))
	d = minf(d,Terrain._distance(q,Vector2(14,10),Vector2(2,-9)))
	d = minf(d,Terrain._distance(q,Vector2(14,10),Vector2(-4,12)))
	d = minf(d,Terrain._distance(q,Vector2(25,14),Vector2(6,-4)))
	return 0.86*(1.0-smoothstep(0.0,5.1,d))

func _landscape(land: Batch, river: Batch) -> void:
	# Denser tessellation only by the river cut, sparse outside play.
	var xs := PackedFloat32Array([-86,-68,-59,-54])
	for i in range(-80,-10):
		xs.append(i*0.625)
	for i in range(-22,23):
		xs.append(i*0.3)
	for i in range(11,81):
		xs.append(i*0.625)
	xs.append_array([54,59,68,86])
	var zs := PackedFloat32Array([-60,-48,-40])
	for i in range(-62,63):
		zs.append(i*0.55)
	zs.append_array([40,48,60])
	var cols := xs.size()
	var river_cols := 29 # -14 through 14 inclusive, at 30 cm intervals
	for j in zs.size():
		var z := zs[j]
		for i in cols:
			var p := Vector2(xs[i],z)
			var q := p.abs()
			var shore := maxf(Terrain.shore(p),-Terrain.isle(p)-0.2)
			var h := Terrain.height(p)
			var edge := minf(Terrain.lane_distance(p)-Terrain.LANE,q.distance_to(Vector2(35,0))-6.5)
			var ao := 1.0-smoothstep(-0.01,1.38,edge)
			var light := smoothstep(-1.0,3.4,minf(47.0-q.x,32.0-q.y))
			var shade := Color(ao,_wear(p),clampf(light*(0.91+0.38*h),0.0,1.0))
			h -= 0.12*(1.0-smoothstep(-0.4,0.44,edge))
			if shore<0.03:
				h = lerpf(Terrain.RIVER-0.17,h,smoothstep(-0.17,0.03,shore))
			land.vertex(p,h,shade,Vector2(shore,0))
			if i and j:
				var n := land.points.size()
				land.join(n-2-cols,n-1-cols,n-1,n-2)
			if q.x<=4.3:
				var bridge := Terrain.lane_distance(p-Vector2(0,0.58))
				var cast := smoothstep(2.4,4.9,bridge)
				river.vertex(p,Terrain.RIVER+0.012,Color(cast,0,0),Vector2(-shore,0))
				if j and p.x > -4.15:
					var n := river.points.size()
					river.join(n-2-river_cols,n-1-river_cols,n-1,n-2)
