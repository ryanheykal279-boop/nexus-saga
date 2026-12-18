extends Control
## Shared type, gilding and cut-glass frames.
const AURA = preload("res://e12/ui/aura.tres")
const Words = preload("res://e12/ui/locale.gd")
const FACE = preload("res://e12/ui/Sans.otf")
const TITLE = preload("res://e12/ui/Serif.otf")
const BLUE = Color("69edff")
const RED = Color("ff727e")
const GOLD = Color("ffdf98")
const GREEN = Color("54f2bb")
const INK = Color("080f24f5")
const WHITE = Color("fffbef")
const PLUM = Color("ec9bff")
const STEEL = Color("a5c2dd")
const SHADOW = Color("020817dc")
const EDGE = Color("bda078")

func txt(key: String) -> String:
	return Words.get_text(key)

func label(s: String,p: Vector2,px := 17,c := WHITE,shadow := true,serif := false) -> void:
	var face: Font = TITLE if serif else FACE
	var at := (p+Vector2(-face.get_string_size(s,HORIZONTAL_ALIGNMENT_LEFT,-1,px).x/2,px*0.355)).round()
	if shadow:
		draw_string_outline(face,at,s,HORIZONTAL_ALIGNMENT_LEFT,-1,px,4,SHADOW)
	draw_string(face,at,s,HORIZONTAL_ALIGNMENT_LEFT,-1,px,c)

func width(s: String,px: int) -> float:
	return FACE.get_string_size(s,HORIZONTAL_ALIGNMENT_LEFT,-1,px).x

func panel(r: Rect2,fill := INK,edge := EDGE,cut := 9.0,shine := 0.075,weight := 1.2) -> void:
	var a := r.position
	var b := r.end
	var pts := PackedVector2Array([a+Vector2(cut,0),Vector2(b.x-cut,a.y),Vector2(b.x,a.y+cut),
		b-Vector2(0,cut),b-Vector2(cut,0),Vector2(a.x+cut,b.y),Vector2(a.x,b.y-cut),a+Vector2(0,cut)])
	var lit := fill.lightened(shine)
	draw_polygon(pts,PackedColorArray([lit,lit,lit,fill,fill,fill,fill,lit]))
	pts.append(pts[0])
	draw_polyline(pts,edge,weight,true)

func diamond(p: Vector2,r: float,c: Color,ratio := 0.7) -> void:
	draw_colored_polygon(PackedVector2Array([p+Vector2.UP*r,p+Vector2.RIGHT*r*ratio,
		p+Vector2.DOWN*r,p+Vector2.LEFT*r*ratio]),c)

func star(p: Vector2,r: float,c: Color) -> void:
	diamond(p,r,c,0.2)
	diamond(p,r*0.21,c,3.6)

func wings(p: Vector2,gap: float,length: float,c := GOLD) -> void:
	for sign_x in [-1,1]:
		var dir := Vector2(sign_x,0)
		var a := p+gap*dir
		var b := a+length*dir
		diamond(a,4,c,1.4)
		draw_line(a,b,Color(c,0.6),1.2,true)
		star(b+dir*9,6,c)

func menu_icon(p: Vector2) -> void:
	for k in [-1,0,1]:
		draw_line(p+Vector2(-11,8*k),p+Vector2(11,8*k),GOLD,2.8,true)

func cta(r: Rect2,s: String,hover := false) -> void:
	var b := r.get_center()
	panel(r.grow(4),INK,GOLD,17)
	panel(r,Color("e8af55") if not hover else Color("ffda85"),Color("ffefc8"),13,0.63,1.6)
	for side in [-1,1]:
		diamond(b+Vector2(side*(r.size.x/2-22),0),9,Color("a37139"))
		diamond(b+Vector2(side*(r.size.x/2-22),0),5,Color("fff0b9"))
	label(s,b,22,INK,false)

func aura(p: Vector2,r: float,c: Color) -> void:
	draw_texture_rect(AURA,Rect2(p-Vector2.ONE*r,Vector2.ONE*r*2),false,c)
