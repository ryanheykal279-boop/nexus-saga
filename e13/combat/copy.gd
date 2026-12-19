extends RefCounted
const Words = preload("res://e12/ui/locale.gd")
const STRINGS := {
	"pause":["Jeda","Paused","一時停止"],
	"resume":["Teruskan","Resume","再開"],
	"settings":["Tetapan","Settings","設定"],
	"main":["Menu utama","Main menu","メインメニュー"],
	"towers":["Menara dimusnahkan","Towers taken","破壊したタワー"],
	"crystal":["Kristal","Crystal","クリスタル"],
	"azure":["Azure","Azure","アズール"],
	"crimson":["Crimson","Crimson","クリムゾン"],
	"deaths":["Kematian","Deaths","デス数"],
	"low":["HP rendah","Low health","HP 低下"],
	"fallen":["Kristal Azure musnah","Azure crystal destroyed","アズールのクリスタルが崩壊"],
	"broken":["Kristal Crimson musnah","Crimson crystal destroyed","クリムゾンのクリスタルを破壊"],
	"zoom":["Zum","Zoom","ズーム"],
}
static func get_text(key: String) -> String:
	if STRINGS.has(key):
		return STRINGS[key][Words.language]
	return Words.get_text(key)
