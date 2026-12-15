extends Node3D
# Independent, static scene. No game project resources.
const TIERS = ["showcase", "high", "medium", "low"]
const HEROES = ["mechanic", "masked"]
const COUNTS = [1, 5, 10]
const SHADER = preload("res://hana.gdshader")
var camera := Camera3D.new()
var meshes := {}
var materials := {}
var actors: Array[MeshInstance3D] = []
var face_map: ImageTexture
var cloth_map: ImageTexture
var tier := 1
var hero := 0
var crowd := 0
var view := 0
var key := Vector3(-.43, .62, .68)

func image_map(path: String) -> ImageTexture:
    var image := Image.load_from_file(path)
    assert(image != null)
    return ImageTexture.create_from_image(image)

func load_model(id: String) -> void:
    if meshes.has(id):
        return
    var gltf := GLTFDocument.new()
    var state := GLTFState.new()
    var err := gltf.append_from_file("res://models/" + id + ".glb", state)
    if err != OK:
        push_error("Failed to open " + id)
        get_tree().quit(1)
        return
    var model := gltf.generate_scene(state)
    var instance := model as MeshInstance3D
    if not instance:
        instance = model.find_child("*",true,false) as MeshInstance3D
    assert(instance != null)
    var mesh := instance.mesh
    assert(mesh.get_surface_count() == 1)
    var base := mesh.surface_get_material(0) as StandardMaterial3D
    assert(base != null and base.albedo_texture != null)
    var mat := ShaderMaterial.new()
    mat.shader = SHADER
    mat.set_shader_parameter("palette", base.albedo_texture)
    mat.set_shader_parameter("cloth", cloth_map)
    mat.set_shader_parameter("face", face_map)
    mat.set_shader_parameter("combat", 1.0 if id.begins_with("masked") else 0.0)
    meshes[id] = mesh
    materials[id] = mat
    print("MODEL ",id," tris=",mesh.surface_get_array_index_len(0)/3," keys=",mesh.get_blend_shape_count())
    model.free()

func place() -> void:
    var id: String = HEROES[hero] + "_" + TIERS[tier]
    load_model(id)
    var count: int = COUNTS[crowd]
    var yaw := deg_to_rad(35.0 if view==2 or count>1 else 0.0)
    for i in range(actors.size()):
        var actor := actors[i]
        actor.visible = i < count
        if actor.visible:
            actor.mesh = meshes[id]
            actor.material_override = materials[id]
            actor.position = Vector3.ZERO
            if count > 1:
                actor.position.x = (i%5 - 2)*1.26
                actor.position.z = (floori(i/5.0) - (.5 if count==10 else 0.))*2.2
                actor.position = actor.position.rotated(Vector3.UP,yaw)
    materials[id].set_shader_parameter("key_dir",key)
    var angle := deg_to_rad(48.0 if view==2 or count>1 else 0.0)
    var focus := Vector3(0,1.514 if view==1 and count==1 else .84,0)
    camera.size = (5.2 if count==10 else 4.6) if count>1 else [1.9,.44,2.28][view]
    camera.position = focus + Vector3(0,sin(angle),cos(angle)).rotated(Vector3.UP,yaw)*8
    camera.look_at(focus)
    DisplayServer.window_set_title("Hana | %s × %d | Tab  1-4  C  V  L" % [id,count])

func _ready() -> void:
    add_child(camera)
    camera.projection = Camera3D.PROJECTION_ORTHOGONAL
    camera.current = true
    face_map = image_map("res://face.png")
    cloth_map = image_map("res://cloth.png")
    for i in 10:
        var actor := MeshInstance3D.new()
        add_child(actor)
        actors.append(actor)
    place()
    if "--bench" in OS.get_cmdline_user_args():
        await bench(OS.get_cmdline_user_args()[-1])
        get_tree().quit()
        return
    if "--proof" in OS.get_cmdline_user_args():
        await proofs(OS.get_cmdline_user_args()[-1])
        get_tree().quit()
        return
    if "--check" in OS.get_cmdline_user_args():
        for h in 2:
            hero=h
            for t in 4:
                tier=t
                place()
                await RenderingServer.frame_post_draw
                await RenderingServer.frame_post_draw
        print("CHECK_OK")
        get_tree().quit()

func _unhandled_key_input(event: InputEvent) -> void:
    if not event.is_pressed() or event.is_echo(): return
    match event.keycode:
        KEY_TAB: hero = 1-hero
        KEY_1, KEY_2, KEY_3, KEY_4: tier = event.keycode-KEY_1
        KEY_C: crowd = (crowd+1)%3
        KEY_V: view = (view+1)%3
        KEY_L: key.x = -key.x
        _: return
    place()

func capture(path: String) -> void:
    place()
    for i in 3: await RenderingServer.frame_post_draw
    var err := get_viewport().get_texture().get_image().save_png(path)
    assert(err==OK)

func proofs(folder: String) -> void:
    for h in 2:
        hero=h
        tier=0
        view=1
        key=Vector3(-.43,.62,.68)
        await capture(folder+"/"+HEROES[h]+"-face.png")
        key=Vector3(.76,.62,.24)
        await capture(folder+"/"+HEROES[h]+"-side.png")
        key=Vector3(-.43,.62,.68)
        tier=1
        view=0
        await capture(folder+"/"+HEROES[h]+"-body.png")
        view=2
        for t in 4:
            tier=t
            await capture(folder+"/"+HEROES[h]+"-"+TIERS[t]+".png")
        crowd=1
        tier=2
        await capture(folder+"/"+HEROES[h]+"-five.png")
        crowd=2
        tier=3
        await capture(folder+"/"+HEROES[h]+"-ten.png")
        crowd=0

func bench(path: String) -> void:
    var file := FileAccess.open(path,FileAccess.WRITE)
    assert(file != null)
    file.store_line("model,count,samples,frame_ms,fps,p95_ms,draw_calls,draw_primitives,objects,mesh_triangles,static_bytes,texture_bytes,video_bytes")
    view=2
    for h in 2:
        hero=h
        for t in 4:
            tier=t
            for c in 3:
                crowd=c
                place()
                for i in 8: await RenderingServer.frame_post_draw
                var times: Array[float]=[]
                var last:=Time.get_ticks_usec()
                for i in 30:
                    await RenderingServer.frame_post_draw
                    var tick:=Time.get_ticks_usec()
                    times.append((tick-last)*.001)
                    last=tick
                times.sort()
                var mean:float=times.reduce(func(a,b):return a+b,0.)/times.size()
                var mesh:=actors[0].mesh
                var row: Array = [HEROES[h]+"_"+TIERS[t],COUNTS[c],times.size(),mean,1000./mean,times[28],
                    RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME),
                    RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME),
                    RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_OBJECTS_IN_FRAME),
                    mesh.surface_get_array_index_len(0)/3*COUNTS[c],OS.get_static_memory_usage(),
                    RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TEXTURE_MEM_USED),
                    RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_VIDEO_MEM_USED)]
                file.store_csv_line(PackedStringArray(row))
                file.flush()
                print("BENCH ",row)
    file.close()
