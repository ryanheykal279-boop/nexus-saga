extends RefCounted
## Apply a complete pose to one Showcase instance. Missing channels reset to zero.
const CHANNELS := ["Focused", "Determined", "Calm", "Blink", "Mouth"]

static func apply(actor: MeshInstance3D, pose: Dictionary) -> bool:
    if not is_instance_valid(actor) or actor.mesh == null:
        return false
    for key in pose:
        if typeof(key) not in [TYPE_STRING, TYPE_STRING_NAME] or not CHANNELS.has(String(key)):
            return false
        var value: Variant = pose[key]
        if typeof(value) not in [TYPE_INT, TYPE_FLOAT] or not is_finite(float(value)):
            return false

    var indices := PackedInt32Array()
    var weights: Array[float] = []
    for name in CHANNELS:
        var index := actor.find_blend_shape_by_name(name)
        if index < 0:
            return false
        indices.append(index)
        weights.append(maxf(0.0, float(pose.get(name, 0.0))))
    weights[4] = minf(weights[4], 1.0)

    # Scale first to avoid overflow even for very large finite inputs.
    var peak := maxf(1.0, weights.slice(0, 4).max())
    var total := 0.0
    for i in range(4):
        weights[i] /= peak
        total += weights[i]
    var stored := PackedFloat32Array(weights)
    var sum32 := 0.0
    for i in range(4):
        stored[i] = weights[i] / maxf(1.0, total)
        sum32 += stored[i]
    if sum32 > 1.0:
        var largest := weights.find(weights.slice(0, 4).max())
        stored[largest] -= sum32 - 1.0 + 0.00000006

    # Clear the coupled channels before raising any new ones.
    for i in range(4):
        actor.set_blend_shape_value(indices[i], 0.0)
    for i in range(5):
        actor.set_blend_shape_value(indices[i], stored[i])
    return true
