// build.mjs prepends T, ICONS and ART. The sandbox has no network access.
const prefix = "NEXUS SAGA / E13 / ";
const key = "neoframe_e13";
const officialKey = "2rMUjBlzoOB57f5r7WCuO0";
const pageName = "NEXUS SAGA   /   E13";
const W = T.layout.width, H = T.layout.height;
const styles = {}, images = {}, masters = {}, screens = {}, links = [];
const pending = [];
const heroes = [
  {name:"Hana", title:"Harimau Malaya", tone:"cyan", bg:"azure", emblem:"tide",
    kit:[
      ["pulse","Denyut","45 MP   ·   4 s","400 kerosakan dalam radius 2.8 m."],
      ["step","Langkah","30 MP   ·   3 s","Meluru sehingga 3.8 m dalam 0.2 saat."],
      ["restore","Pulih","85 MP   ·   9 s","Pulihkan sehingga 310 HP sendiri."]
    ]},
  {name:"Marisa", title:"Badut Muslihat", tone:"pink", bg:"plum", emblem:"mask",
    kit:[
      ["crown","Perangkap Tersembunyi","0 MP   ·   8 s","Letupan menambah satu tanda dan memeningkan musuh."],
      ["cards","Dinamit Berpecah","40 MP   ·   6 s","Tiga kad meletup bersama untuk 400 kerosakan."],
      ["mirror","Muslihat Cermin","60 MP   ·   12 s","Meluru dan tinggalkan klon yang meletup selepas 4 saat."],
      ["horn","Tanduk Malapetaka","150 MP   ·   45 s","900 kerosakan dan dua tanda selepas 0.55 saat."]
    ]}
];

