extends Control
## Common E13 page. Touch and desktop keys resolve to the same action IDs.
const FACE := preload("res://e13/fonts/Sans.otf")
const TITLE := preload("res://e13/fonts/Serif.otf")
const NfWords := preload("res://e12/ui/locale.gd")
const AURA := preload("res://e12/ui/aura.tres")
const NIGHT := Color("050e20")
const INK := Color("0a1930")
const WHITE := Color("fff6e4")
const MUTED := Color("adc5dc")
const GOLD := Color("f1ca83")
const CYAN := Color("63e7f5")
const PINK := Color("ed91e8")
var app
var hits := {}
var _focus_id := ""
var _hover_id := ""
var _down := ""
var _owner := -2
var _dragged := false
var _start := Vector2.ZERO
var _fingers := {}
var _pinching := false

func l(ms:String,en:String,ja:String) -> String:
	match NfWords.language:
		1: return en
		2: return ja
		_: return ms

func tx(s:String,p:Vector2,px:int=22,color:Color=WHITE,align:int=0,serif:bool=false,max_width:float=0) -> void:
	var font: Font = TITLE if serif else FACE
	var width := font.get_string_size(s,HORIZONTAL_ALIGNMENT_LEFT,-1,px).x
	if max_width>0 and width>max_width:
		px = maxi(12,floori(px*max_width/width))
		width = font.get_string_size(s,HORIZONTAL_ALIGNMENT_LEFT,-1,px).x
	var at := (p+Vector2(-width*align*0.5,(font.get_ascent(px)-font.get_descent(px))*0.5)).round()
	draw_string(font,at,s,HORIZONTAL_ALIGNMENT_LEFT,-1,px,color)

func panel(r:Rect2,fill:Color=Color("08172dee"),edge:Color=Color("42647c"),cut:float=10) -> void:
	var a := r.position
	var b := r.end
	var d := minf(cut,0.4*minf(r.size.x,r.size.y))
	var poly := PackedVector2Array([a,Vector2(b.x-d,a.y),Vector2(b.x,a.y+d),b,Vector2(a.x+d,b.y),Vector2(a.x,b.y-d)])
	var lit := fill.lightened(0.055)
	draw_polygon(poly,PackedColorArray([lit,lit,lit,fill,fill,fill]))
	if edge.a>0:
		poly.append(a)
		draw_polyline(poly,edge,1.4,true)

func line(a:Vector2,b:Vector2,c:Color=GOLD,w:float=1) -> void:
	draw_line(a,b,c,w,true)

func star(p:Vector2,r:float,c:Color=GOLD) -> void:
	var points := PackedVector2Array()
	for i in 8:
		points.append(p+Vector2.from_angle(i*PI/4)*r*(0.24 if i%2 else 1.0))
	draw_colored_polygon(points,c)

func glow(p:Vector2,r:float,c:Color) -> void:
	draw_texture_rect(AURA,Rect2(p-Vector2.ONE*r,Vector2.ONE*2*r),false,c)

