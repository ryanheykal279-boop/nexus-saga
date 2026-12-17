extends "res://lod_v02.gd"
const SafeCache = preload("res://safe_cache.gd")
var last_error := ""
var _outfit := ""
var _bank: SafeCache

func _fail(message: String) -> bool:
    if last_error != message:
        push_warning(message)
    last_error = message
    return false

# Call on an unparented instance. A denied admission leaves ownership with caller.
func admit(parent: Node, unit: MeshInstance3D, outfit: String, bank: SafeCache, cfg: ConfigFile) -> bool:
    if not is_instance_valid(parent) or not is_instance_valid(unit) or unit.get_parent() or not bank or is_instance_valid(_actor):
        return _fail("Admission denied: invalid parent, actor or cache")
    for level in range(3):
        if bank.fetch(level, outfit).is_empty():
            var role: String = "Low fallback" if level == Tier.LOW else SafeCache.LEVELS[level]
            return _fail("Admission denied: %s %s missing or invalid" % [outfit, role])
    if not setup(unit, bank.actor_pair.bind(outfit), cfg):
        return _fail("Admission denied: invalid LOD configuration")
    _bank = bank
    _outfit = outfit
    if not manual(Tier.LOW):
        return _fail("Admission denied: %s Low unavailable" % outfit)
    parent.add_child(unit)
    return true

func _select(level: int) -> bool:
    if not is_instance_valid(_actor):
        return false
    if super._select(level):
        last_error = ""
        return true
    # A failed request must not mark the requested tier as active.
    # Low was pinned in the per-actor V0.1 cache before entering the tree.
    if _cache.has(Tier.LOW):
        _auto_request = false
        super._select(Tier.LOW)
        return _fail("%s %s unavailable: using pinned Low" % [_outfit, SafeCache.LEVELS[level]])
    return _fail("%s Low fallback unavailable" % _outfit)
