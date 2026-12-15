extends RefCounted
## One per scene. Shared resources are immutable after publication.
const VARIANTS = ["mechanic", "masked"]
const LEVELS = ["low", "medium", "high", "showcase"]
var _assets := {}
var _retry_at := {}
var _loader: Callable
var _retry_ms: int
var attempts := 0

func _init(loader: Callable, retry_ms: int = 1000) -> void:
    _loader = loader
    _retry_ms = maxi(1, retry_ms)

func fetch(level: int, outfit: String) -> Array:
    if not VARIANTS.has(outfit) or level < 0 or level >= LEVELS.size():
        return []
    var id: String = outfit + "_" + LEVELS[level]
    if _assets.has(id):
        return _assets[id]
    if not _loader.is_valid() or Time.get_ticks_msec() < _retry_at.get(id, 0):
        return []
    attempts += 1
    var pair: Variant = _loader.call(id)
    if not pair is Array or pair.size()!=2 or not pair[0] is Mesh or not pair[1] is Material:
        _retry_at[id] = Time.get_ticks_msec() + _retry_ms
        return []
    _retry_at.erase(id)
    pair.make_read_only()
    _assets[id] = pair
    return pair

func warm_gameplay(outfit: String) -> bool:
    var complete := true
    for level in range(3):
        if fetch(level,outfit).is_empty():
            complete = false
    return complete