func icon(kind:String,p:Vector2,r:float,c:Color=GOLD) -> void:
	if kind=="":
		return
	draw_set_transform(p,0,Vector2.ONE*r)
	var pen := 2.4/r
	match kind:
		"back","left","right","forward":
			var d := 1.0 if kind in ["right","forward"] else -1.0
			draw_polyline(PackedVector2Array([Vector2(-0.22*d,-0.73),Vector2(0.53*d,0),Vector2(-0.22*d,0.73)]),c,pen,true)
			if kind=="back" or kind=="forward":
				line(Vector2(-0.84*d,0),Vector2(0.5*d,0),c,pen)
		"gear":
			draw_arc(Vector2.ZERO,0.33,0,TAU,28,c,pen,true)
			var pts:=PackedVector2Array()
			for i in 33:
				pts.append(Vector2.from_angle(i*TAU/32)*(0.75 if i%4<2 else 0.98))
			draw_polyline(pts,c,pen,true)
		"person":
			draw_arc(Vector2(0,-0.38),0.4,0,TAU,24,c,pen,true)
			draw_arc(Vector2(0,1),0.78,-PI+0.08,-0.08,24,c,pen,true)
		"play":
			draw_colored_polygon(PackedVector2Array([Vector2(-0.52,-0.82),Vector2(0.82,0),Vector2(-0.52,0.82)]),c)
		"search":
			draw_arc(Vector2(-0.18,-0.18),0.61,0,TAU,32,c,pen,true)
			line(Vector2(0.26,0.26),Vector2(0.88,0.88),c,pen)
		"close","plus","minus":
			var v := Vector2(0.62,0.62) if kind=="close" else Vector2(0.86,0)
			line(-v,v,c,pen)
			if kind!="minus":
				line(-v.orthogonal(),v.orthogonal(),c,pen)
		"check":
			draw_polyline(PackedVector2Array([Vector2(-0.84,0),Vector2(-0.23,0.55),Vector2(0.86,-0.55)]),c,pen,true)
		"eye":
			draw_circle(Vector2.ZERO,0.26,c)
			for d in [-1,1]:
				var pts := PackedVector2Array()
				for i in 17:
					var t := i/8.0-1
					pts.append(Vector2(t,d*(1-t*t)*0.57))
				draw_polyline(pts,c,pen,true)
		"globe":
			draw_arc(Vector2.ZERO,0.88,0,TAU,36,c,pen,true)
			line(Vector2.LEFT*0.9,Vector2.RIGHT*0.9,c,pen)
			var pts := PackedVector2Array()
			for i in 33:
				pts.append(Vector2.from_angle(i*TAU/32)*Vector2(0.41,0.87))
			draw_polyline(pts,c,pen,true)
		"sound":
			draw_colored_polygon(PackedVector2Array([Vector2(-0.9,-0.3),Vector2(-0.5,-0.3),Vector2(0,-0.84),Vector2(0,0.84),Vector2(-0.5,0.3),Vector2(-0.9,0.3)]),c)
			for radius in [0.48,0.86]:
				draw_arc(Vector2.ZERO,radius,-0.85,0.85,16,c,pen,true)
		"shield":
			draw_polyline(PackedVector2Array([Vector2(0,-0.9),Vector2(0.75,-0.62),Vector2(0.62,0.38),Vector2(0,0.92),Vector2(-0.62,0.38),Vector2(-0.75,-0.62),Vector2(0,-0.9)]),c,pen,true)
			star(Vector2.ZERO,0.44,c)
		"book":
			for d in [-1,1]:
				draw_polyline(PackedVector2Array([Vector2(0,-0.52),Vector2(0.88*d,-0.74),Vector2(0.88*d,0.53),Vector2(0,0.75),Vector2(0,-0.52)]),c,pen,true)
		_: star(Vector2.ZERO,1,c)
	draw_set_transform(Vector2.ZERO)

func hot(id:String) -> bool:
	return id in [_hover_id,_focus_id,_down] and id!=""

func hit(id:String,r:Rect2) -> void:
	hits[id]=r

func btn(id:String,r:Rect2,title:String,style:String="normal",glyph:String="")->void:
	var enabled := style!="disabled"
	if enabled:
		hit(id,r)
	var hover := enabled and hot(id)
	var primary := style=="gold"
	var active := style=="active"
	var rect := r.grow(-2.5) if _down==id and enabled else r
	var center := rect.get_center()
	var tint := NIGHT if primary else (CYAN if active or hover else WHITE)
	if not enabled:
		tint=Color(MUTED,0.55)
	var edge := Color("ffe8b4") if primary else (CYAN if active or hover else Color("45647c"))
	if primary:
		glow(center,minf(185,r.size.x*0.56),Color(GOLD,0.13 if not hover else 0.28))
		panel(rect.grow(3.5),Color("231b1bc9"),GOLD,16)
		panel(rect,Color("ffe4a8") if hover else Color("edbb68"),edge,14)
		line(rect.position+Vector2(4,1),Vector2(rect.end.x-16,rect.position.y+1),Color("fff5d2"),2)
	elif style!="ghost" or hover:
		panel(rect,Color("10425aee") if active or hover else Color("09182edf"),Color(edge,0.85 if enabled else 0.36),9)
		if active:
			line(rect.position,rect.position+Vector2(0,rect.size.y-9),CYAN,3)
	if glyph!="":
		icon(glyph,center if title=="" else Vector2(rect.position.x+31,center.y),minf(17,rect.size.y*0.27),tint if primary or active or hover else GOLD)
	if title!="":
		var pad := 20 if glyph!="" else 0
		tx(title,center+Vector2(pad,0),24 if primary else 20,tint,1,false,rect.size.x-20-pad*2)

