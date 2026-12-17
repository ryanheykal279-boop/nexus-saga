extends "res://lod.gd"
## V0.2 reuses V0.1 selection, hysteresis, material assignment and pose guard.
var _width: float
var _delay: int
var _pending_since := -1
var _auto_request := false
var _now := 0

func setup(actor: MeshInstance3D, provider: Callable, settings: ConfigFile) -> bool:
    if settings == null:
        return false
    var width: Variant = settings.get_value("lod", "width_m", false)
    var delay: Variant = settings.get_value("lod", "downshift_ms", false)
    if typeof(width) not in [TYPE_INT, TYPE_FLOAT] or not is_finite(float(width)) or width <= 0:
        return false
    if typeof(delay) != TYPE_INT or delay < 0 or not super.setup(actor, provider, settings):
        return false
    _width = width
    _delay = delay
    return true

func automatic(camera: Camera3D) -> bool:
    if not is_instance_valid(_actor) or not is_instance_valid(camera):
        return false
    if not camera.is_inside_tree() or not _actor.is_inside_tree() or camera.get_viewport() != _actor.get_viewport():
        return false
    var foot := _actor.global_position
    var head := _actor.to_global(Vector3.UP * _height)
    if camera.is_position_behind(foot) or camera.is_position_behind(head):
        _pending_since = -1
        return false
    var center := (foot + head) * 0.5
    var basis := _actor.global_basis
    var span := camera.get_camera_transform().basis.x * _width * maxf(basis.x.length(),basis.z.length())
    var height_px := camera.unproject_position(head).distance_to(camera.unproject_position(foot))
    var width_px := camera.unproject_position(center).distance_to(camera.unproject_position(center + span))
    return by_pixels(maxf(height_px, width_px))

func by_pixels(px: Variant) -> bool:
    return sample(px, Time.get_ticks_msec())

# Explicit monotonic clock for deterministic tests.
func sample(px: Variant, now_ms: int) -> bool:
    if now_ms < _now:
        return false
    _now = now_ms
    _auto_request = true
    var ok := super.by_pixels(px)
    _auto_request = false
    if not ok:
        _pending_since = -1
    return ok

func _select(level: int) -> bool:
    if not is_instance_valid(_actor):
        return false
    # Delay only sustained gameplay demotion. Never delay zoom-in or preview exit.
    if _auto_request and level < current and current != Tier.SHOWCASE:
        if _pending_since < 0:
            _pending_since = _now
        if _now - _pending_since < _delay:
            return true
    _pending_since = -1
    return super._select(level)
