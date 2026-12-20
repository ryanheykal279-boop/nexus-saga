extends Camera3D
## Fixed orthographic boom so aiming axes stay stable through a cast.
const Terrain = preload("res://e12/terrain.gd")
const MIN_SIZE := 14.0
const MAX_SIZE := 29.0
var preferred := 18.0
var focus := Vector2.ZERO
var _height := 0.0
var _punch := 0.0
var _target := Vector2.ZERO
var _horn := 0.0
var _aim_grace := 0.0

func _ready() -> void:
	projection = PROJECTION_ORTHOGONAL
	size = preferred
	near = 0.1
	far = 120
	rotation_degrees.x = -56
	current = true

func horn(goal: Vector2) -> void:
	_target = goal
	_horn = 1.2

func impact(strength: float) -> void:
	_punch = maxf(_punch,strength)

func finish() -> void:
	# Hand control to the destroyed core even during an ultimate.
	_horn = 0
	_aim_grace = 0
	_punch = 0
	preferred = 15.0

func arrive(p: Vector2) -> void:
	_horn = 0
	_aim_grace = 0
	_punch = 0
	focus = p
	_height = Terrain.height(p)+1
	size = MIN_SIZE
	follow(p,0.0,false)

func follow(p: Vector2, dt: float, aiming: bool, shake := Vector2.ZERO) -> void:
	_horn = maxf(0,_horn-dt)
	var amount := smoothstep(0,0.78,_horn) if not aiming else 0.0
	var goal := p + (_target-p).limit_length(8.0)*amount*0.30
	# Separate the framing hold from the Horn lead. A quick recast should
	# not start two opposite zooms. A landing must still be framed at once.
	_aim_grace = 0.085 if aiming else maxf(0.0,_aim_grace-dt)
	var target_size := maxf(22,preferred) if _aim_grace>0 else lerpf(preferred,maxf(20.0,preferred),amount)
	if not aiming and _aim_grace>0:
		target_size = minf(size,target_size)
	# A normal walk stays damped. Catch up faster if a dash jumps ahead.
	var follow_rate := lerpf(11.0,20.0,smoothstep(0.7,3.0,focus.distance_to(goal)))
	var k := 1.0-exp(-dt*follow_rate)
	focus = focus.lerp(goal,k)
	_height = lerpf(_height,Terrain.height(focus)+1.0,1-exp(-dt*5.0))
	# Smoothly take up the recoil without altering the chosen zoom.
	var z := clampf(target_size-_punch*1.3,MIN_SIZE,MAX_SIZE)
	size = lerpf(size,z,1-exp(-dt*(10.0 if aiming else 4.8)))
	_punch *= exp(-dt*10.0)
	position = Vector3(focus.x+shake.x,_height,focus.y+shake.y) + basis.z*38
