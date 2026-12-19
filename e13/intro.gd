extends "res://e13/ui.gd"
## This optional slot accepts the approved transparent studio lockup as-is.
## Until supplied, the studio reveal is typography only.
@export var studio_lockup: Texture2D
var chapter := ""
var leaving := false

func entered() -> void:
	chapter = app.route
	if chapter == "loading":
		_pose()

func _pose() -> void:
	app.preview(Vector2(size.x*0.706,size.y*0.45),minf(size.y*0.71,542))

func _can_leave() -> bool:
	return chapter != "loading" or (app.progress >= 1.0 and app.stage.ready_for_hero())

func _advance() -> void:
	if not leaving and _can_leave() and app.route == chapter:
		leaving = true
		match chapter:
			"splash": app.go("logo")
			"logo": app.go("loading")
			"loading": app.go("main")

func _process(_dt: float) -> void:
	if chapter == "" or leaving:
		return
	queue_redraw()
	var duration := 2.5 if chapter=="loading" else 1.9
	if app.age >= (0.6 if app.prefs.reduced else duration):
		_advance()

func act(id: String) -> void:
	if id=="skip":
		_advance()
	elif id=="retry":
		app._request()
	elif id=="main":
		app.go("main")
	else:
		super.act(id)

func key(event: InputEventKey) -> bool:
	if chapter=="loading" and app.failed:
		if event.keycode==KEY_ESCAPE:
			act("main")
		elif event.keycode in [KEY_ENTER,KEY_KP_ENTER,KEY_SPACE]:
			act("retry")
		return true
	if event.keycode in [KEY_ENTER,KEY_KP_ENTER,KEY_SPACE,KEY_ESCAPE]:
		_advance()
		return true
	return false

func _studio(p: Vector2, t: float) -> void:
	draw_rect(Rect2(Vector2.ZERO,size).grow(640),Color("040912"))
	var alpha := smoothstep(0.0,0.42,t)*(1-smoothstep(1.44,1.9,t))
	glow(p,390,Color("0d294b",0.42*alpha))
	if studio_lockup:
		var dims := studio_lockup.get_size()
		var extent := dims*minf(540/dims.x,232/dims.y)
		draw_texture_rect(studio_lockup,Rect2(p-extent/2,extent),false,Color(Color.WHITE,alpha))
	else:
		var rise := 14.0*(1-smoothstep(0,0.54,t))
		tx("N E O F R A M E",p+Vector2(0,-20+rise),52,Color(WHITE,alpha),1)
		tx("S   T   U   D   I   O",p+Vector2(0,43-rise),21,Color(CYAN,alpha),1)

func _logo(p: Vector2,t: float) -> void:
	draw_rect(Rect2(Vector2.ZERO,size).grow(640),Color("050e20ba"))
	var fade := smoothstep(0.0,0.4,t)*(1.0-smoothstep(1.59,1.9,t))
	var open := smoothstep(0.0,0.89,t)
	glow(p,365,Color("138db2",fade*0.29))
	for i in 8:
		var a := i*PI/4+t*0.11
		var radius := 154+29*open
		draw_arc(p,radius,a,a+open*0.739,26,Color(GOLD,fade*0.58),1.2,true)
		draw_arc(p,radius+11,a+0.092,a+open*0.63,26,Color(CYAN,fade*0.42),1.0,true)
		star(p+Vector2.from_angle(a)*radius,6,Color(WHITE,fade))
	for d in [-1,1]:
		var wing := Vector2(d,0)
		var edge := p+wing*336*open
		line(p+wing*259*open,edge,Color(GOLD,fade))
		star(edge,10,Color(GOLD,fade))
		star(p+Vector2(0,d*134),17,Color(GOLD,fade))
	glow(p,224,Color(NIGHT,fade))
	tx("NEXUS",p+Vector2(0,-27-32*(1-open)),118,Color(WHITE,fade),1,true)
	tx("S  A  G  A",p+Vector2(0,69+22*(1-open)),53,Color(GOLD,fade),1,true)
	var glint := p+Vector2(480*smoothstep(0.54,1.62,t)-240,37)
	var light := sin(PI*smoothstep(0.54,1.62,t))
	glow(glint,51,Color(CYAN,light*0.55))
	if light > 0.01:
		star(glint,19*light,Color(WHITE,light))

