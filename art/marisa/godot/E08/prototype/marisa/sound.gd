extends Node
## No voice samples ship in E08. The owner can assign recordings by event ID later.
signal voice_triggered(id: String, line: String, frame: int)
const CATALOG := preload("res://prototype/marisa/voice.json")
const NAMES := ["basic","trap_cast","card_cast","dynamite","trap","stun","slow","mark",
	"dash","clone_burst","horn","impact","zone","hit","death"]
@export var voice_slots: Dictionary[String,AudioStream] = {}
var channels := {}
var scheduled := []
var history := []
var recent := {}
var voice := AudioStreamPlayer.new()

func _ready() -> void:
	add_child(voice)
	for row in CATALOG.data.values():
		if not voice_slots.has(row[0]):
			voice_slots[row[0]]=null
	for n in NAMES:
		var speaker := AudioStreamPlayer.new()
		speaker.stream=load("res://prototype/marisa/sfx/"+n+".wav")
		speaker.volume_db=-17 if n in ["slow","mark","stun","zone"] else -10
		add_child(speaker)
		channels[n]=speaker

func reset() -> void:
	voice.stop()
	for speaker in channels.values():
		speaker.stop()
	recent.clear()
	scheduled.clear()
	history.clear()

func event(n: String, tick: int) -> void:
	# Several victims in one blast share one cue of each kind.
	if recent.get(n,-1)==tick:
		return
	recent[n]=tick
	if channels.has(n):
		channels[n].play()
		record(n,tick)
	if n=="death":
		scheduled.clear()
		voice.stop()
	if CATALOG.data.has(n):
		var entry: Array = CATALOG.data[n]
		scheduled.append([tick+int(entry[1]),entry])
	advance(tick)

func advance(tick: int) -> void:
	for i in range(scheduled.size()-1,-1,-1):
		if scheduled[i][0]>tick:
			continue
		var row: Array = scheduled.pop_at(i)[1]
		var id: String = row[0]
		record(id,tick)
		voice_triggered.emit(id,row[2],tick)
		if voice_slots[id]!=null:
			voice.stream=voice_slots[id]
			voice.play()

func record(n: String, tick: int) -> void:
	history.append([tick,n])
	if history.size()>100:
		history.pop_front()
