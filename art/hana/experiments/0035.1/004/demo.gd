extends "res://lab.gd"

const LOD = preload("res://lod.gd")
const Face = preload("res://expression_controller.gd")
const IDS = ["mechanic_low", "mechanic_medium", "mechanic_high", "mechanic_showcase"]
var control := LOD.new()
var actor := MeshInstance3D.new()
var requests := 0
var pose_calls := 0
var auto_mode := true

func provide(level: int) -> Array:
    requests += 1
    var id: String = IDS[level]
    load_model(id)
    if not meshes.has(id):
        return []
    materials[id].set_shader_parameter("key_dir", key)
    return [meshes[id], materials[id]]

func pose(target: MeshInstance3D, weights: Dictionary) -> bool:
    pose_calls += 1
    return Face.apply(target, weights)

func _ready() -> void:
    add_child(camera)
    add_child(actor)
    camera.projection = Camera3D.PROJECTION_ORTHOGONAL
    camera.current = true
    camera.position = Vector3(0, .85, 8)
    camera.size = 6
    face_map = image_map("res://face.png")
    cloth_map = image_map("res://cloth.png")
    var config := ConfigFile.new()
    if config.load("res://lod.cfg") != OK or not control.setup(actor, provide, config):
        push_error("LOD setup failed")
        get_tree().quit(1)
        return
    if "--verify" in OS.get_cmdline_user_args():
        auto_mode = false
        get_tree().quit(0 if verify(config) else 1)

func _process(_delta: float) -> void:
    if auto_mode:
        control.automatic(camera)

func _unhandled_key_input(event: InputEvent) -> void:
    if not event.is_pressed() or event.is_echo():
        return
    match event.keycode:
        KEY_A: auto_mode = true
        KEY_1, KEY_2, KEY_3:
            auto_mode = false
            control.manual(event.keycode - KEY_1)
        KEY_S:
            auto_mode = false
            control.showcase()
        KEY_UP: camera.size = maxf(1.9, camera.size / 1.25)
        KEY_DOWN: camera.size = minf(30, camera.size * 1.25)
        KEY_B: control.apply_pose(pose, {"Blink": 1.0})
        KEY_N: control.apply_pose(pose, {})

func verify(config: ConfigFile) -> bool:
    get_tree().root.content_scale_size = Vector2i(960,640)
    get_tree().root.content_scale_mode = Window.CONTENT_SCALE_MODE_VIEWPORT
    print("Viewport ",camera.get_viewport().get_visible_rect().size)
    actor.position = Vector3(.15, 0, .1)
    actor.rotation.y = .45
    actor.scale = Vector3.ONE * 1.05
    var original := actor.global_transform
    # Nominal initial selection, rising/falling edges, jitter and jumps.
    for sample in [[100,1],[90,1],[88,1],[87.99,0],[100,0],[111.99,0],[112,1],
            [220,1],[231.99,1],[232,2],[210,2],[208,2],[207.99,1],[0,0],[9000,2],[0,0]]:
        assert(control.by_pixels(sample[0]) and control.current == sample[1])
    var count := control.switches
    for px in [100,99,101,103,97,111]:
        assert(control.by_pixels(px) and control.switches == count)
    assert(requests == 3 and not meshes.has(IDS[3]))
    print("PASS thresholds, jitter, jumps and gameplay isolation")
    for level in [0,1,2]:
        assert(control.manual(level) and control.current == level)
        assert(actor.mesh == meshes[IDS[level]] and actor.material_override == materials[IDS[level]])
        assert(actor.global_transform == original)
        assert(not control.apply_pose(pose, {"Blink":1}))
    assert(pose_calls == 0)
    assert(control.showcase() and actor.mesh == meshes[IDS[3]])
    assert(actor.material_override == materials[IDS[3]] and actor.global_transform == original)
    assert(control.apply_pose(pose, {"Blink":1}))
    assert(actor.get_blend_shape_value(actor.find_blend_shape_by_name("Blink")) == 1)
    assert(control.by_pixels(220) and control.current == 2)
    assert(not control.apply_pose(pose, {}) and pose_calls == 1)
    print("PASS manual modes, transform, material pairs and facial guard")
    for pair in [[20,0],[6,1],[2,2]]:
        camera.size = pair[0]
        assert(control.automatic(camera) and control.current == pair[1])
    camera.projection = Camera3D.PROJECTION_PERSPECTIVE
    camera.position.z = 30
    assert(control.automatic(camera) and control.current == 0)
    camera.position.z = 2
    assert(control.automatic(camera) and control.current == 2)
    count = control.switches
    for i in range(4):
        assert(control.automatic(camera))
    camera.position.z = -1
    assert(not control.automatic(camera) and not control.automatic(null))
    for bad in [-1, NAN, INF, -INF, null, true, "100"]:
        assert(not control.by_pixels(bad))
    for bad in [-1, 3, 4, 1.5, null, "high", false]:
        assert(not control.manual(bad))
    config.set_value("lod", "margin_px", 60)
    assert(not LOD.new().setup(actor, provide, config))
    assert(control.switches == count and actor.global_transform == original)
    assert(requests == 4 and actor.mesh == meshes[IDS[2]])
    print("PASS orthographic zoom, perspective distance, invalid inputs and cache")
    print("PASS 004 provider calls=",requests," switches=",count," pose calls=",pose_calls)
    return true
