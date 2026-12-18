@tool
extends EditorPlugin

class HanaFiles extends EditorExportPlugin:
	const ROOT = "res://art/hana/experiments/0035/mobile/"
	func _get_name() -> String:
		return "NexusHanaFiles"

	func _export_begin(_features: PackedStringArray, _debug: bool, _path: String, _flags: int) -> void:
		# display.gd reads the original bytes directly, outside the resource import database.
		for name in ["face.png","cloth.png","models/masked_low.glb","models/masked_medium.glb","models/masked_high.glb"]:
			var path := ROOT + String(name)
			var bytes := FileAccess.get_file_as_bytes(path)
			if bytes.is_empty():
				push_error("Hana missing " + path)
			else:
				add_file(path,bytes,false)

var raw := HanaFiles.new()

func _enter_tree() -> void:
	add_export_plugin(raw)

func _exit_tree() -> void:
	remove_export_plugin(raw)