function rgb(token) {
  const n = parseInt(T.color[token].slice(1), 16);
  return {r:(n >> 16) / 255, g:((n >> 8) & 255) / 255, b:(n & 255) / 255};
}
function rgba(token, a) { return Object.assign(rgb(token), {a}); }
/** @returns {SolidPaint} */
function solid(token, opacity = 1) { return {type:"SOLID", color:rgb(token), opacity}; }
/** @returns {GradientPaint} */
function gradient(a, b, start = 1, end = 1, vertical = true) {
  return {type:"GRADIENT_LINEAR", gradientTransform:vertical ? [[0,1,0],[-1,0,1]] : [[1,0,0],[0,1,0]],
    gradientStops:[{position:0,color:rgba(a,start)},{position:1,color:rgba(b,end)}]};
}
async function loadFace(options) {
  for (const family of options) {
    const font = {family,style:T.font.weight};
    try { await figma.loadFontAsync(font); return font; } catch (_) { /* next available family */ }
  }
  throw Error("Enable Inter Bold or a Noto family in Figma.");
}
function installStyles(faces) {
  for (const token of Object.keys(T.color)) {
    const s = figma.createPaintStyle();
    s.name = prefix + "Color / " + token;
    s.paints = [solid(token)];
    styles[token] = s;
  }
  for (const token of Object.keys(T.type)) {
    const t = T.type[token], s = figma.createTextStyle();
    s.name = prefix + "Type / " + token;
    s.fontName = faces[t.face];
    s.fontSize = t.size;
    s.lineHeight = {unit:"PIXELS",value:t.height};
    s.letterSpacing = {unit:"PIXELS",value:t.tracking};
    styles[token] = s;
  }
  for (const token of Object.keys(T.elevation)) {
    const e = T.elevation[token], s = figma.createEffectStyle();
    s.name = prefix + "Elevation / " + token;
    s.effects = [{type:"DROP_SHADOW",color:rgba(e.color,e.alpha),radius:e.blur,
      offset:{x:0,y:e.y},visible:true,blendMode:"NORMAL"}];
    styles[token] = s;
  }
}
function place(parent, n, name, x, y, w, h) {
  parent.appendChild(n);
  n.name = name;
  n.resize(w,h);
  n.x = x; n.y = y;
  return n;
}
function paint(n, color, edge, radius = 0) {
  n.fills = !color ? [] : [typeof color === "string" ? solid(color) : color];
  if (color && typeof color === "string") pending.push(() => n.setFillStyleIdAsync(styles[color].id));
  if (edge) {
    n.strokes = [solid(edge)];
    n.strokeAlign = "INSIDE";
    n.strokeWeight = T.stroke.edge;
    pending.push(() => n.setStrokeStyleIdAsync(styles[edge].id));
  }
  if (radius) n.cornerRadius = radius;
  return n;
}
function elevate(n, token) { pending.push(() => n.setEffectStyleIdAsync(styles[token].id)); }
async function bindStyles() {
  // Resolve style bindings on the components before instancing their children.
  while (pending.length) await Promise.all(pending.splice(0,80).map(f => f()));
}
/** @param {string | Paint} color */
function frame(p, name, x, y, w, h, color = "", edge = "", radius = 0) {
  const n = place(p, figma.createFrame(), name, x,y,w,h);
  n.clipsContent = true;
  return paint(n,color,edge,radius);
}
function box(p, name, x,y,w,h, color, edge = "", radius = 0) {
  return paint(place(p,figma.createRectangle(),name,x,y,w,h),color,edge,radius);
}
function circle(p, name, cx,cy,r, color, edge = "", weight = 1) {
  const c = paint(place(p,figma.createEllipse(),name,cx-r,cy-r,2*r,2*r),color,edge);
  c.strokeWeight = weight;
  return c;
}
/** @param {TextNode["textAlignHorizontal"]} align */
function label(p, value, x,y,w, token = "body", color = "ivory", align = "LEFT") {
  const t = T.type[token], s = styles[token];
  const n = figma.createText();
  p.appendChild(n);
  n.name = "Text / " + value.split("\n")[0];
  n.fontName = s.fontName;
  n.fontSize = t.size;
  n.lineHeight = s.lineHeight;
  n.letterSpacing = s.letterSpacing;
  n.characters = value;
  n.textAutoResize = "HEIGHT";
  n.resize(w,t.height);
  n.textAlignHorizontal = align;
  n.x = x; n.y = y;
  pending.push(() => n.setTextStyleIdAsync(s.id));
  return paint(n,color);
}
function center(p, text, y, size, color = "ivory") {
  return label(p,text,0,y,p.width,size,color,"CENTER");
}
function art(p, name, x,y,w,h, mode = "FILL") {
  return box(p,"Swap / " + name,x,y,w,h,{type:"IMAGE",scaleMode:mode,imageHash:images[name]});
}
function glyph(p, icon, x,y,size) {
  const n = figma.createNodeFromSvg(ICONS[icon]);
  p.appendChild(n);
  n.name = "Glyph / " + icon;
  n.rescale(size / n.width);
  n.x = x; n.y = y;
  return n;
}
function star(p, x,y,r, color = "gold") {
  const n = place(p,figma.createStar(),"Needle star",x-r,y-r,2*r,2*r);
  n.pointCount = 4;
  n.innerRadius = 0.19;
  return paint(n,color);
}
function thread(p, x,y,w) {
  box(p,"Filigree",x,y,w,1,gradient("gold","gold",0.8,0.08,false));
  star(p,x,y,7);
}
/** @param {string | Paint} color */
function master(p,name,x,y,w,h,color = "",edge = "",radius = 0) {
  const n = place(p,figma.createComponent(),name,x,y,w,h);
  n.clipsContent = true;
  masters[name] = n;
  return paint(n,color,edge,radius);
}
function use(p,name,x,y,w = 0) {
  const m = masters[name], n = m.createInstance();
  p.appendChild(n);
  if (w) n.rescale(w / m.width);
  n.x = x; n.y = y;
  return n;
}
function to(n, target, motion = "page") {
  links.push({n,target,motion});
  return n;
}
function button(p, text, x,y,target, kind = "Normal") {
  const b = use(p,"Button / " + kind,x,y);
  const t = b.findOne(c => c.type === "TEXT");
  if (!t || t.type !== "TEXT") throw Error("Missing button label");
  t.characters = text;
  return to(b,target);
}
function bar(p,x,y,w,f,color) {
  box(p,"Track",x,y,w,8,"steel","",T.radius.track);
  box(p,"Fill",x,y,w*f,8,color,"",T.radius.track);
}
function components(page) {
  const shelf = frame(page,"02   /   Components",0,-1320,2600,1180,"night");
  shelf.setPluginData(key,"board");
  label(shelf,"02    /    COMPONENTS",48,38,480,"eyebrow","gold");
  const states = [
    ["Gold","champagne","gold","night"],["Normal","ink","line","ivory"],
    ["Active","azure","cyan","ivory"],["Ghost","","","muted"],
    ["Pressed","bronze","gold","night"],["Disabled","ink","line","muted"]
  ];
  states.forEach(([name,fill,edge,fg],i) => {
    const b = master(shelf,"Button / " + name,48 + (i%3)*268,100 + Math.floor(i/3)*88,
      244,64,i === 0 ? gradient("champagne","gold") : fill,edge,T.radius.control);
    center(b,name,16,"action",fg);
    if (i === 0) {
      star(b,22,32,8,"bronze"); star(b,222,32,8,"bronze");
      elevate(b,"floating");
    }
    if (i === 5) b.opacity = 0.55;
  });
  const panel = master(shelf,"Panel / Glass",48,300,536,460,gradient("steel","ink"),"line",T.radius.panel);
  thread(panel,24,10,480);
  elevate(panel,"floating");
  const modal = master(shelf,"Modal / Pause",610,300,390,460,"ink","gold",T.radius.modal);
  center(modal,"NEXUS SAGA",38,"eyebrow","gold");
  center(modal,"Jeda",74,"title");
  elevate(modal,"modal");
  const loading = master(shelf,"Progress / Loading",48,810,700,70);
  label(loading,"Memuatkan arena",0,0,480,"caption","muted");
  label(loading,"72%",570,0,130,"caption","gold","RIGHT");
  bar(loading,0,42,700,0.72,"gold");
  star(loading,504,46,13,"ivory");
  const mark = master(shelf,"Brand / Studio mark",48,906,700,200);
  if (images.Studio) art(mark,"Studio",0,0,700,200,"FIT");
  else {
    box(mark,"Swap / Approved studio mark",0,0,700,200,"");
    center(mark,"NEOFRAME STUDIO",66,"title");
  }
  const orbit = master(shelf,"Stage / Halo",1050,450,660,660);
  [320,296,290,222,210].forEach((r,i) => {
    const ring = circle(orbit,"Orbit",330,330,r,"",i === 1 ? "gold" : "cyan");
    ring.opacity = i === 1 ? 0.42 : 0.2;
    if (!i) ring.dashPattern = [2,8];
  });
  for (let i = 0; i < 24; i++) {
    const a = 2*Math.PI*i/24;
    star(orbit,330 + 296*Math.cos(a),330 + 296*Math.sin(a),i%3 ? 4 : 18,i%3 ? "cyan":"gold");
  }
  const sky = master(shelf,"Stage / Night",1780,430,720,405,gradient("night","steel"));
  for (let i = 0; i < 61; i++) {
    star(sky,8+(i*457)%700,6+(i*i*313)%390,i%5 ? 1.5:4,i%3 ? "ivory":"gold").opacity = i%5 ? 0.4:0.8;
  }
  for (const [k,hero] of heroes.entries()) {
    const card = master(shelf,"Card / " + hero.name,1020+340*k,75,312,348,gradient(hero.bg,"night"),hero.tone,T.radius.panel);
    circle(card,"Orbit",156,142,126,"",hero.tone).opacity = 0.48;
    art(card,hero.name,20,4,272,272);
    box(card,"Scrim",0,162,312,186,gradient("night","night",0,1));
    box(card,"Foot",0,276,312,72,"night");
    center(card,hero.name,242,"section");
    center(card,hero.title,298,"body",hero.tone);
  }
  const map = master(shelf,"HUD / Minimap",1768,864,224,152,"ink","gold",16);
  art(map,"Arena",2,2,220,148).opacity = 0.72;
  circle(map,"Hero",81,76,6,"health","night",2);
  [34,190].forEach((x,i) => star(map,x,76,12,i?"danger":"cyan"));
  const joystick = master(shelf,"HUD / Joystick",2040,864,212,212,solid("ink",0.42),"line",106);
  circle(joystick,"Travel",106,106,86,"","cyan").opacity = 0.55;
  circle(joystick,"Thumb",106,106,44,gradient("steel","ink"),"gold",2);
  star(joystick,106,106,19);
  const skills = [
    ["Ready","pulse","cyan"],["Aiming","pulse","cyan"],["Cooldown","pulse","muted"],
    ["Low mana","pulse","danger"],["Disabled","pulse","line"],["Ultimate","horn","gold"]
  ];
  skills.forEach(([name,icon,edge],i) => {
    const x = 1740 + i*138;
    const c = master(shelf,"Skill / " + name,x,94,94,94,gradient("azure","ink"),edge,47);
    glyph(c,icon,15,15,64);
    if (i===1) { c.strokeWeight = 4; elevate(c,"charged"); }
    if (i===2 || i===3) {
      circle(c,"Veil",47,47,45,solid("deep",0.78));
      center(c,i===2?"3.2":"MP",31,"action",i===2?"ivory":"danger");
    }
    if (i===4) c.opacity = 0.4;
    label(shelf,name,x-20,199,134,"caption","muted","CENTER");
  });
  for (const [i,icon] of Object.keys(ICONS).entries()) {
    const c = master(shelf,"Action / " + icon,1730+i*94,290,88,88,gradient(i<2?"bronze":i<6?"plum":"azure","ink"),"gold",44);
    glyph(c,icon,14,14,60);
  }
}

