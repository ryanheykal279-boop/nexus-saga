extends RefCounted
const LIMIT = Vector2(42,28)
const SUN = Vector2(-35,0)
const MOON = Vector2(35,0)
const SPAWN = Vector2(-32,0)
const BRUSH_RADIUS = 2.1
var walls: Array[Rect2] = []
var bushes: Array[Vector2] = []
var lanes := []
var camps := []

func _init() -> void:
	for side in [-1,1]:
		for bank in [-1,1]:
			var sign2 := Vector2(side,bank)
			for def in [[9,5,8,1.7],[18,16,10,1.8],[25,8,1.9,8],[6,16,1.8,6],[18,6,2,4]]:
				var size := Vector2(def[2],def[3])
				walls.append(Rect2(sign2*Vector2(def[0],def[1])-size*0.5,size))
			bushes.append(sign2*Vector2(4,8))
			bushes.append(sign2*Vector2(21,12))
			bushes.append(sign2*Vector2(10,19))
			camps.append([sign2*Vector2(14,10), "elite" if side==bank else "wisp"])
	camps.append([Vector2(0,-12),"guardian"])
	camps.append([Vector2(0,13),"wisp"])
	for y in [-22,0,22]:
		var path := PackedVector2Array([SUN])
		if y:
			path.append(Vector2(-32,y*0.76))
			path.append(Vector2(-26,y))
			path.append(Vector2(26,y))
			path.append(Vector2(32,y*0.76))
		path.append(MOON)
		lanes.append(path)

func inside(p: Vector2, padding := 0.0) -> bool:
	return absf(p.x)<=LIMIT.x-padding and absf(p.y)<=LIMIT.y-padding

func blocked(p: Vector2, units: Array, radius: float) -> bool:
	if not inside(p,radius):
		return true
	for rect in walls:
		if rect.grow(radius).has_point(p):
			return true
	for u in units:
		if u.structure and u.hp>0 and p.distance_squared_to(u.p)<pow(radius+u.radius,2):
			return true
	return false

# Sample shorter than the narrowest barrier, including during frame stalls.
func trace(p: Vector2, motion: Vector2, units: Array, radius: float) -> Vector2:
	var steps := maxi(1,ceili(motion.length()/0.14))
	var stride := motion / steps
	for i in steps:
		if blocked(p+stride,units,radius):
			break
		p += stride
	return p

func brush(p: Vector2) -> bool:
	for b in bushes:
		if b.distance_squared_to(p) < BRUSH_RADIUS*BRUSH_RADIUS:
			return true
	return false

func route(team: int, index: int, file: float) -> PackedVector2Array:
	var path: PackedVector2Array = lanes[index].duplicate()
	if team == 1:
		path.reverse()
	for i in path.size():
		var tangent := (path[mini(i+1,path.size()-1)] - path[maxi(0,i-1)]).normalized()
		path[i] += tangent.orthogonal()*file
	# Approach our own tower on one of two shoulders. The painted centre
	# line passes through solid geometry, including on the two side lanes.
	var x := 18.0 if index==1 else 21.0
	var side := -1.0 if team==0 else 1.0
	var z := 22.0*(index-1) + signf(file)*1.92
	var insert := 1 if index==1 else 3
	path.insert(insert,Vector2(side*(x+2.6),z))
	path.insert(insert+1,Vector2(side*(x-2.6),z))
	return path
