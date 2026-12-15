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
    lab.free()
    print("PASS Hana GLB")
    quit(0)
