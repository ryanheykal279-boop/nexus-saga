extends "res://prototype/marisa/arena.gd"
## Attach the E08 controller to the camera, floor and fighters already in Training.
const MatchKit := preload("res://roster/marisa/targets.gd")
var host: Node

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
		hero.stick = Vector2.ZERO
		$HUD.pointer = -2