func _loading() -> void:
	_pose()
	var dark := Color("050e20f2")
	var clear := Color(NIGHT,0)
	var w := size.x
	var h := size.y
	draw_polygon([Vector2(-320,-320),Vector2(w*0.37,-320),Vector2(w*0.37,h+320),Vector2(-320,h+320)],[NIGHT,dark,dark,NIGHT])
	draw_polygon([Vector2(w*0.37,-320),Vector2(w*0.64,-320),Vector2(w*0.64,h+320),Vector2(w*0.37,h+320)],[dark,clear,clear,dark])
	var tiger: bool = app.hero == 0
	var accent := CYAN if tiger else PINK
	var p := Vector2(w*0.08,h*0.42)
	var x := p.x
	var limit := w*0.4
	tx("N E X U S   S A G A",p+Vector2(0,-130),18,GOLD,0,true)
	tx(NfWords.get_text("hana" if tiger else "marisa").to_upper(),p+Vector2(-4,-42),82,WHITE,0,true,limit)
	tx(NfWords.get_text("tiger" if tiger else "trickster"),p+Vector2(0,31),27,accent)
	line(p+Vector2(0,84),p+Vector2(240,84),Color(GOLD,0.52))
	star(p+Vector2(248,84),7,GOLD)
	if tiger:
		tx(l("Di sebalik topeng, Hana mendengar","Behind the mask, Hana hears","仮面の奥で、ハナは耳を澄ます。"),p+Vector2(0,136),23,WHITE,0,false,limit)
		tx(l("denyut kristal di bawah kakinya.","the crystal beating beneath her feet.","足元に響くのはクリスタルの鼓動。"),p+Vector2(0,172),23,WHITE,0,false,limit)
	else:
		tx(l("Satu bayang terpantul di cermin.","One shadow moves in the mirror.","鏡に映る影は一つ。"),p+Vector2(0,136),23,WHITE,0,false,limit)
		tx(l("Dua suara ketawa menyahut.","Two voices laugh in reply.","笑い声が二つ、こだまする。"),p+Vector2(0,172),23,WHITE,0,false,limit)
	var bar := h-77
	if app.failed:
		tx(l("Arena gagal dimuatkan","Could not load the arena","アリーナの読み込みに失敗しました"),Vector2(x,bar-51),22,WHITE)
		btn("retry",Rect2(x,bar-15,213,55),l("Cuba lagi","Retry","再試行"),"gold")
		btn("main",Rect2(x+240,bar-15,196,55),l("Menu utama","Main menu","メインメニュー"))
		return
	var amount := clampf(app.progress,0,1)
	# Ease towards verified progress. Never report completion before the resource is ready.
	if not app.prefs.reduced:
		amount = minf(amount, smoothstep(0.0,1.12,app.age))
	var end := Vector2(x+(w-2*x)*amount,bar)
	line(Vector2(x,bar),Vector2(w-x,bar),Color(MUTED,0.43),3)
	if amount>0:
		line(Vector2(x,bar),end,GOLD,3)
	glow(end,27,Color(GOLD,0.38))
	star(end,10,WHITE)
	var description := l("Memuatkan","Loading","読み込み中") if amount<1 else l("Sedia","Ready","準備完了")
	tx(description+"   %d%%"%floori(amount*100),Vector2(w-x,bar+32),18,GOLD,2)
	tx(NfWords.get_text("goal"),Vector2(x,bar+32),18,MUTED,0,false,w*0.62)

func paint() -> void:
	var t: float = 1.0 if app.prefs.reduced else app.age
	match chapter:
		"splash": _studio(size*0.5,t)
		"logo": _logo(size*0.5,t)
		"loading": _loading()
	if _can_leave():
		hit("skip",Rect2(Vector2.ZERO,size))
