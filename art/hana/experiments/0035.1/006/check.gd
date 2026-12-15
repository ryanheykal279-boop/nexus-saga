extends "res://demo.gd"
const Bank = preload("res://safe_cache.gd")
const Guard = preload("res://safe_lod.gd")
const RETRY_MS := 30

func move_copy(id: String, hide: bool) -> void:
    assert(FileAccess.file_exists("res://test-copy"))
    var path := ProjectSettings.globalize_path("res://models/" + id + ".glb")
    var parked := path + ".absent"
    var result := DirAccess.rename_absolute(path, parked) if hide else DirAccess.rename_absolute(parked, path)
    assert(result == OK)

func _ready() -> void:
    set_process(false)
    add_child(camera)
    face_map = image_map("res://face.png")
    cloth_map = image_map("res://cloth.png")
    assert(config.load("res://lod.cfg") == OK)
    var bank := Bank.new(read_pair, RETRY_MS)
    for outfit in Bank.VARIANTS:
        assert(await exercise(bank, outfit))
    print("PASS 006 both variants, gameplay only")
    get_tree().quit(0)

func exercise(bank: Bank, outfit: String) -> bool:
    var unit := MeshInstance3D.new()
    var peer := MeshInstance3D.new()
    var a := Guard.new()
    var b := Guard.new()
    var low := outfit + "_low"
    var mid := outfit + "_medium"
    var high := outfit + "_high"
    move_copy(low, true)
    assert(not a.admit(self, unit, outfit, bank, config))
    assert(not unit.is_inside_tree() and a.last_error.contains("Low fallback"))
    move_copy(low, false)
    move_copy(mid, true)
    await wait_retry()
    assert(not a.admit(self, unit, outfit, bank, config))
    assert(not unit.is_inside_tree() and a.last_error.contains("medium"))
    move_copy(mid, false)
    await wait_retry()
    assert(a.admit(self, unit, outfit, bank, config))
    assert(b.admit(self, peer, outfit, bank, config))
    assert(unit.is_inside_tree() and unit.mesh != null and a.last_error.is_empty())
    print("PASS ",outfit," missing Low and Medium blocked, restored admission")
    var pinned := unit.mesh
    var own := unit.material_override as ShaderMaterial
    var template := bank.fetch(0,outfit)[1] as ShaderMaterial
    assert(unit.mesh == peer.mesh and own != peer.material_override and own != template)
    var original: Variant = template.get_shader_parameter("combat")
    own.set_shader_parameter("combat",1.0-original)
    assert(own.get_shader_parameter("combat") != original)
    assert(peer.material_override.get_shader_parameter("combat") == original)
    assert(template.get_shader_parameter("combat") == original)
    own.set_shader_parameter("combat",original)
    print("PASS ",outfit," shared mesh, isolated actor and cache uniforms")
    assert(a.manual(1) and unit.mesh != pinned)
    # Lose the shared High entry before its first use. Low must work offline.
    bank.invalidate(outfit,2)
    bank.invalidate(outfit,0)
    move_copy(low,true)
    move_copy(high,true)
    var start := bank.attempts
    assert(not a.by_pixels(350))
    assert(a.current == 0 and unit.mesh == pinned and unit.material_override == own)
    assert(not a.manual(2) and bank.attempts == start+1)
    assert(peer.mesh == pinned and a.last_error.contains("pinned Low"))
    move_copy(high,false)
    move_copy(low,false)
    await wait_retry()
    assert(a.by_pixels(350) and a.current == 2 and unit.mesh == bank.fetch(2,outfit)[0])
    assert(a.last_error.is_empty() and unit.mesh != pinned and peer.mesh == pinned)
    print("PASS ",outfit," High failure, offline Low, retry suppression and High recovery")
    return true

func wait_retry() -> void:
    var until := Time.get_ticks_msec() + RETRY_MS + 2
    while Time.get_ticks_msec() < until:
        await get_tree().process_frame