function screen(page, id, name, col, row, sky = true) {
  const p = frame(page,"03   /   " + name,col*(W+128),row*(H+152),W,H,"night");
  p.setPluginData(key,"screen");
  screens[id] = p;
  if (sky) use(p,"Stage / Night",0,0,W);
  const safe = box(p,"Guide / Content margin after OS insets",42,30,W-84,H-60,"","cyan");
  safe.visible = false;
  safe.locked = true;
  return p;
}
function head(p,title,target) {
  const back = frame(p,"Back",42,30,60,60,"ink","line",10);
  center(back,"‹",4,"section","gold");
  to(back,target);
  label(p,title,126,32,860,"section");
  label(p,"NEXUS SAGA",980,42,256,"eyebrow","gold","RIGHT");
  thread(p,42,106,W-84);
}
function portrait(p,hero,cx,cy,w) {
  use(p,"Stage / Halo",cx-w*0.63,cy-w*0.63,w*1.26);
  const pic = frame(p,"Portrait / " + hero.name,cx-w/2,cy-w/2,w,w,gradient(hero.bg,"night"),hero.tone,w/2);
  art(pic,hero.name,0,0,w,w);
}
function start(page) {
  const splash = screen(page,"splash","Splash",0,0,false);
  use(splash,"Brand / Studio mark",290,260);
  center(splash,"Ketik untuk mula",608,"body","gold");
  to(splash,"loading","intro");
  const logo = screen(page,"logo","Logo",1,0);
  use(logo,"Stage / Halo",310,30);
  center(logo,"NEOFRAME STUDIO",236,"eyebrow","gold");
  center(logo,"NEXUS",256,"display");
  center(logo,"S  A  G  A",361,"title","gold");
  button(logo,"Teruskan",518,490,"loading","Gold");
  const loading = screen(page,"loading","Loading",2,0);
  portrait(loading,heroes[0],904,330,464);
  label(loading,"NEXUS SAGA",102,152,430,"eyebrow","gold");
  label(loading,"HANA",98,201,444,"display");
  label(loading,"Harimau Malaya",102,306,478,"section","cyan");
  thread(loading,102,387,320);
  label(loading,"Di sebalik topeng, Hana mendengar\ndenyut kristal di bawah kakinya.",102,427,528,"action","ivory");
  use(loading,"Progress / Loading",102,580);
  to(loading,"main","intro");
  const main = screen(page,"main","Main Menu",3,0);
  portrait(main,heroes[0],746,344,458);
  star(main,72,57,19);
  thread(main,60,104,358);
  to(label(main,"NEXUS SAGA",107,32,422,"section"),"logo","intro");
  button(main,"Profil",506,25,"profile","Ghost");
  button(main,"Bahasa",750,25,"language","Ghost");
  button(main,"Tetapan",994,25,"settings","Ghost");
  label(main,"BARISAN HERO",72,198,412,"eyebrow","gold");
  label(main,"HANA",68,232,416,"display");
  label(main,"Keikhlasan",72,340,400,"section","cyan");
  label(main,"Harimau Malaya",72,393,400,"body");
  button(main,"Butiran",70,455,"detail0");
  button(main,"Kostum",320,455,"skins0","Ghost");
  heroes.forEach((h,i) => {
    const tile = frame(main,h.name,1120,215+124*i,94,96,"ink",i?"line":"cyan",16);
    art(tile,h.name,2,2,90,90);
    to(tile,"lobby"+i);
  });
  button(main,"Pilih Hero",70,599,"select");
  button(main,"Mod",314,599,"mode0","Ghost");
  button(main,"Main",961,599,"lobby0","Gold");
  label(main,"Solo   /   Tiga lorong",954,552,258,"body","ivory","CENTER");
  const select = screen(page,"select","Hero Select",4,0);
  head(select,"Pilih Hero","main");
  label(select,"SENARAI HERO",74,217,322,"eyebrow","cyan");
  label(select,"02",68,258,306,"display");
  thread(select,78,397,282);
  box(select,"Search",76,431,312,54,"ink","line",10);
  label(select,"Cari hero",96,443,270,"body","muted");
  label(select,"Semua peranan\nSemua dunia",76,512,312,"action","muted");
  heroes.forEach((h,i) => {
    const x = 484 + i*380;
    to(use(select,"Card / " + h.name,x,166),"lobby"+i);
    button(select,"Pilih " + h.name,x+34,555,"lobby"+i,"Gold");
  });
}

