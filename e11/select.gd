extends "res://roster/select.gd"

func activate() -> void:
	if entering:
		return
	entering = true
	get_tree().call_deferred("change_scene_to_file","res://e11/marisa.tscn" if picked==1 else "res://e11/hana.tscn")
