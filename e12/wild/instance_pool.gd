extends MultiMeshInstance3D
## One fixed allocation per species. Move only visible stems into a compact
## prefix. Geometry, materials and instance order never change on camera pans.
var positions: Array[Transform3D] = []
var tints := PackedColorArray()
var volumes: Array[AABB] = []
var projected: Array[Rect2] = []
var slots := PackedInt32Array()
var submitted := 0
var level := 3
var density := Vector4i(100,100,100,100)

func build(key: String, geometry: Mesh, surface: Material, copies: Array) -> void:
	name = "Stand_" + key
	# Thin the tiny ground details first. Never remove trees, occluders,
	# camp markers or reeds that indicate the playable brush boundary.
	match key:
		"grass": density = Vector4i(37,60,85,100)
		"herb": density = Vector4i(64,79,93,100)
		"sparks": density = Vector4i(33,57,82,100)
		"ffcb6c","ff8782","b0baff": density = Vector4i(56,78,96,100)
	var mesh := MultiMesh.new()
	mesh.transform_format = MultiMesh.TRANSFORM_3D
	mesh.use_colors = true
	mesh.mesh = geometry
	mesh.instance_count = copies.size()
	slots.resize(copies.size())
	slots.fill(-1)
	projected.resize(copies.size())
	var region := AABB()
	for copy in copies:
		var xf: Transform3D = copy[0]
		positions.append(xf)
		tints.append(copy[1])
		# Include the largest local-space sway or animated pollen offset.
		var box := xf * geometry.get_aabb().grow(0.62 if key=="sparks" else 0.17)
		volumes.append(box)
		region = box if positions.size()==1 else region.merge(box)
	mesh.custom_aabb = region
	multimesh = mesh
	material_override = surface
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF

func project(basis: Basis) -> void:
	var orientation := Transform3D(basis, Vector3.ZERO)
	for i in volumes.size():
		var box := orientation * volumes[i]
		projected[i] = Rect2(box.position.x,box.position.y,box.size.x,box.size.y)

func select(area: Rect2, all := false) -> void:
	var count := 0
	var keep := density[level]
	for i in positions.size():
		if not all and not projected[i].intersects(area):
			continue
		if keep<100 and (i*61)%100>=keep:
			continue
		if slots[count]!=i:
			multimesh.set_instance_transform(count,positions[i])
			multimesh.set_instance_color(count,tints[i])
			slots[count] = i
		count += 1
	multimesh.visible_instance_count = count
	visible = count>0
	submitted = count
