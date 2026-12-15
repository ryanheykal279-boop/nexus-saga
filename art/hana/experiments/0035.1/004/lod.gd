extends RefCounted
## NEXUS Automatic LOD Controller v0.1. One instance per actor.
## The provider returns [Mesh, Material] for a tier and may share them across actors.
enum Tier { LOW, MEDIUM, HIGH, SHOWCASE }

var _actor: MeshInstance3D
var _provider: Callable
var _cache := {}
var _height: float
var _medium: float
var _high: float
var _band: float
var current := -1
var switches := 0

func setup(actor: MeshInstance3D, provider: Callable, settings: ConfigFile) -> bool:
    if is_instance_valid(_actor) or not is_instance_valid(actor) or not provider.is_valid() or settings == null:
        return false
    var values: Array[float] = []
    for key in ["height_m", "medium_px", "high_px", "margin_px"]:
        var v: Variant = settings.get_value("lod", key, false)
        if typeof(v) not in [TYPE_INT, TYPE_FLOAT] or not is_finite(float(v)) or v <= 0:
            return false
        values.append(v)
    if values[1] <= values[3] or values[1] + 2 * values[3] >= values[2]:
        return false
    _height = values[0]
    _medium = values[1]
    _high = values[2]
    _band = values[3]
    _actor = actor
    _provider = provider
    return true

func _select(level: int) -> bool:
    if not is_instance_valid(_actor):
        return false
    if level == current:
        return true
    if not _cache.has(level):
        if not _provider.is_valid():
            return false
        var pair: Variant = _provider.call(level)
        if not pair is Array or pair.size() != 2 or not pair[0] is Mesh or not pair[1] is Material:
            return false
        _cache[level] = pair
    var selected: Array = _cache[level]
    _actor.mesh = selected[0]
    _actor.material_override = selected[1]
    current = level
    switches += 1
    return true

func manual(level: Variant) -> bool:
    if typeof(level) != TYPE_INT or level < Tier.LOW or level > Tier.HIGH:
        return false
    return _select(level)

func showcase() -> bool:
    return _select(Tier.SHOWCASE)

func by_pixels(px: Variant) -> bool:
    if typeof(px) not in [TYPE_INT, TYPE_FLOAT] or not is_finite(float(px)) or px < 0:
        return false
    # Initial selection uses nominal thresholds. Subsequent transitions
    # require crossing the far edge of each band, including direct jumps.
    var medium := _medium
    var high := _high
    if current >= Tier.LOW and current <= Tier.HIGH:
        medium += _band if current == Tier.LOW else -_band
        high += -_band if current == Tier.HIGH else _band
    return _select(Tier.HIGH if px >= high else (Tier.MEDIUM if px >= medium else Tier.LOW))

func automatic(camera: Camera3D) -> bool:
    if not is_instance_valid(_actor) or not is_instance_valid(camera):
        return false
    if not camera.is_inside_tree() or not _actor.is_inside_tree() or camera.get_viewport() != _actor.get_viewport():
        return false
    # Stable reference segment independent of the current mesh's AABB.
    var foot := _actor.global_position
    var head := _actor.to_global(Vector3.UP * _height)
    if camera.is_position_behind(foot) or camera.is_position_behind(head):
        return false
    return by_pixels(camera.unproject_position(foot).distance_to(camera.unproject_position(head)))

func apply_pose(controller: Callable, pose: Dictionary) -> bool:
    if current != Tier.SHOWCASE or not is_instance_valid(_actor) or not controller.is_valid():
        return false
    if _actor.mesh == null or _actor.mesh.get_blend_shape_count() == 0:
        return false
    return controller.call(_actor, pose)
