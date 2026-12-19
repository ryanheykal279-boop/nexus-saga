extends RefCounted
## Insets are in logical viewport units, including synthetic offsets for tests.
static var simulated := Vector4.ZERO

static func insets(viewport: Viewport) -> Vector4:
	if simulated != Vector4.ZERO:
		return simulated
	if OS.get_name() != "Android":
		return Vector4.ZERO
	var usable := DisplayServer.get_display_safe_area()
	var screen := DisplayServer.screen_get_size()
	if not usable.has_area() or screen.x <= 0 or screen.y <= 0:
		return Vector4.ZERO
	var scale := viewport.get_visible_rect().size / Vector2(screen)
	var lo := Vector2(usable.position) * scale
	var hi := Vector2(screen - usable.end) * scale
	return Vector4(maxf(lo.x,0),maxf(lo.y,0),maxf(hi.x,0),maxf(hi.y,0))
