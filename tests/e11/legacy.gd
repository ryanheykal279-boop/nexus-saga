extends "res://tests/roster_E09.gd"
## Route the unchanged E09 suite to its original select/training scenes in this process only.
func run() -> void:
	ProjectSettings.set_setting("application/run/main_scene","res://roster/select.tscn")
	await super.run()
