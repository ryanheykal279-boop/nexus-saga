extends "res://e13/ui.gd"
## The tactical diagram and match share the same field coordinates.
const FIELD := preload("res://e12/field.gd")
const PORTRAITS := [preload("res://e13/portraits/hana.png"),preload("res://e13/portraits/marisa.png")]
var field := FIELD.new()

func act(id:String) -> void:
	match id:
		"select","lobby","mode","detail","skills","skins": app.go(id)
		"play": app.go("lobby")
		"hero0","hero1": app.choose(int(id.right(1)))
		"auto","manual":
			app.prefs.auto_aim=id=="auto"
			queue_redraw()
		"next": app.go("prep")
		"start": app.go("match")
		_: super.act(id)

func key(event:InputEventKey)->bool:
	match event.keycode:
		KEY_ENTER,KEY_KP_ENTER,KEY_SPACE:
			act({"main":"play","mode":"next","prep":"start"}[app.route])
		KEY_H: act("select")
		KEY_C: act("settings")
		KEY_T: act("manual" if app.prefs.auto_aim else "auto")
		_: return false
	return true

func paint() -> void:
	if app.route=="main": _main()
	else: _briefing(app.route=="prep")

func _main() -> void:
	var w:=size.x
	var h:=size.y
	var i:int=app.hero
	var tint:=CYAN if i==0 else PINK
	var y:=h*0.49
	app.preview(Vector2(w*0.575,y),minf(550+(h-720)*0.53,h-140))
	var shade:=Color(NIGHT,0.88)
	var clear:=Color(NIGHT,0)
	draw_polygon(PackedVector2Array([Vector2.ZERO,Vector2(w*0.51,0),Vector2(w*0.43,h),Vector2(0,h)]),PackedColorArray([shade,clear,clear,shade]))
	glow(Vector2(170,y),370,Color(NIGHT,0.63))
	var pad:=maxf(56,w*0.054)
	var baseline:=h-92
	# Compass cross and wordmark, separate from the interchangeable studio mark.
	star(Vector2(pad,59),19)
	star(Vector2(pad,59),8,WHITE)
	tx("NEXUS SAGA",Vector2(pad+34,57),30,WHITE,0,true)
	line(Vector2(pad-14,102),Vector2(pad+293,102),Color(GOLD,0.55))
	star(Vector2(pad+302,102),5)
	btn("profile",Rect2(w-415,30,157,58),l("Profil","Profile","プロフィール"),"ghost","person")
	btn("language",Rect2(w-249,30,121,58),NfWords.LANGUAGES[NfWords.language],"ghost","globe")
	btn("settings",Rect2(w-115,30,62,58),"","ghost","gear")
	var tag:=l("BARISAN HERO","HERO ROSTER","ヒーロー一覧")
	tx(tag,Vector2(pad,y-129),17,GOLD)
	star(Vector2(pad+190,y-129),5)
	line(Vector2(pad+201,y-129),Vector2(pad+306,y-129),Color(GOLD,0.6))
	tx("HANA" if i==0 else "MARISA",Vector2(pad-4,y-64),78,WHITE,0,true,395)
	tx(l("Keikhlasan","Sincerity","誠実") if i==0 else l("Pengutus Muslihat","Herald of Deception","欺きの使者"),Vector2(pad+1,y+1),30,tint,0,true,386)
	var subtitle:=NfWords.get_text("tiger" if i==0 else "trickster")
	tx(subtitle,Vector2(pad+1,y+51),21,WHITE)
	btn("detail",Rect2(pad,y+92,201,59),l("Butiran","Details","詳細"),"normal","book")
	btn("skins",Rect2(pad+214,y+92,176,59),l("Kostum","Skins","衣装"),"ghost","eye")
	for slot in 2:
		var at:=Vector2(w-105,y-65+slot*124)
		var id:="hero"+str(slot)
		var c:=CYAN if slot==0 else PINK
		var active:bool=slot==app.hero
		var card:=Rect2(at-Vector2(47,48),Vector2(94,96))
		hit(id,card.grow(6))
		if active: glow(at,98,Color(c,0.27))
		panel(card,Color("142e4b") if active else INK,c if active or hot(id) else Color(MUTED,0.6),16)
		draw_texture_rect(PORTRAITS[slot],card.grow(-3),false,Color.WHITE if active or hot(id) else Color("98aac1"))
		if active:
			star(at+Vector2.LEFT*57,10,c)
			line(card.position,card.end-Vector2(94,16),c,3)
	btn("select",Rect2(pad-4,baseline-29,221,64),l("Pilih Hero","Hero Select","ヒーロー選択"),"normal","person")
	btn("mode",Rect2(pad+232,baseline-29,191,64),l("Mod","Mode","モード"),"ghost","shield")
	btn("play",Rect2(w-370,baseline-37,298,76),l("Main","Play","出撃"),"gold","play")
	tx(l("Solo   /   Tiga lorong","Solo   /   Three lanes","ソロ   /   3レーン"),Vector2(w-220,baseline-64),18,WHITE,1)

