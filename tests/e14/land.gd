extends SceneTree
## Deterministic submission estimates by orthographic projected AABB.
## The live renderer's Performance counters remain authoritative.
const World = preload("res://e12/map.gd")
# The dummy renderer returns identity transforms when reading MultiMesh.
# Record actual source bounds at build time on the unmodified E13 project.
class Grove extends "res://e12/wild.gd":
	var original: Array[AABB] = []
	func flush() -> void:
		if not has_method("cull_for"):
			for cell in batches:
				for key in batches[cell]:
					var region := AABB()
					for copy in batches[cell][key]:
						var b: AABB = copy[0]*shapes[key].get_aabb()
						region = b if region.size==Vector3.ZERO else region.merge(b)
					original.append(region)
		super()
const Field = preload("res://e12/field.gd")
const Camera = preload("res://e12/camera.gd")
var cam := Camera.new()
var wild := Grove.new()
var land := World.new()

func _initialize() -> void:
	test.call_deferred()

func sample(layer: Node3D) -> Vector3i:
	var size := cam.size * Vector2(root.get_visible_rect().size.aspect(),1)
	var counts := Vector3i.ZERO
	var index := 0
	for item in layer.get_children():
		if not item is GeometryInstance3D or not item.visible:
			continue
		var geom: Mesh
		var boxes := AABB()
		var instances := 1
		if item is MultiMeshInstance3D:
			var batch: MultiMesh = item.multimesh
			geom = batch.mesh
			instances = batch.visible_instance_count
			if instances<0:
				instances = batch.instance_count
			if wild.original.is_empty():
				instances = item.submitted
				boxes = batch.custom_aabb
			else:
				boxes = wild.original[index]
				index += 1
		elif item is MeshInstance3D:
			geom = item.mesh
			boxes = geom.get_aabb()
		if not instances:
			continue
		var projected: AABB = cam.transform.affine_inverse()*item.transform*boxes.grow(item.extra_cull_margin)
		if not Rect2(-size/2,size).intersects(Rect2(Vector2(projected.position.x,projected.position.y),
				Vector2(projected.size.x,projected.size.y))):
			continue
		if geom is ArrayMesh:
			var length: int = geom.surface_get_array_index_len(0)
			if length<=0:
				length = geom.surface_get_array_len(0)
			counts.z += instances * (length/3)
		else:
			counts.z += instances*2
		counts.x += 1
		counts.y += instances
	return counts

func check_coverage(world, full: bool) -> void:
	# Compute an independent projection for each original stem. A guard
	# band may leave extra stems active, but no on-camera stem may vanish.
	var size := cam.size*Vector2(root.get_visible_rect().size.aspect(),1)
	var area := Rect2(-size*0.5,size)
	var to_view: Transform3D = cam.get_camera_transform().affine_inverse()*world.global_transform
	for group in world.stands:
		if not full and group.density!=Vector4i(100,100,100,100):
			continue
		var next := 0
		for i in group.volumes.size():
			if next<group.submitted and group.slots[next]==i:
				next += 1
			else:
				var box: AABB = to_view*group.volumes[i]
				assert(not area.intersects(Rect2(box.position.x,box.position.y,box.size.x,box.size.y)))
		assert(next==group.submitted)

func test() -> void:
	root.size = Vector2i(1280,720)
	root.add_child(cam)
	root.add_child(land)
	root.add_child(wild)
	var field := Field.new()
	land.build(field)
	wild.build(field,land.noise_atlas)
	print("atlas initial ",land.noise_atlas.get_width()," px, format ",land.noise_atlas.get_image().get_format())
	print("tier | camera | map, orchard (batches, instances, triangles)")
	var upgraded := wild.has_method("apply_quality")
	var tiers := {}
	var source := land.noise_atlas.get_image().get_data()
	for tier in ([3,0,1,2,3] if upgraded else [-1]):
		if upgraded:
			land.call("apply_quality",tier,tier,tier)
			wild.call("apply_quality",tier,tier,tier)
			assert(land.noise_atlas.get_width()==[128,192,288,384][tier])
			assert(land.noise_atlas.get_image().has_mipmaps())
			assert(wild.paint.get_shader_parameter("grain")==land.noise_atlas)
			if tier==3:
				assert(land.noise_atlas.get_image().get_data()==source)
		var total := Vector3i.ZERO
		for at in [Vector2.ZERO,Vector2(-35,0),Vector2(-14,10),Vector2(-22,-24)]:
			cam.arrive(at)
			cam.size = 16.0
			if upgraded:
				wild.call("cull_for",cam)
				check_coverage(wild,tier==3)
			total += sample(wild)
			print(tier," | ",at," | ",sample(land)," ",sample(wild))
		if tiers.has(tier):
			assert(total==tiers[tier])
		tiers[tier] = total
	if upgraded:
		for i in 3:
			assert(tiers[i].x<tiers[i+1].x and tiers[i].y<tiers[i+1].y and tiers[i].z<tiers[i+1].z)
		for i in 20:
			cam.follow(Vector2(17,9),0.06,i<8)
			wild.call("cull_for",cam)
			check_coverage(wild,true)
		cam.projection = Camera3D.PROJECTION_PERSPECTIVE
		wild.call("cull_for",cam)
		for node in wild.get_children():
			if node is MultiMeshInstance3D:
				assert(node.submitted==node.multimesh.instance_count)
		cam.projection = Camera3D.PROJECTION_ORTHOGONAL
		wild.call("cull_for",cam)
		check_coverage(wild,true)
		var full := sample(wild)
		land.call("apply_quality",3,0,0)
		wild.call("apply_quality",3,0,0)
		assert(land.noise_atlas.get_width()==128)
		assert(sample(wild).x<full.x)
		check_coverage(wild,true)
		wild.call("apply_quality",3,3,0)
		assert(land.noise_atlas.get_width()==128 and sample(wild)==full)
		land.call("apply_quality",0,3,3)
		wild.call("apply_quality",0,3,3)
		assert(land.noise_atlas.get_image().get_data()==source and sample(wild).y<full.y)
		wild.call("apply_quality",3,3,3)
		assert(sample(wild)==full)
		print("PASS independent texture, shadow and foliage settings and full restoration")
		print("PASS crop guard, camera pan and zoom, density tiers, shared atlas, full-detail restore")
	print("LAND PASS")
	quit()
