extends SceneTree

const PROFILE = preload("res://game/combat/training_spirit.tres")
const FIELD := Rect2(-50, -5, 100, 10)
var checks := 0
var failed := 0

func check(condition: bool, description: String) -> void:
	checks += 1
	if not condition:
		failed += 1
		push_error(description)

func _initialize() -> void:
	var hero := Fighter.new()
	var ally := Fighter.new()
	var enemy := Fighter.new()
	var base := Fighter.new()
	hero.setup(PROFILE, Fighter.Team.AZURE)
	ally.setup(PROFILE, Fighter.Team.AZURE)
	enemy.setup(PROFILE, Fighter.Team.CRIMSON)
	base.setup_base(Fighter.Team.CRIMSON, 1000)
	var units: Array[Fighter] = [hero, ally, enemy, base]
	for unit in units:
		root.add_child(unit)
	check(hero.slots.size() == 4, "Expected basic attack and 3 skills")
	enemy.position.x = 7
	base.position.x = 8
	check(not hero.activate(0, units, FIELD), "Target out of reach")
	enemy.position.x = 3
	base.position.x = 4
	check(hero.activate(0, units, FIELD), "Target in reach")
	check(enemy.health == 557 and base.health == 1000, "Armor and closest target")
	check(not hero.activate(0, units, FIELD), "Attack cooldown")
	hero.tick(0.7)
	check(hero.activate(0, units, FIELD), "Attack ready")
	hero.activate(1, units, FIELD)
	check(enemy.health < 514 and base.health == 885, "Nova hits both enemies")
	check(ally.health == 600, "No friendly damage")
	check(not hero.activate(3, units, FIELD), "No waste at full HP")
	hero.damage(50)
	check(hero.activate(3, units, FIELD) and hero.health == 600, "Healing cap")
	hero.position.x = 49
	hero.activate(2, units, FIELD)
	check(hero.position.x == 50, "Dash clamp")
	hero.move(Vector3.BACK, 5, FIELD)
	check(hero.position.z == 5, "Movement clamp")

	var fusion := FusionFortitude.new()
	hero.tick(10)
	enemy.position.x = -20
	base.position.x = -23
	check(not fusion.begin(hero, ally, 1, 1), "Distinct controllers")
	check(not fusion.begin(hero, enemy, 1, 2), "Same team required")
	check(fusion.begin(hero, ally, 1, 2), "Two allies begin fusion")
	hero.move(Vector3.LEFT, 1, FIELD)
	check(hero.position == ally.position and not hero.activate(2, units, FIELD), "Anchored")
	check(not fusion.fire(3, units, FIELD), "Unauthorized controller")
	check(fusion.fire(1, units, FIELD) and base.health == 885, "Single-target role")
	check(fusion.fire(2, units, FIELD) and base.health == 770, "Area role")
	check(hero.slots[0].reach == 6.5, "Shared resources remain unchanged")
	fusion.tick(59.9)
	check(hero.anchored and ally.anchored, "Active until timeout")
	fusion.tick(0.11)
	check(not hero.anchored and not ally.anchored, "Release after 60 seconds")
	check(not fusion.fire(1, units, FIELD), "No attacks after expiry")
	fusion.begin(hero, ally, 1, 2)
	ally.damage(10000)
	fusion.tick(0.1)
	check(not hero.anchored, "Death ends fusion")
	check(ally.health == 0 and not ally.activate(3, units, FIELD), "No self-revive")
	# Ten live combatants with one resource shared across both teams.
	var roster: Array[Fighter] = []
	for i in 10:
		var subject := Fighter.new()
		subject.setup(PROFILE, Fighter.Team.AZURE if i < 5 else Fighter.Team.CRIMSON)
		subject.position = Vector3(0.4*i, 0, 0)
		roster.append(subject)
	check(roster[0].enemies_in_range(roster, 6.0).size() == 5, "Five opponents")
	roster[0].activate(1, roster, FIELD)
	for i in 10:
		check(roster[i].health == (600 if i < 5 else 497), "5v5 area target %d" % i)
		check(roster[i].remaining[1] == (4.0 if i == 0 else 0.0), "Separate cooldown %d" % i)
	for unit in roster:
		unit.free()
	for unit in units:
		unit.free()
	print("Combat: %d/%d passed" % [checks - failed, checks])
	quit(1 if failed else 0)
