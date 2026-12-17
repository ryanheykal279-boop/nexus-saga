extends "res://shared_cache.gd"

# Invalidate a lost shared entry. Never alter pairs already held by actors.
func invalidate(outfit: String, level: int) -> void:
    if outfit in VARIANTS and level >= 0 and level < LEVELS.size():
        _assets.erase(outfit + "_" + LEVELS[level])

func fetch(level: int, outfit: String) -> Array:
    var pair := super.fetch(level, outfit)
    if pair.is_empty():
        return []
    if not _valid(pair, outfit):
        invalidate(outfit, level)
        _retry_at[outfit + "_" + LEVELS[level]] = Time.get_ticks_msec() + _retry_ms
        return []
    return pair

func _valid(pair: Array, outfit: String) -> bool:
    var mesh: Mesh = pair[0]
    var mat := pair[1] as ShaderMaterial
    if not mesh or mesh.get_surface_count() != 1 or mesh.surface_get_array_index_len(0) <= 0:
        return false
    if not mat or not mat.shader or mat.get_shader_parameter("combat") != float(outfit == "masked"):
        return false
    for key in ["palette", "face", "cloth"]:
        var tex := mat.get_shader_parameter(key) as Texture2D
        if not tex or tex.get_width() <= 0 or tex.get_height() <= 0:
            return false
    return true

func actor_pair(level: int, outfit: String) -> Array:
    var pair := fetch(level, outfit)
    if pair.is_empty():
        return []
    # Own the uniforms per actor, keep mesh, shader and textures shared.
    return [pair[0], pair[1].duplicate(false)]
