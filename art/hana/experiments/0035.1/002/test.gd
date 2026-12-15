extends SceneTree

func _initialize() -> void:
    quit(1) # An interrupted assertion must not count as a pass.
    var lab := preload("res://lab.gd").new()
    lab.face_map = lab.image_map("res://face.png")
    lab.cloth_map = lab.image_map("res://cloth.png")
    var counts := {"mechanic_low": 9714, "mechanic_showcase": 78113}
    for id in counts:
        lab.load_model(id)
        var mesh: Mesh = lab.meshes[id]
        assert(mesh.surface_get_array_index_len(0) == counts[id] * 3)
        assert(mesh.get_blend_shape_count() == (0 if id == "mechanic_low" else 5))
        for flag in [Mesh.ARRAY_FORMAT_NORMAL, Mesh.ARRAY_FORMAT_TEX_UV, Mesh.ARRAY_FORMAT_TEX_UV2]:
            assert(mesh.surface_get_format(0) & flag)
    assert(test_controller(lab.meshes))
    lab.camera.free()
    lab.free()
    print("PASS Hana GLB")
    quit(0)

const Controller = preload("res://expression_controller.gd")

func read_pose(actor: MeshInstance3D) -> Array[float]:
    var values: Array[float] = []
    for key in Controller.CHANNELS:
        values.append(actor.get_blend_shape_value(actor.find_blend_shape_by_name(key)))
    return values

func test_controller(meshes: Dictionary) -> bool:
    var actor := MeshInstance3D.new()
    actor.mesh = meshes.mechanic_low
    assert(not Controller.apply(actor, {"Blink": 1}))
    actor.mesh = meshes.mechanic_showcase
    var cases := [
        [{"Focused": 0.25, "Determined": 0.25, "Calm": 0.125, "Blink": 0.375, "Mouth": 1}, [0.25,0.25,0.125,0.375,1]],
        [{"Calm": 0.3}, [0,0,0.3,0,0]],
        [{"Focused": 2, "Determined": 1, "Blink": -1, "Mouth": 2}, [2.0/3,1.0/3,0,0,1]],
        [{"Focused": 1e308, "Blink": 1e308, "Mouth": -2}, [0.5,0,0,0.5,0]],
        [{}, [0,0,0,0,0]],
        [{"Blink": 1}, [0,0,0,1,0]]
    ]
    for item in cases:
        assert(Controller.apply(actor, item[0]))
        var actual := read_pose(actor)
        for i in range(5):
            assert(is_equal_approx(actual[i], item[1][i]))
        assert(actual[0]+actual[1]+actual[2]+actual[3] <= 1.0)
    var last := read_pose(actor)
    for invalid in [{"Blink": NAN}, {"Mouth": INF}, {"Calm": "1"}, {"Calm": null},
            {"Focused": true}, {"Unknown": 1}, {1: 1}, {"Blink": 0, "Mouth": -INF}]:
        assert(not Controller.apply(actor, invalid))
        assert(read_pose(actor) == last)
    actor.free()
    print("PASS expression controller")
    return true
