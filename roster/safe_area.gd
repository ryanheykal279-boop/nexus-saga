extends RefCounted
## Screen cutouts are in physical pixels. Input events and Controls use
## viewport coordinates, including stretch / expand on tablets and tall phones.
static func from_pixels(screen: Vector2, safe: Rect2, canvas: Vector2) -> Rect2:
	var all := Rect2(Vector2.ZERO, canvas)
	if not safe.has_area() or screen.x <= 0 or screen.y <= 0:
		return all
	var clipped := safe.intersection(Rect2(Vector2.ZERO, screen))
	if not clipped.has_area():
		return all
	var factor := canvas / screen
	var start := (clipped.position * factor).ceil()
	return Rect2(start, (clipped.end * factor).floor() - start)

static func visible(win: Window) -> Rect2:
	var canvas := win.get_visible_rect().size
	if win.has_meta(&"mobile_safe_test"):
		return win.get_meta(&"mobile_safe_test")
	if not OS.has_feature("android"):
		return Rect2(Vector2.ZERO, canvas)
	var safe := Rect2(DisplayServer.get_display_safe_area())
	safe.position -= Vector2(DisplayServer.window_get_position())
	return from_pixels(Vector2(win.size), safe, canvas)

static func fit(win: Window) -> void:
	# Preserve the minimum logical HUD dimensions after safe-area insets.
	if not OS.has_feature("android"):
		return
	var screen := Vector2(win.size)
	var safe := Rect2(DisplayServer.get_display_safe_area()).size.min(screen)
	if safe.x < 1 or safe.y < 1:
		return
	var scale := minf(safe.x / 1280.0, safe.y / 720.0)
	var logical := Vector2i((screen / scale).ceil())
	if logical != win.content_scale_size:
		win.content_scale_size = logical