func head(title:String,subtitle:String="")->void:
	btn("back",Rect2(42,28,60,60),"","normal","back")
	tx(title,Vector2(126,52 if subtitle!="" else 58),34,WHITE,0,true)
	tx(subtitle,Vector2(128,85),17,MUTED)
	line(Vector2(42,106),Vector2(size.x-42,106),Color(GOLD,0.38))
	star(Vector2(42,106),6)

func paint() -> void:
	pass

func entered() -> void:
	pass

func act(id:String) -> void:
	if id=="back":
		app.back()
	elif id in ["settings","profile","language"]:
		app.go(id)

func key(_event:InputEventKey) -> bool:
	return false

func _draw() -> void:
	hits.clear()
	paint()
	if _focus_id!="" and hits.has(_focus_id):
		draw_rect(hits[_focus_id].grow(4),CYAN,false,2,true)

func _at(p:Vector2) -> String:
	for id in hits:
		if hits[id].has_point(p):
			return id
	return ""

func _gui_input(event:InputEvent) -> void:
	if event is InputEventMagnifyGesture:
		if app.stage: app.stage.magnify(event.factor)
		return
	if event is InputEventScreenDrag or event is InputEventMouseMotion:
		if event is InputEventScreenDrag and _fingers.has(event.index):
			if _fingers.size()==2 and app.stage:
				var other:Vector2 = _fingers.values()[0] if _fingers.keys()[0]!=event.index else _fingers.values()[1]
				var old:float = other.distance_to(_fingers[event.index])
				if old>10: app.stage.magnify(clampf(other.distance_to(event.position)/old,0.75,1.33))
			_fingers[event.index]=event.position
		var id := _at(event.position)
		if id!=_hover_id and event is InputEventMouseMotion:
			_hover_id=id
			_focus_id=""
			queue_redraw()
		if _owner==(event.index if event is InputEventScreenDrag else -1):
			if _start.distance_to(event.position)>14: _dragged=true
			if app.stage and _down=="" and not _pinching:
				app.stage.spin(event.relative.x*0.012)
		return
	if not (event is InputEventMouseButton or event is InputEventScreenTouch):
		return
	var pointer := -1
	if event is InputEventMouseButton:
		if event.button_index!=MOUSE_BUTTON_LEFT:
			if event.pressed and app.stage and event.button_index in [MOUSE_BUTTON_WHEEL_UP,MOUSE_BUTTON_WHEEL_DOWN]:
				app.stage.magnify(1.1 if event.button_index==MOUSE_BUTTON_WHEEL_UP else 1/1.1)
			return
	else:
		pointer=event.index
		if event.pressed: _fingers[pointer]=event.position
		else: _fingers.erase(pointer)
		if _fingers.is_empty(): _pinching=false
	if event.pressed:
		if _owner!=-2:
			_pinching=true
			_dragged=true
			return
		_owner=pointer
		_start=event.position
		_down=_at(_start)
		_focus_id=""
		_dragged=false
		queue_redraw()
	elif _owner==pointer:
		var id := _down
		_owner=-2
		_down=""
		queue_redraw()
		if not event.canceled and not _dragged and id!="" and _at(event.position)==id:
			act(id)

func navigate(event:InputEventKey) -> void:
	if event.keycode==KEY_TAB and not hits.is_empty():
		var ids := hits.keys()
		var index := ids.find(_focus_id)
		_focus_id = ids[posmod(index+(-1 if event.shift_pressed else 1),ids.size())]
		queue_redraw()
	elif event.keycode in [KEY_ENTER,KEY_KP_ENTER,KEY_SPACE] and _focus_id!="" and hits.has(_focus_id):
		act(_focus_id)
	elif not key(event):
		match event.keycode:
			KEY_L:
				NfWords.cycle()
				app.prefs.save()
				app.refresh()
			KEY_ESCAPE,KEY_BACKSPACE: app.back()
			KEY_1,KEY_2:
				if app.route in ["main","select","lobby"]:
					app.choose(0 if event.keycode==KEY_1 else 1)
			KEY_LEFT,KEY_RIGHT:
				if app.stage: app.stage.spin(0.35 if event.keycode==KEY_LEFT else -0.35)
			KEY_EQUAL,KEY_MINUS:
				if app.stage: app.stage.magnify(1.1 if event.keycode==KEY_EQUAL else 1/1.1)

func _notification(what:int)->void:
	if what==NOTIFICATION_APPLICATION_FOCUS_OUT:
		_owner=-2
		_down=""
		_fingers.clear()
		_pinching=false
		queue_redraw()