function heroRoute(page, hero, i) {
  const name = hero.name, row = 1+i*2;
  function scene(id,title,col,offset = 0,sky = true) {
    return screen(page,id+i,title+"   /   "+name,col,row+offset,sky);
  }
  const lobby = scene("lobby","Hero Lobby",0);
  head(lobby,"Lobi Hero","select");
  portrait(lobby,hero,365,410,442);
  label(lobby,hero.title.toUpperCase(),720,192,470,"eyebrow",hero.tone);
  label(lobby,name,714,223,490,"display");
  thread(lobby,720,348,460);
  hero.kit.forEach(([icon],j) => to(use(lobby,"Action / "+icon,720+106*j,389,72),"skills"+i));
  button(lobby,"Butiran hero",720,505,"detail"+i);
  button(lobby,"Kostum",982,505,"skins"+i);
  button(lobby,"Main",982,596,"mode"+i,"Gold");

  const detail = scene("detail","Hero Detail",1);
  head(detail,"Butiran Hero","lobby"+i);
  portrait(detail,hero,345,408,446);
  use(detail,"Panel / Glass",666,167);
  label(detail,hero.title.toUpperCase(),708,218,448,"eyebrow",hero.tone);
  label(detail,name,706,254,454,"title");
  const specs = [
    ["Peranan",i?"Ahli sihir":"Pejuang"],["Dunia",i?"Belum ditetap":"Alterra Saga"],
    ["Kesukaran",i?"3 / 3":"1 / 3"],["HP   /   MP","1,200   /   500"]
  ];
  specs.forEach(([key,value],j) => {
    label(detail,key,708,342+j*40,174,"body","muted");
    label(detail,value,888,342+j*40,272,"body","ivory","RIGHT");
  });
  button(detail,"Kemahiran",708,531,"skills"+i,"Gold");
  const skills = scene("skills","Skills & Passive",2);
  head(skills,"Kemahiran   /   " + name,"lobby"+i);
  portrait(skills,hero,267,332,292);
  label(skills,"PASIF",68,530,398,"eyebrow","gold","CENTER");
  label(skills,i?"Topeng Dusta":"Tiada pasif khas",68,560,398,"action","ivory","CENTER");
  if (i) label(skills,"Dua tanda memperlahankan musuh.\nTiga tanda mendedahkan mereka.",60,605,414,"caption","muted","CENTER");
  hero.kit.forEach(([icon,title,cost,desc],j) => {
    const tile = frame(skills,"Skill / "+title,500,145+j*134,736,116,"ink","line",16);
    use(tile,"Action / "+icon,22,20,76);
    label(tile,title,122,20,387,"action",hero.tone);
    label(tile,cost,512,24,194,"caption","gold","RIGHT");
    label(tile,desc,122,62,600,"body");
  });
  const skin = scene("skins","Skin Showcase",3);
  head(skin,"Kostum   /   " + name,"lobby"+i);
  portrait(skin,hero,640,356,382);
  center(skin,"Kostum asal",604,"section");
  center(skin,"01   /   01",656,"eyebrow","gold");
  const mode = scene("mode","Mode Selection",4);
  head(mode,"Pilih Mod","lobby"+i);
  const tile = frame(mode,"Mode / Solo",74,176,640,400,"ink","gold",16);
  art(tile,"Arena",0,0,640,400);
  to(tile,"prep"+i);
  label(mode,"LUAR TALIAN",792,230,404,"eyebrow","cyan");
  label(mode,"Pertemuan",790,272,450,"title");
  label(mode,"Mara melalui tiga lorong bersama\nminion dan musnahkan kristal merah.",792,355,422,"body","muted");
  label(mode,"Bidikan awal    /    Automatik",792,454,438,"body","cyan");
  button(mode,"Seterusnya",792,532,"prep"+i,"Gold");

  const prep = scene("prep","Match Preparation",0,1);
  head(prep,"Persediaan Perlawanan","mode"+i);
  use(prep,"Card / "+name,104,220);
  label(prep,"ARENA SOLO    /    LUAR TALIAN",526,191,588,"eyebrow","gold");
  label(prep,"Pertahankan kristal biru",524,230,660,"section");
  thread(prep,526,309,628);
  ["Seret kayu ria kiri untuk bergerak.","Tahan butang serang untuk menyerang.","Seret kemahiran dan lepas untuk menggunakannya."].forEach((s,j) => {
    star(prep,531,365+j*53,9,"cyan");
    label(prep,s,556,349+j*53,650,"body");
  });
  button(prep,"Tukar hero",650,552,"select");
  button(prep,"Mula perlawanan",926,552,"match"+i,"Gold");
  const hud = scene("match","Match HUD",1,1,false);
  art(hud,"Arena",0,0,W,H).opacity = 0.84;
  const map = use(hud,"HUD / Minimap",16,14);
  to(map,"defeat"+i);
  const vitals = frame(hud,"Vitals",14,181,272,86,solid("night",0.94),"line",12);
  art(vitals,name,10,12,60,60);
  label(vitals,name,78,7,91,"caption");
  label(vitals,"960 HP",171,7,83,"caption","health","RIGHT");
  bar(vitals,78,40,176,0.8,"health");
  bar(vitals,78,60,176,0.6,"cyan");
  const top = frame(hud,"Cores",468,14,344,84,solid("night",0.94),"gold",12);
  center(top,"04:12",9,"action","gold");
  bar(top,18,23,94,0.7,"cyan"); bar(top,232,23,94,0.38,"danger");
  center(top,"Gelombang 8     ·     Relik aktif",46,"caption");
  ["+","−","AUTO","⚙","Ⅱ"].forEach((s,j) => {
    const b = frame(hud,"Tools / "+s,[884,952,1020,1138,1206][j],16,j===2?108:58,56,"ink","gold",10);
    center(b,s,10,"action","ivory");
    if (j===4) to(b,"pause"+i);
    if (j===3) to(b,"settings");
  });
  use(hud,"HUD / Joystick",42,468);
  const attack = use(hud,"Action / "+hero.emblem,1074,518,134);
  to(attack,"victory"+i);
  hero.kit.forEach(([icon],j) => {
    const x = [968,958,1037,1176][j], y = [607,463,344,304][j];
    use(hud,"Action / "+icon,x-47,y-47,94);
    if (j===1) {
      circle(hud,"Cooldown",x,y,45,solid("deep",0.78));
      label(hud,"2.6",x-47,y-16,94,"action","ivory","CENTER");
    }
    const tag = frame(hud,"Skill name",x-56,y+52,112,26,"ink","line",8);
    center(tag,(i?["Perangkap","Dinamit","Cermin","Tanduk"]:["Denyut","Langkah","Pulih"])[j],1,"caption");
  });
  const pause = scene("pause","Pause",2,1,false);
  art(pause,"Arena",0,0,W,H).opacity = 0.28;
  use(pause,"Modal / Pause",445,130);
  button(pause,"Teruskan",518,298,"match"+i,"Gold");
  button(pause,"Tetapan",518,383,"settings");
  button(pause,"Menu utama",518,468,"main");
  for (const won of [true,false]) {
    const result = scene(won?"victory":"defeat",won?"Victory":"Defeat",won?3:4,1);
    const ink = won?"gold":"danger";
    use(result,"Stage / Halo",334,-108,612).opacity = 0.75;
    center(result,"ARENA SOLO    /    "+name.toUpperCase(),159,"eyebrow");
    center(result,won?"Kemenangan":"Kekalahan",211,"display",ink);
    center(result,won?"Kristal merah telah musnah.":"Kristal biru telah musnah.",353,"action");
    center(result,"04:12     ·     8 GELOMBANG",437,"eyebrow","muted");
    button(result,"Main semula",250,557,"match"+i);
    button(result,"Pilih Hero",518,557,"select");
    button(result,"Menu utama",786,557,"main","Gold");
  }
}

