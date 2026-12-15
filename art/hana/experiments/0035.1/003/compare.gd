extends "res://lab.gd"

func _ready() -> void:
    add_child(camera)
    camera.projection = Camera3D.PROJECTION_ORTHOGONAL
    camera.current = true
    face_map = image_map("res://face.png")
    cloth_map = image_map("res://cloth.png")
    var actor := MeshInstance3D.new()
    add_child(actor)
    var folder := OS.get_cmdline_user_args()[0]
    for id in ["showcase_old", "showcase_002", "low_old", "low_002", "low_003"]:
        load_model(id)
        actor.mesh = meshes[id]
        actor.material_override = materials[id]
        materials[id].set_shader_parameter("key_dir",key)
        for shot in ["body", "face", "ear", "bun"]:
            var target := Vector3(0,1.514,0)
            var yaw := 0.0
            camera.size = .44
            if shot == "body":
                camera.size = 1.9
                target.y = .84
            elif shot == "ear":
                yaw = 85
            elif shot == "bun":
                yaw = -145
            camera.position = target + Vector3(0,0,8).rotated(Vector3.UP,deg_to_rad(yaw))
            camera.look_at(target)
            await RenderingServer.frame_post_draw
            var img := get_viewport().get_texture().get_image()
            if img.save_png(folder+"/"+shot+"_"+id+".png") != OK:
                get_tree().quit(1)
                return
    get_tree().quit()
