extends RefCounted
## Derivative for the E08 scene only. One surface per shared paint.
## Keep every morph, animated node, pivot and multi-material part independent.
const PATH := "res://e14/render/marisa_costume.res"
const INPUTS := Mesh.ARRAY_FORMAT_VERTEX | Mesh.ARRAY_FORMAT_NORMAL | Mesh.ARRAY_FORMAT_TANGENT | Mesh.ARRAY_FORMAT_TEX_UV | Mesh.ARRAY_FORMAT_TEX_UV2 | Mesh.ARRAY_FORMAT_BONES | Mesh.ARRAY_FORMAT_WEIGHTS | Mesh.ARRAY_FORMAT_INDEX

static func collect(hero) -> Dictionary:
	var driven := {}
	var player: AnimationPlayer = hero.player
	var base := player.get_node(player.root_node)
	for clip in player.get_animation_list():
		var anim := player.get_animation(clip)
		for i in anim.get_track_count():
			driven[base.get_node_or_null(NodePath(anim.track_get_path(i).get_concatenated_names()))] = true
	var grouped := {}
	var binding: Skin
	for g: MeshInstance3D in hero.actor.find_children("*","MeshInstance3D",true,false):
		if g in driven or not g.visible or g.get_child_count() or g.material_override or g.material_overlay:
			continue
		if g.get_parent()!=hero.skeleton or g.transform!=Transform3D.IDENTITY or g.skeleton!=^"..":
			continue
		if not g.skin or (binding and binding!=g.skin):
			continue
		var m := g.mesh as ArrayMesh
		if not m or m.get_blend_shape_count() or m.get_surface_count()!=1:
			continue
		if m.surface_get_primitive_type(0)!=Mesh.PRIMITIVE_TRIANGLES:
			continue
		if (m.surface_get_format(0) & ((1<<Mesh.ARRAY_MAX)-1))!=INPUTS or m.surface_get_format(0) & Mesh.ARRAY_FLAG_USE_8_BONE_WEIGHTS:
			continue
		var paint := g.get_active_material(0)
		if not paint or not paint is ShaderMaterial:
			continue
		binding = g.skin
		if not grouped.has(paint): grouped[paint] = []
		grouped[paint].append(g)
	for paint in grouped.keys():
		if grouped[paint].size()<2: grouped.erase(paint)
	return grouped

static func signature(groups:Dictionary) -> PackedStringArray:
	var keys := PackedStringArray()
	for paint in groups:
		for g in groups[paint]:
			keys.append("%s|%s|%d|%d" % [paint.resource_name, g.name,
				g.mesh.surface_get_array_len(0),g.mesh.surface_get_array_index_len(0)])
	return keys

static func apply(hero) -> bool:
	if not ResourceLoader.exists(PATH): return false
	var mesh := load(PATH) as ArrayMesh
	var groups := collect(hero)
	if not mesh or groups.is_empty() or groups.size()!=mesh.get_surface_count() or signature(groups)!=mesh.get_meta("layout",null):
		return false
	var i := 0
	for paint in groups:
		if mesh.surface_get_name(i)!=paint.resource_name: return false
		i+=1
	var anchor: MeshInstance3D = groups.values()[0][0]
	# Keep the original Skin reference and each instance's own shader materials.
	anchor.mesh=mesh
	i=0
	for paint in groups:
		anchor.set_surface_override_material(i,paint)
		for part in groups[paint]:
			if part!=anchor: part.free()
		i+=1
	return true