function preferences(page) {
  const profile = screen(page,"profile","Profile",0,5);
  head(profile,"Profil","main");
  portrait(profile,heroes[0],315,398,412);
  use(profile,"Panel / Glass",642,165);
  label(profile,"Rekod arena",686,212,450,"section","gold");
  ["Perlawanan","Menang","Kadar menang"].forEach((s,i) => {
    label(profile,["0","0","—"][i],672+160*i,295,150,"section","ivory","CENTER");
    label(profile,s,672+160*i,352,150,"caption","muted","CENTER");
  });
  label(profile,"HERO PILIHAN",686,440,464,"eyebrow","gold");
  button(profile,"Hana",656,501,"lobby0","Active");
  button(profile,"Marisa",920,501,"lobby1");

  /** @type {[string, string, string, string[][]][]} */
  const rows = [
    ["settings","Settings","Tetapan",[
      ["Grafik","60 FPS    ·    MSAA 2×","graphics"],["Audio","100%","audio"],["Bahasa","Bahasa Melayu","language"]
    ]],
    ["language","Language","Bahasa",[["Bahasa Melayu","Dipilih"],["English","Inggeris"],["日本語","Jepun"]]],
    ["graphics","Graphics","Grafik",[["Had kadar bingkai","30 FPS     /     60 FPS"],["MSAA","Mati     /     2×"],["Kurangkan gerakan","Mati     /     Hidup"]]],
    ["audio","Audio","Audio",[["Kesan bunyi","100%"],["Senyap","Mati"],["Uji bunyi","Kesan permainan"]]]
  ];
  rows.forEach(([route,en,title,list],i) => {
    const p = screen(page,route,en,i+1,5);
    head(p,title,"BACK");
    use(p,"Stage / Halo",88,186,396);
    label(p,["NEXUS SAGA","MS","60 FPS","100%"][i],98,360,376,"section","gold","CENTER");
    list.forEach(([title,value,target],j) => {
      const b = frame(p,title,522,177+j*154,678,126,"ink",i===1&&!j?"cyan":"line",16);
      star(b,60,63,18);
      label(b,title,110,20,462,"section");
      label(b,value,110,73,462,"body","muted");
      if (target) { label(b,"›",610,34,54,"section","gold"); to(b,target); }
      else if (!j && i===3) bar(b,338,80,280,1,"cyan");
      else circle(b,"Option",612,63,14,i===1&&!j?"cyan":"","cyan",2);
    });
  });
}
function guide(page) {
  const p = frame(page,"01   /   Foundations",0,-2440,2600,990,"night");
  p.setPluginData(key,"board");
  label(p,"01    /    NEOFRAME STUDIO     •     E13",60,46,950,"eyebrow","gold");
  label(p,"NEXUS SAGA",56,102,1000,"display");
  Object.keys(T.color).forEach((k,i) => {
    const x = 60+(i%8)*154, y = 262+Math.floor(i/8)*156;
    box(p,k,x,y,136,64,k,"line",10);
    label(p,k,x,y+73,138,"body");
    label(p,T.color[k],x,y+105,138,"caption","muted");
  });
  const text = [
    "Space     /     "+T.space.join("   ·   ")+" px",
    "Radius     /     Track 4     ·     Control 10     ·     Panel 16     ·     Modal 24",
    "Elevation     /     Floating 8 / 24     ·     Modal 16 / 48     ·     Charged 0 / 20",
    "Motion     /     Press 90 ms     ·     Page 240 ms     ·     Intro 460 ms     ·     Reduced 0 ms",
    "Tap the studio name to begin. On the HUD, attack opens Victory and the minimap opens Defeat."
  ];
  text.forEach((s,i) => label(p,s,60,622+59*i,1250,"body",i===4?"gold":"muted"));
  label(p,"TYPE    /    "+styles.display.fontName.family+"    +    "+styles.body.fontName.family,1360,52,1190,"eyebrow","gold");
  let y = 100;
  Object.keys(T.type).forEach(k => {
    const t = T.type[k];
    label(p,k+"     "+t.size+" / "+t.height,1360,y,1120,k);
    y += t.height+6;
  });
  label(p,"SAFE AREA    /    1280 × 720",1360,614,1080,"eyebrow","cyan");
  label(p,"Fit content after OS insets. Keep the background full bleed.\nUse a 42 px side margin and 30 px top margin on menu screens.\nKeep touch targets at least 48 px. HUD anchors follow safe edges.",1360,679,1090,"body","muted");
  label(p,"Prototype transitions use a dissolve. Ease out on pages, ease in and out for the intro.",1360,842,1110,"body","gold");
}
async function connect() {
  for (const link of links) {
    const {n,target,motion} = link;
    const t = T.motion[motion];
    /** @type {Action} */
    const action = target === "BACK" ? {type:"BACK"} : {
      type:"NODE", navigation:"NAVIGATE", destinationId:screens[target].id,
      transition:{type:"DISSOLVE",duration:t.ms/1000,easing:{type:t.ease}}
    };
    await n.setReactionsAsync([{trigger:{type:"ON_CLICK"},actions:[action]}]);
  }
}
const panelCSS = `<style>
  body{margin:20px;background:#0A1930;color:#FFF6E4;font:14px/1.5 Inter,sans-serif}
  h3{margin:0;color:#F1CA83} p{margin:10px 0 14px}
  input,textarea{width:100%;padding:10px;border:1px solid #42647C;border-radius:6px;
    background:#050E20;color:#ADC5DC;box-sizing:border-box;font:13px/1.55 monospace}
  button{background:#F1CA83;color:#050E20;padding:10px 16px;border:0;border-radius:6px;
    margin:12px 8px 0 0;font-weight:bold;cursor:pointer}
  button+button{background:#173453;color:white}
</style>`;

