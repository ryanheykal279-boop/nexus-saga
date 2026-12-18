extends RefCounted
## Mirror Feint uses one material for all parts. Batch compatible
## skinned parts once, leaving the animated facial shapes on their own nodes.
const REQUIRED := Mesh.ARRAY_FORMAT_VERTEX | Mesh.ARRAY_FORMAT_NORMAL | Mesh.ARRAY_FORMAT_BONES | Mesh.ARRAY_FORMAT_WEIGHTS | Mesh.ARRAY_FORMAT_INDEX
static var sources: Array[ArrayMesh] = []
static var combined: ArrayMesh

static func prepare(echo, glass: ShaderMaterial) -> void:
	var parts: Array[MeshInstance3D] = []
	var meshes: Array[ArrayMesh] = []
	var skin: Skin
	var animated := {}
	var player: AnimationPlayer = echo.player
	var root := player.get_node(player.root_node)
	var idle := player.get_animation(&"Idle")
	for i in idle.get_track_count():
		animated[root.get_node_or_null(NodePath(idle.track_get_path(i).get_concatenated_names()))] = true
	for part: MeshInstance3D in echo.actor.find_children("*","MeshInstance3D",true,false):
		part.material_override = glass
		part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		if part in animated or not part.visible or part.get_child_count()>0:
			continue
		if part.get_parent()!=echo.skeleton or part.skeleton!=^".." or part.transform!=Transform3D.IDENTITY:
			continue
		if not part.skin or (skin and part.skin!=skin) or not _compatible(part.mesh as ArrayMesh):
			continue
		skin = part.skin
		parts.append(part)
		meshes.append(part.mesh)
	if parts.size()<2:
		return
	if meshes!=sources:
		combined = _merge(meshes)
		sources = meshes
	if combined.get_surface_count()==1:
		# Reuse the first clone node's skin and skeleton binding.
		parts[0].mesh = combined
		for i in range(1,parts.size()):
			parts[i].free()

static func _compatible(mesh: ArrayMesh) -> bool:
	if not mesh or mesh.get_blend_shape_count()>0 or mesh.get_surface_count()==0:
		return false
	for i in mesh.get_surface_count():
		var format := mesh.surface_get_format(i)
		if mesh.surface_get_primitive_type(i)!=Mesh.PRIMITIVE_TRIANGLES or (format & REQUIRED)!=REQUIRED:
			return false
		if format & (Mesh.ARRAY_FLAG_USE_8_BONE_WEIGHTS | Mesh.ARRAY_FLAG_USE_2D_VERTICES):
			return false
	return true

static func _merge(meshes: Array[ArrayMesh]) -> ArrayMesh:
	var vertices := PackedVector3Array()
	var normals := PackedVector3Array()
	var bones := PackedInt32Array()
	var weights := PackedFloat32Array()
	var indices := PackedInt32Array()
	for mesh in meshes:
		for s in mesh.get_surface_count():
			var surface := mesh.surface_get_arrays(s)
			var offset := vertices.size()
			vertices.append_array(surface[Mesh.ARRAY_VERTEX])
			normals.append_array(surface[Mesh.ARRAY_NORMAL])
			bones.append_array(surface[Mesh.ARRAY_BONES])
			weights.append_array(surface[Mesh.ARRAY_WEIGHTS])
			var tris: PackedInt32Array = surface[Mesh.ARRAY_INDEX]
			for i: int in tris.size():
				tris[i] += offset
			indices.append_array(tris)
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = vertices
	arrays[Mesh.ARRAY_NORMAL] = normals
	arrays[Mesh.ARRAY_BONES] = bones
	arrays[Mesh.ARRAY_WEIGHTS] = weights
	arrays[Mesh.ARRAY_INDEX] = indices
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
	return mesh
