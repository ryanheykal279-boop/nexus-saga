extends RefCounted
## Each opposing lane tower destroyed counts once, regardless of the final
## attacker. Wild camps, Marisa's decoy and the respawning hero never count.
static func towers(w, team: int) -> int:
	var n := 0
	for tower in w.towers:
		if tower.team==1-team and tower.hp<=0:
			n += 1
	return n

static func core(w, team: int) -> float:
	var unit: Dictionary = w.cores[team]
	return clampf(unit.hp/unit.max_hp,0,1)