async function verifyTarget() {
  if (figma.root.name !== T.name) return false;
  let exposed;
  // Development plugins normally cannot read this private API.
  try { exposed = figma.fileKey; } catch (_) { /* confirm via Share link */ }
  if (exposed) return exposed === officialKey;
  const accepted = await new Promise(resolve => {
    figma.showUI(panelCSS + `
      <h3>Semak fail pasukan Education</h3>
      <p>Figma menyembunyikan ID fail. Pastikan fail aktif ialah <b>${T.name}</b>.
      Tampal pautan fail aktif daripada <b>Share → Copy link</b>. Semakan dibuat secara setempat.</p>
      <input id="link" placeholder="https://www.figma.com/design/…" autofocus>
      <button id="check">Sahkan fail</button><button id="cancel">Batal</button>
      <script>
        function send(value){parent.postMessage({pluginMessage:value},"*")}
        document.getElementById("check").onclick=()=>send(document.getElementById("link").value.trim().split(/[?#]/)[0])
        document.getElementById("cancel").onclick=()=>send("")
      </script>`,{width:480,height:244,title:"NEXUS SAGA · E13"});
    figma.ui.onmessage = value => {
      const match = typeof value === "string" && /^https:\/\/(?:www\.)?figma\.com\/(?:design|file)\/([a-zA-Z0-9]+)(?:\/|$)/.exec(value);
      resolve(!!match && match[1] === officialKey);
    };
  });
  figma.ui.close();
  return accepted && figma.root.name === T.name;
}