func _map(center:Vector2,k:float) -> void:
	glow(center,404,Color("061831d9"))
	for radius in [176,210,221]:
		draw_arc(center,radius,0,TAU,108,Color(GOLD,0.21),1.4,true)
	for s in [-1,1]:
		var a:=center+Vector2(s*274,-153)
		var b:=center+Vector2(s*274,153)
		line(a,b,Color(GOLD,0.4))
		star(a,6)
		star(b,6)
		star(center+Vector2(s*222,0),14)
	line(center-Vector2(0,154),center+Vector2(0,154),Color("1282ab80"),34)
	line(center-Vector2(0,154),center+Vector2(0,154),Color(CYAN,0.8),2)
	for wall in field.walls:
		var box:=Rect2(center+wall.position*k,wall.size*k)
		panel(box,Color("1b4856"),Color("41767c"),3)
	for route in field.lanes:
		var pts:=PackedVector2Array()
		for point in route: pts.append(center+point*k)
		draw_polyline(pts,Color("293852"),16,true)
		draw_polyline(pts,Color("aa9776"),5,true)
		draw_polyline(pts,WHITE,1.4,true)
	for camp in field.camps:
		var pos:Vector2=center+camp[0]*k
		draw_circle(pos,11,NIGHT)
		star(pos,12 if camp[1]=="guardian" else 8,GOLD if camp[1]=="guardian" else MUTED)
	for s in [-1,1]:
		var c:=CYAN if s==-1 else Color("ff737a")
		for n in [-1,0,1]:
			var p:=center+Vector2(s*18,n*22)*k
			draw_circle(p,10,NIGHT)
			draw_circle(p,7,c)
		var at:=center+Vector2(s*35,0)*k
		glow(at,82,Color(c,0.65))
		draw_circle(at,27,NIGHT)
		draw_arc(at,27,0,TAU,36,c,2,true)
		star(at,23,c)
		star(at,9,WHITE)

func _briefing(prep:bool) -> void:
	head(l("Persediaan","Match Preparation","出撃準備") if prep else l("Mod Perlawanan","Match Mode","対戦モード"),l("Solo   /   Luar talian","Solo   /   Offline","ソロ   /   オフライン"))
	btn("settings",Rect2(size.x-110,30,61,58),"","ghost","gear")
	var anchor:=(size-Vector2(1280,720))*0.5
	var center:=anchor+Vector2(354,381)
	_map(center,6.1)
	tx("AZURE",center+Vector2(-202,193),20,CYAN,1,true)
	tx("CRIMSON",center+Vector2(202,193),20,Color("ff9e9e"),1,true)
	tx(l("Tiga lorong","Three lanes","3レーン"),center+Vector2(0,247),19,MUTED,1)
	var pos:=anchor+Vector2(673,140)
	var w:=529
	panel(Rect2(pos,Vector2(w,416)),Color("07162bea"),Color("776a54"),19)
	line(pos,pos+Vector2(130,0),GOLD,2)
	var p:=pos+Vector2(31,41)
	tx(l("PERTEMPURAN SOLO","SOLO BATTLE","ソロ対戦"),p,17,GOLD)
	tx(l("Pertemuan","Confluence","合流の地"),p+Vector2(0,49),40,WHITE,0,true)
	tx(l("Mara bersama minion. Musnahkan teras merah.","Advance with minions. Break the red core.","ミニオンと進み、赤いコアを破壊しよう。"),p+Vector2(0,105),18,MUTED,0,false,468)
	line(p+Vector2(0,134),p+Vector2(464,134),Color(GOLD,0.42))
	var automatic:bool=app.prefs.auto_aim
	if not prep:
		tx(l("Bidikan awal","Starting aim","照準方式"),p+Vector2(0,172),22,WHITE)
		for i in 2:
			var active:=automatic==(i==0)
			btn("auto" if i==0 else "manual",Rect2(p+Vector2(i*238,202),Vector2(224,65)),l("Automatik","Auto","オート") if i==0 else l("Manual","Manual","手動"),"active" if active else "normal","check" if active else "")
		tx(l("Ketik untuk memilih sasaran berhampiran.","Tap to aim at a nearby target.","タップで近くの敵を狙います。") if automatic else l("Seret untuk membidik dan lepas untuk guna.","Drag to aim. Release to cast.","ドラッグで狙い、離して発動。"),p+Vector2(0,310),18,MUTED,0,false,464)
	else:
		var r:=Rect2(p+Vector2(0,165),Vector2(118,118))
		panel(r,INK,CYAN if app.hero==0 else PINK)
		draw_texture_rect(PORTRAITS[app.hero],r.grow(-3),false)
		tx("HANA" if app.hero==0 else "MARISA",p+Vector2(143,193),28,WHITE,0,true)
		tx("Azure   /   "+(l("Automatik","Auto","オート") if automatic else l("Manual","Manual","手動")),p+Vector2(143,239),21,CYAN)
		btn("select",Rect2(p+Vector2(0,303),Vector2(462,52)),l("Tukar hero","Change hero","ヒーロー変更"),"normal","person")
	var available:bool=not prep or app.progress>=1 or app.failed
	var caption:=l("Seterusnya","Continue","次へ")
	if prep:
		caption=l("Mula perlawanan","Start match","対戦開始") if available else l("Memuatkan","Loading","ロード中")
		if app.failed: caption=l("Cuba semula","Retry","再試行")
	btn("start" if prep else "next",Rect2(pos+Vector2(2,452),Vector2(w-4,74)),caption,"gold" if available else "disabled","play" if prep else "forward")
