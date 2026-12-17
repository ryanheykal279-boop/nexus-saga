extends RefCounted
## Keep the original 003.5.1-006 admission checks, maps, raw GLBs and shader.
## The source lab is a separate Godot project behind art/.gdignore.
const Bank := preload("res://safe_cache.gd")
const Admission := preload("res://roster/hana/safe_lod.gd")
const SHADER := preload("res://roster/hana/hana.gdshader")
const LAB := "res://art/hana/experiments/0035/mobile/"
const OUTFIT := "masked"
var bank: Bank
var control := Admission.new()
var actor := MeshInstance3D.new()
var maps := {}

func _init() -> void:
	for key in ["face", "cloth"]:
		var image := Image.load_from_file(LAB + key + ".png")
		maps[key] = ImageTexture.create_from_image(image)

func read_pair(id: String) -> Array:
	var doc := GLTFDocument.new()
	var state := GLTFState.new()
	if doc.append_from_file(LAB + "models/" + id + ".glb", state) != OK:
		return []
	var model := doc.generate_scene(state)
	if not model:
		return []
	var part := model as MeshInstance3D
	if not part:
		part = model.find_child("*", true, false) as MeshInstance3D
	var mesh: Mesh = part.mesh if part else null
	model.free()
	if not mesh or mesh.get_surface_count() != 1:
		return []
	var base := mesh.surface_get_material(0) as StandardMaterial3D
	if not base or not base.albedo_texture:
		return []
	var mat := ShaderMaterial.new()
	mat.shader = SHADER
	mat.set_shader_parameter("palette", base.albedo_texture)
	mat.set_shader_parameter("face", maps.face)
	mat.set_shader_parameter("cloth", maps.cloth)
	mat.set_shader_parameter("key_dir", Vector3(-0.43, 0.62, 0.68))
	mat.set_shader_parameter("combat", float(id.begins_with("masked_")))
	return [mesh, mat]

func attach(parent: Node) -> bool:
	var cfg := ConfigFile.new()
	if cfg.load("res://roster/hana/lod.cfg") != OK:
		return false
	bank = Bank.new(read_pair, cfg.get_value("lod", "retry_ms"))
	actor.name = "Hana"
	if not control.admit(parent, actor, OUTFIT, bank, cfg):
		actor.free()
		push_error(control.last_error)
		return false
	return true
