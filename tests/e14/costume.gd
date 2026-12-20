extends SceneTree
## Build explicitly with -- --build. Normal runs only inspect the shipped derivative.
const Batch = preload("res://e14/render/costume.gd")
const Model = preload("res://prototype/marisa/MarisaHero_E08.tscn")
const Source = "res://prototype/marisa/MARISA_001_E07_godot_v001.glb"
var failures := 0

func check(value:bool, label:String) -> void:
	if not value: failures+=1
	print("PASS " if value else "FAIL ",label)

func _initialize() -> void:
	run.call_deferred()

func joined(group:Array) -> Array:
	var merged: Array = []
	var offset:=0
	for g in group:
		var data:Array=g.mesh.surface_get_arrays(0)
		var idx:PackedInt32Array=data[Mesh.ARRAY_INDEX]
		for j in idx.size(): idx[j]+=offset
		data[Mesh.ARRAY_INDEX]=idx
		offset+=data[Mesh.ARRAY_VERTEX].size()
		if merged.is_empty():
			merged=data
		else:
			for slot in Mesh.ARRAY_MAX:
				if data[slot]!=null: merged[slot].append_array(data[slot])
	return merged

func create(groups:Dictionary) -> void:
	var out:=ArrayMesh.new()
	for paint in groups:
		out.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,joined(groups[paint]))
		out.surface_set_name(out.get_surface_count()-1,paint.resource_name)
	out.set_meta("layout",Batch.signature(groups))
	out.set_meta("source",FileAccess.get_sha256(Source))
	check(ResourceSaver.save(out,Batch.PATH,ResourceSaver.FLAG_COMPRESS)==OK,"Derivative saved")

func inventory(hero) -> Array:
	var shapes:={}
	var stats:=Vector3i.ZERO
	for g:MeshInstance3D in hero.actor.find_children("*","MeshInstance3D",true,false):
		for i in g.mesh.get_surface_count():
			stats+=Vector3i(1,g.mesh.surface_get_array_len(i),g.mesh.surface_get_array_index_len(i))
		for i in g.get_blend_shape_count():
			shapes[str(g.name)+"/"+str(g.mesh.get_blend_shape_name(i))]=g.mesh.get_instance_id()
	return [stats,shapes]

func run() -> void:
	var hero=Model.instantiate()
	root.add_child(hero)
	var groups:=Batch.collect(hero)
	if groups.is_empty():
		push_error("No compatible groups")
		quit(1)
		return
	var before:=inventory(hero)
	var skeleton:Skeleton3D=hero.skeleton
	if "--build" in OS.get_cmdline_user_args(): create(groups)
	var mesh:=load(Batch.PATH) as ArrayMesh
	if not mesh: quit(1); return
	check(mesh.get_meta("source")==FileAccess.get_sha256(Source),"Original GLB matches build input")
	var i:=0
	var worst_normal:=0.0
	var worst_tangent:=0.0
	var worst_weight:=0.0
	var compatible:=true
	for paint in groups:
		var src:=joined(groups[paint])
		var dst:=mesh.surface_get_arrays(i)
		print(paint.resource_name," parts=",groups[paint].size()," vertices=",dst[0].size())
		for slot in [Mesh.ARRAY_VERTEX,Mesh.ARRAY_TEX_UV,Mesh.ARRAY_TEX_UV2,Mesh.ARRAY_BONES,Mesh.ARRAY_INDEX]:
			compatible=compatible and src[slot]==dst[slot]
		for j in src[1].size(): worst_normal=maxf(worst_normal,src[1][j].distance_to(dst[1][j]))
		for j in src[2].size(): worst_tangent=maxf(worst_tangent,absf(src[2][j]-dst[2][j]))
		for j in src[11].size(): worst_weight=maxf(worst_weight,absf(src[11][j]-dst[11][j]))
		i+=1
	print("max delta normal=",worst_normal," tangent=",worst_tangent," weight=",worst_weight)
	check(compatible,"All positions, UV0/UV1, bone indices and rebased triangle indices identical")
	check(worst_weight==0 and worst_normal<0.0002 and worst_tangent<0.0002,"Exact weights and bounded normal/tangent packing")
	var anchor:MeshInstance3D=groups.values()[0][0]
	var binding:=anchor.skin
	check(Batch.apply(hero),"Applied only on live instance")
	var after:=inventory(hero)
	print("surfaces, vertices, indices ",before[0]," -> ",after[0]," shapes=",after[1].size())
	check(after[0].x<before[0].x and after[0].y==before[0].y and after[0].z==before[0].z,"Surface reduction without geometry loss")
	check(after[1]==before[1] and not before[1].is_empty(),"Original morph meshes and names")
	check(hero.skeleton==skeleton and anchor.skin==binding and anchor.get_node(anchor.skeleton)==skeleton,"Original rig and Skin")
	var paint_ok:=true
	for j in groups.size(): paint_ok=paint_ok and anchor.get_active_material(j)==groups.keys()[j]
	check(paint_ok,"Exact per-instance material objects")
	var valid:=true
	for clip in hero.player.get_animation_list():
		hero.player.play(clip)
		hero.player.seek(hero.player.current_animation_length*0.5,true)
		hero.player.advance(0)
		for b in skeleton.get_bone_count():
			valid=valid and skeleton.get_bone_global_pose(b).is_finite()
	check(valid,"All seven animation midpoints have finite bone poses")
	hero.free()
	print("COSTUME failures=",failures)
	quit(int(failures>0))
