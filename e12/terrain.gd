extends RefCounted
## Heights are in battlefield metres. The river is wadeable along both banks.
## Reuse the same analytical surface for mesh vertices, units and hit testing.

const RIVER := -0.46
const LANE := 2.85

static func _distance(p: Vector2, a: Vector2, d: Vector2) -> float:
	var v := p-a
	return (v-d*clampf(v.dot(d)/d.length_squared(),0.0,1.0)).length_squared()

static func lane_distance(p: Vector2) -> float:
	var q := p.abs()
	var d := minf(_distance(q,Vector2.ZERO,Vector2(35,0)),
		_distance(q,Vector2(0,22),Vector2(26,0)))
	if q.x>20:
		d = minf(d, _distance(q,Vector2(26,22),Vector2(6,-5.28)))
		d = minf(d, _distance(q,Vector2(32,16.72),Vector2(3,-16.72)))
	return sqrt(d)

static func shore(p: Vector2) -> float:
	return absf(p.x+0.29*sin(p.y*0.77)+0.15*sin(1.9*p.y)) - (3.15 + 0.26*cos(p.y*0.91))

static func isle(p: Vector2) -> float:
	if p.y<0:
		return p.distance_to(Vector2(0,-12))-3.25
	return p.distance_to(Vector2(0,13))-2.26

static func height(p: Vector2) -> float:
	var q := p.abs()
	var home := q.distance_to(Vector2(35,0))
	if home < 6.58:
		return 0.38
	var lane := lane_distance(p)
	var approach := maxf(absf(q.x-35.0),q.y)
	var h := 0.08+0.3*(1.0-smoothstep(6.58,9.5,approach))
	if q.x < 5.4:
		h += 0.53*(1.0-smoothstep(0,5.4,q.x))
	if lane<=LANE:
		return h
	var hill := 0.17*sin(q.x*0.54+q.y*0.41)+0.12*cos(p.y*0.85-0.23*p.x)
	hill += 0.5*smoothstep(26,34,q.y) + 0.6*smoothstep(40,48,q.x)
	if q.x>10.5 and q.x<17.5:
		hill = lerpf(0.15,hill,smoothstep(2.35,3.25,q.distance_to(Vector2(14,10))))
	if q.x<5.4:
		hill = lerpf(RIVER,hill,smoothstep(-0.12,1.55,shore(p)))
		hill = maxf(hill, RIVER+0.26*(1.0-smoothstep(-0.33,0.32,isle(p))))
	return lerpf(h,hill,smoothstep(LANE,LANE+1.21,lane)*smoothstep(6.58,7.87,home))
