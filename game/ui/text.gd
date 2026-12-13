class_name ArenaText
extends RefCounted

const LANGUAGES := ["BM", "EN", "日本語"]
const COPY := {
	"arena": ["Arena latihan", "Training grounds", "訓練場"],
	"player": ["Anda", "You", "あなた"],
	"enemy": ["Penjaga", "Guardian", "守護者"],
	"base": ["Pangkalan", "Base", "拠点"],
	"objective": ["Musnahkan pangkalan lawan", "Destroy the enemy base", "敵の拠点を破壊せよ"],
	"won": ["Menang", "Victory", "勝利"],
	"lost": ["Kalah", "Defeat", "敗北"],
	"pause": ["Jeda", "Paused", "一時停止"],
	"resume": ["Teruskan", "Resume", "再開"],
	"again": ["Main semula", "Play again", "再挑戦"],
	"respawn": ["Hidup semula", "Respawning", "復活まで"],
	"range": ["Di luar jangkauan", "Out of range", "射程外"],
	"full": ["Nyawa penuh", "Full health", "体力は満タン"],
	"skills": [
		"Serang    /    Denyut    /    Pecut    /    Pulih",
		"Attack    /    Pulse    /    Dash    /    Heal",
		"通常攻撃    /    波動    /    突進    /    回復"
	]
}

var language := 0

func label(key: String) -> String:
	return COPY[key][language]

func cycle() -> void:
	language = (language + 1) % LANGUAGES.size()