function showLinks(page, status) {
  const rows = page.children.filter(n => ["board","screen"].includes(n.getPluginData(key)))
    .map(n => n.name.replace(/\s+/g," ") + "\nhttps://www.figma.com/design/" + officialKey +
      "?node-id=" + encodeURIComponent(n.id.replace(/:/g,"-")));
  const text = rows.join("\n\n").replace(/&/g,"&amp;").replace(/</g,"&lt;");
  figma.showUI(panelCSS + `
    <h3>${status}</h3>
    <p>Pilih bingkai Splash dan tekan <b>Present</b> untuk mencuba prototaip.</p>
    <textarea rows="10" readonly id="output">${text}</textarea>
    <button id="copy">Salin pautan</button><button id="done">Tutup</button>
    <script>
      document.getElementById("copy").onclick=function(){
        const output=document.getElementById("output")
        output.focus()
        output.select()
        this.textContent="Tekan Ctrl+C atau ⌘C"
        if(document.execCommand("copy")) this.textContent="Disalin"
      }
      document.getElementById("done").onclick=()=>parent.postMessage({pluginMessage:"done"},"*")
    </script>`,{width:536,height:415,title:"NEXUS SAGA · E13"});
  figma.ui.onmessage = value => { if (value === "done") figma.closePlugin(); };
}

