extends SceneTree
## Run with a fresh HOME/XDG_DATA_HOME. These tests never change live pack files.
const Packs := preload("res://e14/content/catalog.gd")
const SAMPLES := "res://review/E14/packs"
const KEY := "heroes/hana"
var failed := false
var count := 0
var temp: String

func check(result: bool,label: String) -> void:
	print("PASS " if result else "FAIL ",label)
	count += 1
	failed = failed or not result

func _initialize() -> void:
	run.call_deferred()

func mutate(field: String,value: Variant) -> Dictionary:
	var copy := Packs.Index.PACKS.duplicate(true)
	copy[KEY].meta[field] = value
	return copy

func run() -> void:
	var fallback := "built-in".to_utf8_buffer()
	var lib = Packs.new()
	temp = "user://e14-test-"+str(Time.get_ticks_usec())
	if DirAccess.make_dir_recursive_absolute(temp)!=OK:
		push_error("Test directory unavailable")
		quit(1)
		return
	Packs.boot()
	Packs.boot()
	check(Packs.status("heroes").has("hana"),"game boot discovers pinned hero rows")
	check(Packs.read("maps","unknown",fallback)==fallback,"unknown id returns caller fallback")
	lib.scan(temp,Packs.Index.PACKS)
	check(lib.states[KEY]=="offline" and lib.get_bytes("heroes","hana",fallback)==fallback,"no packs required")
	lib.scan(SAMPLES,Packs.Index.PACKS)
	for key: String in Packs.Index.PACKS:
		var row: Dictionary = Packs.Index.PACKS[key]
		var data: PackedByteArray = lib.get_bytes(key.get_slice("/",0),key.get_slice("/",1),fallback)
		check(data.size()==row.meta.bytes and lib.states[key]=="verified",key+" ZIP, ABI and payload SHA-256")
	var texture = lib.get_texture("heroes","hana",null)
	check(texture!=null and texture.get_size()==Vector2(384,384),"PNG decoded into a real Godot Texture2D")
	# Include every mip level. Unprocessed transparent edge RGB can otherwise
	# introduce a fringe visible only when sampling smaller portrait cards.
	for id: String in ["hana","marisa","skyline"]:
		var portrait := id!="skyline"
		var category := "heroes" if portrait else "hd_textures"
		var dir := "portraits" if portrait else "stage"
		var builtin := load("res://e13/%s/%s.png"%[dir,id]) as Texture2D
		var packed: Texture2D = lib.get_texture(category,id,builtin)
		check(packed!=null and packed!=builtin and packed.get_image()!=null
				and builtin.get_image()!=null and packed.get_image().get_data()==builtin.get_image().get_data(),
				id+" optional texture matches imported pixels and mip levels")
		if OS.get_cmdline_user_args().has("--installed"):
			var active := Packs.texture(category,id,builtin)
			check(active!=null and active!=builtin and Packs.status(category)[id]=="verified"
					and active.get_image().get_data()==builtin.get_image().get_data(),
					id+" boot uses verified user:// archive")
	var header := FileAccess.get_file_as_bytes("res://e13/portraits/hana.png").slice(0,33)
	check(Packs._png_in_bounds(header),"E13 portrait dimensions fit")
	header[16] = 1
	check(not Packs._png_in_bounds(header),"oversized PNG rejected before decoding")
	check(lib.get_texture("voice","slots",texture)==texture,"non-image cannot be read as image")
	check(lib.get_bytes("heroes","../hana",fallback)==fallback,"path input rejected")
	check(lib.get_bytes("other","hana",fallback)==fallback,"unknown category rejected")
	for pair: Array in [["schema",99],["min_abi",15],["max_abi",13],["version",0],["asset","hana.gd"],["asset","../hana.png"],["bytes",Packs.LIMIT+1]]:
		lib.scan(SAMPLES,mutate(pair[0],pair[1]))
		check(lib.get_bytes("heroes","hana",fallback)==fallback and lib.states[KEY]!="pending","rejected %s = %s"%pair)
	var bad := Packs.Index.PACKS.duplicate(true)
	bad[KEY].name = "../heroes-hana-v1.zip"
	lib.scan(SAMPLES,bad)
	check(lib.states[KEY]=="invalid_filename","reject path in archive name")
	var row: Dictionary = Packs.Index.PACKS[KEY]
	var filename := temp.path_join(row.name)
	var original := FileAccess.get_file_as_bytes(SAMPLES.path_join(row.name))
	var target := FileAccess.open(filename,FileAccess.WRITE)
	target.store_buffer(original)
	target.close()
	lib.scan(temp,Packs.Index.PACKS)
	check(lib.get_bytes("heroes","hana",fallback)!=fallback,"installed local copy verified")
	original[41] = original[41]^1
	target = FileAccess.open(filename,FileAccess.WRITE)
	target.store_buffer(original)
	target.close()
	check(lib.get_bytes("heroes","hana",fallback)==fallback and lib.states[KEY]=="hash_mismatch","post-verification same-size corruption rejected")
	target = FileAccess.open(filename,FileAccess.WRITE)
	target.store_buffer(original.slice(0,100))
	target.close()
	lib.scan(temp,Packs.Index.PACKS)
	check(lib.get_bytes("heroes","hana",fallback)==fallback and lib.states[KEY]=="invalid_size","truncation rejected before ZIP open")
	lib.scan(SAMPLES,mutate("sha256","0".repeat(64)))
	check(lib.get_bytes("heroes","hana",fallback)==fallback and lib.states[KEY]=="invalid_payload","trusted metadata mismatch rejected")
	check(lib.get_bytes("heroes","marisa",fallback)!=fallback,"one broken shard cannot disable another")
	lib.scan(SAMPLES,Packs.Index.PACKS)
	check(lib.get_bytes("heroes","hana",fallback)!=fallback,"rescan recovers clean content")
	# Exercise catalog arithmetic and discovery without allocating archive data.
	var model := {}
	var total := 0
	for i in 40:
		var sample: Dictionary = row.duplicate(true)
		sample.meta.asset = "tile%d.png"%i
		sample.meta.bytes = Packs.LIMIT
		sample.name = "heroes-tile%d-v1.zip"%i
		sample.size = Packs.LIMIT+1024
		model["heroes/tile%d"%i] = sample
		total += sample.meta.bytes
	lib.scan(temp,model)
	check(total==1342177280 and lib.states.values().count("offline")==40,
			"40 virtual shards total 1,280 MiB in index only, no data allocation")
	DirAccess.remove_absolute(filename)
	DirAccess.remove_absolute(temp)
	print("E14 CONTENT ","FAIL" if failed else "PASS"," checks=",count)
	quit(int(failed))
