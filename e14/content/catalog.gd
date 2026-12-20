extends RefCounted
## Only APK-pinned, data-only ZIP shards. Never mount a res:// overlay.
const Index := preload("res://e14/content/manifest.gd")
const ABI := 14
const FOLDER := "user://nexus/packs"
const LIMIT := 32 * 1024 * 1024
const CHUNK := 128 * 1024
const EDGE := 2048
const GROUPS := ["core","heroes","skins","maps","voice","hd_textures","cinematics"]
static var _library

static func boot() -> void:
	if _library == null:
		_library = new()
		_library.scan(FOLDER,Index.PACKS)

static func status(category: String) -> Dictionary:
	boot()
	var report := {}
	for key: String in _library.states:
		if key.get_slice("/",0)==category:
			report[key.get_slice("/",1)] = _library.states[key]
	return report

static func read(category: String, id: String, fallback: PackedByteArray) -> PackedByteArray:
	boot()
	return _library.get_bytes(category,id,fallback)

static func texture(category: String, id: String, fallback: Texture2D) -> Texture2D:
	boot()
	return _library.get_texture(category,id,fallback)

# Tests construct isolated libraries. The game takes its index only from res://.
var states := {}
var _index := {}
var _folder := ""

func scan(folder: String, trusted_index: Dictionary) -> void:
	_index = trusted_index
	_folder = folder
	states.clear()
	for key: String in _index:
		var pack: Dictionary = _index[key]
		var reason := _check(key,pack)
		if reason != "":
			states[key] = reason
			continue
		var path := _folder.path_join(pack.name)
		states[key] = "pending" if FileAccess.file_exists(path) else "offline"

func _check(key: String, pack: Dictionary) -> String:
	var category := key.get_slice("/",0)
	var id := key.get_slice("/",1)
	var meta: Dictionary = pack.meta
	if category not in GROUPS or not id.is_valid_ascii_identifier() or key != category+"/"+id:
		return "invalid_key"
	if meta.schema != Index.SCHEMA or meta.category != category or meta.version < 1:
		return "incompatible"
	if meta.min_abi > ABI or meta.max_abi < ABI:
		return "incompatible"
	if pack.name != "%s-%s-v%d.zip" % [category,id,meta.version]:
		return "invalid_filename"
	if meta.asset not in [id+".png",id+".json"]:
		return "invalid_type"
	if meta.bytes <= 0 or meta.bytes > LIMIT or pack.size < meta.bytes or pack.size > LIMIT+4096:
		return "invalid_size"
	return ""

func get_bytes(category: String, id: String, fallback: PackedByteArray) -> PackedByteArray:
	if category not in GROUPS or not id.is_valid_ascii_identifier():
		return fallback
	var key := category+"/"+id
	if not _index.has(key) or states[key] not in ["verified","pending"]:
		return fallback
	var pack: Dictionary = _index[key]
	var source := FileAccess.open(_folder.path_join(pack.name),FileAccess.READ)
	if not source:
		states[key] = "offline"
		return fallback
	if source.get_length() != pack.size:
		states[key] = "invalid_size"
		return fallback
	# ZIPReader accepts paths only. Hash the exact private snapshot it reads,
	# so changing the installed file after verification cannot swap in a ZIP.
	var scratch := FileAccess.create_temp(FileAccess.READ_WRITE,"ns","zip")
	var hash := HashingContext.new()
	states[key] = "io_error"
	if not scratch or hash.start(HashingContext.HASH_SHA256)!=OK:
		return fallback
	var remaining: int = pack.size
	while remaining > 0:
		var n := mini(remaining,CHUNK)
		var data := source.get_buffer(n)
		if data.size()!=n or hash.update(data)!=OK or not scratch.store_buffer(data):
			return fallback
		remaining -= n
	scratch.flush()
	if scratch.get_error()!=OK or scratch.get_length()!=pack.size:
		return fallback
	if hash.finish().hex_encode()!=pack.digest:
		states[key] = "hash_mismatch"
		return fallback
	var zip := ZIPReader.new()
	if zip.open(scratch.get_path_absolute())!=OK:
		return fallback
	var bytes := _extract(zip,pack.meta)
	zip.close()
	if bytes.is_empty():
		states[key] = "invalid_payload"
		return fallback
	states[key] = "verified"
	return bytes

func _extract(zip: ZIPReader, meta: Dictionary) -> PackedByteArray:
	# Both archive names must match the trusted index. No path extraction,
	# ResourceLoader, serialized Objects or code from installed content.
	if zip.get_files()!=PackedStringArray(["pack.json",meta.asset]):
		return PackedByteArray()
	var record = JSON.parse_string(zip.read_file("pack.json").get_string_from_utf8())
	if not record is Dictionary or record.size()!=meta.size():
		return PackedByteArray()
	for field: String in meta:
		if not record.has(field) or record[field]!=meta[field]:
			return PackedByteArray()
	var payload := zip.read_file(meta.asset)
	if payload.size()!=meta.bytes:
		return PackedByteArray()
	var hash := HashingContext.new()
	if hash.start(HashingContext.HASH_SHA256)!=OK or hash.update(payload)!=OK or hash.finish().hex_encode()!=meta.sha256:
		return PackedByteArray()
	if meta.asset.ends_with(".json") and not JSON.parse_string(payload.get_string_from_utf8()) is Dictionary:
		return PackedByteArray()
	return payload

# Reject oversized image dimensions before invoking the decoder. The trusted
# pack builder checks the same limits on the original PNGs.
static func _png_in_bounds(bytes: PackedByteArray) -> bool:
	if bytes.size()<33 or bytes.slice(0,16).hex_encode()!="89504e470d0a1a0a0000000d49484452":
		return false
	for offset in [16,20]:
		var pixels := 0
		for i in 4:
			pixels = pixels*256 + bytes[offset+i]
		if pixels < 1 or pixels > EDGE:
			return false
	return true

func get_texture(category: String,id: String,fallback: Texture2D) -> Texture2D:
	var key := category+"/"+id
	if not _index.has(key) or not _index[key].meta.asset.ends_with(".png"):
		return fallback
	var data := get_bytes(category,id,PackedByteArray())
	if data.is_empty():
		return fallback
	var image := Image.new()
	if not _png_in_bounds(data) or image.load_png_from_buffer(data)!=OK:
		states[key] = "invalid_image"
		return fallback
	# Match E13's .import settings. Its premultiplied skyline uses neither
	# border repair nor mipmaps. Sprite portraits use both, in this order.
	if category=="heroes":
		image.fix_alpha_edges()
		if image.generate_mipmaps()!=OK:
			states[key] = "invalid_image"
			return fallback
	var result := ImageTexture.create_from_image(image)
	if not result:
		states[key] = "invalid_image"
		return fallback
	return result