async function run() {
  if (!await verifyTarget()) {
    figma.closePlugin("Fail rasmi tidak disahkan. Tiada perubahan dibuat.");
    return;
  }
  const existing = figma.root.getPluginData(key);
  if (existing) {
    const page = await figma.getNodeByIdAsync(existing);
    if (page && page.type === "PAGE") {
      await figma.setCurrentPageAsync(page);
      const ready = page.getPluginData(key) === "ready";
      if (ready) showLinks(page,"Halaman E13 sudah wujud. Tiada perubahan dibuat.");
      else figma.closePlugin("Import E13 belum selesai. Semak sejarah perubahan sebelum mencuba lagi.");
      return;
    }
    figma.closePlugin("Pulihkan halaman E13 yang telah dipadam untuk mengelakkan gaya berganda.");
    return;
  }
  const localStyles = await Promise.all([figma.getLocalPaintStylesAsync(),
    figma.getLocalTextStylesAsync(),figma.getLocalEffectStylesAsync()]);
  if (figma.root.children.some(p => p.name === pageName) ||
      localStyles.some(group => group.some(s => s.name.startsWith(prefix)))) {
    figma.closePlugin("Halaman atau gaya E13 sudah wujud. Tiada perubahan dibuat.");
    return;
  }
  const faces = {ui:await loadFace(T.font.ui),display:await loadFace(T.font.display)};
  const picked = figma.currentPage.selection;
  if (picked.length === 1 && picked[0].name === "E13 / Studio Mark") {
    const data = await picked[0].exportAsync({format:"PNG",constraint:{type:"WIDTH",value:1400}});
    images.Studio = figma.createImage(data).hash;
  }
  for (const name of Object.keys(ART)) images[name] = figma.createImage(figma.base64Decode(ART[name])).hash;
  const page = figma.createPage();
  figma.root.setPluginData(key,page.id);
  page.name = pageName;
  await figma.setCurrentPageAsync(page);
  page.backgrounds = [solid("deep")];
  page.prototypeBackgrounds = [solid("night")];
  installStyles(faces);
  guide(page);
  components(page);
  await bindStyles();
  start(page);
  heroes.forEach((hero,i) => heroRoute(page,hero,i));
  preferences(page);
  await bindStyles();
  await connect();
  page.flowStartingPoints = [{nodeId:screens.splash.id,name:"NEXUS SAGA   /   E13"}];
  page.selection = [screens.splash];
  figma.viewport.scrollAndZoomIntoView([screens.splash]);
  page.setPluginData(key,"ready");
  showLinks(page,"Halaman E13 sedia.");
}
run().catch(error => {
  console.error(error);
  figma.closePlugin("E13 stopped. Check the console and undo this import if needed. " + error.message);
});
