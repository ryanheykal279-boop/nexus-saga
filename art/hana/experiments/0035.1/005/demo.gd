extends "res://lab.gd"
const LOD = preload("res://lod_v02.gd")
const Cache = preload("res://shared_cache.gd")
const Face = preload("res://expression_controller.gd")
var controls := []
var config := ConfigFile.new()
var cache: Cache

func read_pair(id: String) -> Array:
    var path := "res://models/" + id + ".glb"
    if not FileAccess.file_exists(path):
        return []
    var doc := GLTFDocument.new()
    var state := GLTFState.new()
    if doc.append_from_file(path,state) != OK:
        return []
    var model := doc.generate_scene(state)
    if not model:
        return []
    var instance := model as MeshInstance3D
    if not instance:
        instance = model.find_child("*",true,false) as MeshInstance3D
    var mesh: Mesh = instance.mesh if instance else null
    model.free()
    if not mesh or mesh.get_surface_count()!=1:
        return []
    var base := mesh.surface_get_material(0) as StandardMaterial3D
    if not base or not base.albedo_texture:
        return []
    var mat := ShaderMaterial.new()
    mat.shader = SHADER
    mat.set_shader_parameter("palette", base.albedo_texture)
    mat.set_shader_parameter("face", face_map)
    mat.set_shader_parameter("cloth", cloth_map)
    mat.set_shader_parameter("key_dir", key)
    mat.set_shader_parameter("combat", float(id.begins_with("masked_")))
    return [mesh,mat]

func _ready() -> void:
    set_process(false)
    add_child(camera)
    camera.projection = Camera3D.PROJECTION_ORTHOGONAL
    camera.current = true
    camera.position = Vector3(0,.85,8)
    camera.size = 6
    face_map = image_map("res://face.png")
    cloth_map = image_map("res://cloth.png")
    if config.load("res://lod.cfg") != OK:
        get_tree().quit(1)
        return
    cache = Cache.new(read_pair,config.get_value("lod","retry_ms"))
    var start := OS.get_static_memory_usage()
    for outfit in Cache.VARIANTS:
        if not cache.warm_gameplay(outfit):
            push_warning("Incomplete warmup " + outfit)
        print("Warm ",outfit," cumulative static bytes delta=",OS.get_static_memory_usage()-start)
    for i in 4:
        var unit := MeshInstance3D.new()
        add_child(unit)
        unit.position.x = (i-1.5)*1.2
        actors.append(unit)
        var control := LOD.new()
        if not control.setup(unit,cache.fetch.bind(Cache.VARIANTS[i%2]),config):
            get_tree().quit(1)
            return
        controls.append(control)
    var args := OS.get_cmdline_user_args()
    if "--verify" in args:
        get_tree().quit(0 if verify() else 1)
    elif "--shots" in args:
        await shots(args[-1])
    else:
        set_process(true)

func _process(_delta: float) -> void:
    for control in controls:
        control.automatic(camera)

func _unhandled_key_input(event: InputEvent) -> void:
    if event.is_pressed() and event.keycode in [KEY_UP, KEY_DOWN]:
        camera.size = clampf(camera.size * (0.8 if event.keycode == KEY_UP else 1.25), 2, 25)

func verify() -> bool:
    get_tree().root.content_scale_size = Vector2i(960,640)
    get_tree().root.content_scale_mode = Window.CONTENT_SCALE_MODE_VIEWPORT
    assert(cache.attempts == 6)
    for level in [0,1,2,0]:
        for i in 4:
            var transform_before := actors[i].global_transform
            assert(controls[i].manual(level))
            assert(actors[i].global_transform == transform_before)
            assert(actors[i].material_override.get_shader_parameter("combat") == float(i%2))
            assert(actors[i].mesh == actors[i%2].mesh)
            assert(actors[i].material_override == actors[i%2].material_override)
        assert(actors[0].mesh != actors[1].mesh)
        assert(actors[0].material_override != actors[1].material_override)
    assert(cache.warm_gameplay("masked") and cache.attempts == 6)
    print("PASS 4 actors, 2 variants, 6 gameplay loads, shared resources, no Showcase")
    camera.position = Vector3(0,8,0)
    camera.rotation.x = -PI/2
    camera.size = 3
    for control in controls:
        assert(control.automatic(camera) and control.current == 1)
    camera.rotation.x = deg_to_rad(-89)
    camera.size = 1.8
    for control in controls:
        assert(control.automatic(camera) and control.current == 2)
        var t := Time.get_ticks_msec()
        for pair in [[0,50,2],[60,260,2],[90,50,2],[209,50,2],[210,50,0],[211,260,2]]:
            assert(control.sample(pair[1],t+pair[0]) and control.current == pair[2])
    assert(cache.attempts == 6)
    print("PASS 90/89 degree camera, cancelled dip, 119/120ms boundary, immediate promotion")
    # Failure injection in a separate cache. The original actor must keep its pair.
    var bad := Cache.new(func(id): return read_pair("missing") if id.ends_with("high") else cache.fetch(0,"masked"))
    var guard := LOD.new()
    var probe := MeshInstance3D.new()
    assert(guard.setup(probe,bad.fetch.bind("masked"),config) and guard.manual(0))
    var old := probe.mesh
    var material := probe.material_override
    assert(not guard.manual(2) and not guard.manual(2))
    assert(bad.attempts==2 and guard.current==0 and probe.mesh==old and probe.material_override==material)
    probe.free()
    print("PASS missing GLB, retained pair, repeat request suppressed")
    for i in 2:
        assert(controls[i].showcase())
        assert(controls[i].apply_pose(Face.apply,{"Blink":1}) == (i==0))
        assert(controls[i].manual(1))
    assert(cache.attempts==8)
    print("PASS 005 explicit previews only, pose guard, gameplay return")
    return true

func shots(folder: String) -> void:
    set_process(false)
    camera.size = 2.1
    actors[0].visible = false
    actors[3].visible = false
    for level in range(3):
        for i in [1,2]:
            if not controls[i].manual(level):
                get_tree().quit(1)
                return
        await RenderingServer.frame_post_draw
        var img := get_viewport().get_texture().get_image()
        if img.save_png(folder+"/"+Cache.LEVELS[level]+".png") != OK:
            get_tree().quit(1)
            return
    get_tree().quit()
