extends "res://prototype/marisa/arena.gd"
## Attach the E08 controller to the camera, floor and fighters already in Training.
const MatchKit := preload("res://roster/marisa/targets.gd")
var host: Node
var locked := {}
var look_ahead := 0.0
var aim_offset := Vector3.ZERO

class TargetAnchor extends Node3D:
	func pose(d: Dictionary, rules) -> void:
		visible = rules.visible_enemy(d)
		var air := maxf(0, d.until.get("air", 0) - rules.tick) / 90.0
		position = Vector3(d.p.x, 2.0 if d.unit.is_base else 0.55 + sin(air * PI) * 1.55, d.p.y)
		if not d.unit.is_base:
			d.unit.visible = visible
			d.unit.position = Vector3(d.p.x, 0, d.p.y)
			d.unit.get_parent().visuals.actors[d.unit].position.y = position.y - 0.55

func _ready() -> void:
	host = get_parent().arena
	# All physics steps are driven by the same arena clock.
	set_physics_process(false)
	for child in host.visuals.get_children():
		if child.scene_file_path == "res://assets/models/courtyard.glb":
			for mesh in child.find_children("*", "MeshInstance3D", true, false):
				mesh.create_trimesh_collision()
	boot()
	camera.make_current()

func _init() -> void:
	game = MatchKit.new()

func reset_stage() -> void:
	if not bots.is_empty():
		get_parent().restart_match()
		return
	super()
	game.attach(host)
	for obj in bots:
		obj.queue_free()
	bots.clear()
	for i in 2:
		var anchor := TargetAnchor.new()
		add_child(anchor)
		bots.append(anchor)
	sync_visuals()

func command(code: String) -> void:
	if code == "T" and not pinned:
		# Leave the guardian's lane clear, including projected health bars.
		for slot in [Vector2(-0.8, -2.6), Vector2(2.8, 1.8), Vector2(-2, 3.5),
				Vector2(4.75, -2.9), Vector2(-5.5, -2), Vector2(6.3, 2.7)]:
			if game.nearest(slot, 1.8, false).is_empty() and game.pos.distance_to(slot) > 1.5:
				game.add_enemy(slot)
				return
	if code == "V":
		var d := game.nearest(goal(), 99.0, false)
		if d.has("unit"):
			game.log_event("Samaran untuk dummy sahaja")
			return
	super(code)

func _notification(what: int) -> void:
	if what == NOTIFICATION_APPLICATION_FOCUS_OUT and is_node_ready():
		$HUD.release_all()

# Selection is presentation state. Keep E08's actual attack range, fallback
# target, ability costs and collision rules in MatchKit.
func unlock() -> void:
	locked = {}
	pinned = false

func pick_target(pixel: Vector2) -> void:
	var best := {}
	var distance := 41.0
	for d in game.enemies:
		if not game.visible_enemy(d):
			continue
		var feet := camera.unproject_position(Vector3(d.p.x,0.06,d.p.y))
		var height := 3.7 if d.has("unit") and d.unit.is_base else 1.7
		var head := camera.unproject_position(Vector3(d.p.x,height,d.p.y))
		var gap := pixel.distance_to(Geometry2D.get_closest_point_to_segment(pixel,feet,head))
		if gap < distance:
			distance = gap
			best = d
	if best.is_empty():
		locked = {}
		select_ground(pixel)
	elif pinned and is_same(best,locked):
		unlock()
	else:
		lock_target(best)

func lock_target(enemy: Dictionary) -> void:
	locked = enemy
	point = enemy.p
	pinned = true

func goal() -> Vector2:
	if pinned and not locked.is_empty():
		if game.visible_enemy(locked):
			point = locked.p
		else:
			unlock()
	return super()

func follow(weight: float) -> void:
	super(weight)
	var ui = $HUD
	var aiming: bool = ui.dragging() and not ui.canceling and game.hp > 0
	look_ahead = lerpf(look_ahead,1.0 if aiming else 0.0,weight)
	if look_ahead < 0.001:
		aim_offset = Vector3.ZERO
		return
	# Keep the original follow target independent of the offset so the
	# camera cannot drift while a thumb is held still.
	if aiming:
		var end: Vector2 = ui.destination()
		aim_offset = aim_offset.lerp((hero.position+Vector3(end.x,0,end.y))*0.5-target,weight)
	var focus := target + aim_offset * look_ahead
	var offset: Vector3 = OFFSETS[view].lerp(OFFSETS[0],look_ahead)
	camera.size = lerpf(camera.size,16.4,look_ahead)
	camera.near = lerpf(camera.near,0.1,look_ahead)
	camera.position = focus + offset
	camera.look_at(focus)
