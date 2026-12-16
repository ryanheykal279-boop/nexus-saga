"""Present the unretouched Blender views without overlays on the geometry.
From art/marisa: python3 review/002/tools/plates.py path-to-new.pdf
"""
from pathlib import Path
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor as color
from reportlab.lib.utils import simpleSplit
import sys,json
base=Path('review/002')
target=Path(sys.argv[1])
assert not target.exists()
for font,name in [('R','Sans'),('B','Sans-Bold'),('T','Serif-Italic')]:
    fm.registerFont(TTFont(font,'/usr/share/fonts/truetype/dejavu/DejaVu'+name+'.ttf'))
W,H=1140,724
c=Canvas(str(target),pagesize=(W,H),pageCompression=1)
c.setAuthor('NEOFRAME STUDIO  /  Nexus Saga')
c.setTitle('Marisa • 002 — Kajian bentuk v001')
cream='#FAF7F0';bg='#20192B';ink='#382947';rose='#963560';bronze='#A66637';wine='#4D375C'
def paint(x,y,w,h,fill):
    c.setFillColor(color(fill));c.rect(x,H-y-h,w,h,stroke=0,fill=1)
def txt(x,y,t,sz=11,font='R',col=ink,bound=9999):
    assert fm.stringWidth(t,font,sz)<bound,t
    c.setFillColor(color(col));c.setFont(font,sz);c.drawString(x,H-y,t)
def para(x,y,span,t,sz=12,ld=17,limit=4,col=ink):
    lines=simpleSplit(t,'R',sz,span);assert len(lines)<=limit,lines
    for i,l in enumerate(lines):txt(x,y+i*ld,l,sz,'R',col,span+.1)
def head(n,title,hint):
    paint(0,0,W,H,cream)
    paint(0,0,W,7,wine);paint(0,0,164,7,rose)
    txt(32,34,'N E O F R A M E    S T U D I O      /      N E X U S   S A G A',10,'B',ink)
    txt(865,34,'TRACK A     •     002     /     BLOK AWAL     001',10,'B',rose)
    txt(32,81,title,31,'T',bg)
    txt(32,107,hint,12,'R',ink,1076)
    paint(32,681,1076,1,'#DAD0D9')
    txt(32,705,'MARISA    /    THE TRICKSTER JESTER      •      SEMAKAN PENGASAS',10,'B',wine)
    txt(733,705,'BLENDER 4.3.2    /    CYCLES CPU    /    ORTOGRAFIK',9,'B',bronze)
    txt(1060,705,f'{n:02d} / 04',10,'B',ink)
def view(k,x,y,w,lab=None):
    h=w*(1 if k in ('Face','Face34','Profile','Clay') else 1.75)
    c.drawImage(str(base/'renders'/(k+'.png')),x,H-y-h,w,h)
    if lab:
        txt(x,y+h+22,lab,11,'B',rose,w+1)
def note(x,y,w,h,t):
    txt(x,y,h,12,'B',rose,w);para(x,y+23,w,t,12,17,4)
head(1,'Marisa   /   Perkadaran tubuh','Skala kamera dan pose dikekalkan. Bandingkan garis kepala, arah bahu, panjang tangan, jarak lutut serta tapak kaki.')
for j,(k,l) in enumerate([('Front','01     Hadapan'),('ThreeQuarter','02     Tiga suku kanan'),('Right','03     Profil kanan'),('Back','04     Belakang')]):
    view(k,32+j*272,130,260,l)
txt(32,649,'Asas 6.5 kepala',13,'B',ink)
txt(200,649,'Model tanah liat neutral tanpa aksesori. Nama sisi merujuk kepada Marisa sendiri.',12)
c.showPage()
head(2,'Marisa   /   Identiti wajah','Bentuk neutral dengan senyum tipis. Garis dan warna berfungsi sebagai penanda bentuk untuk R02. Tiada kemasan shader.')
for j,(k,l) in enumerate([('Face','01     Hadapan'),('Face34','02     Tiga suku kanan'),('Profile','03     Profil kiri')]):
    view(k,32+j*364,133,348,l)
note(32,554,335,'Mata dan kening','Lihat bukaan badam, kelopak atas dan arah pandangan. Titik terang ialah penanda kedudukan untuk potret neutral sahaja.')
note(396,554,337,'Pipi kanan Marisa','Lengkung ungu berganda terbuka ke arah hidung. Tiada titik bebas. Semak jarak terhadap kelopak dan sudut mulut.')
note(760,554,330,'Pipi kiri Marisa','Wajik magenta dengan paksi tegak. Semak juga hidung, dagu dan peralihan rahang ke leher sebelum lapisan lain.')
c.showPage()
head(3,'Marisa   /   Siluet dan isipadu','Bahagian kiri ditunjukkan tanpa pantulan. Penanda wajah disembunyikan dalam paparan tanah liat di sebelah kanan.')
view('Silhouette',32,129,277,'01     Siluet hadapan')
view('Left',323,129,277,'02     Profil kiri')
view('Clay',618,129,466,'03     Tanah liat tanpa penanda wajah')
c.showPage()
head(4,'Marisa   /   Pemeriksaan teknikal','Paparan rangka segi tiga selepas pengubah, dengan penanda wajah disembunyikan. Kiraan merangkumi semua objek mesh dalam fail.')
view('Wire',32,128,296,'01     Rangka penilaian')
s=json.loads((base/'geometry.json').read_text())['summary']
for j,(lab,val) in enumerate([('Nisbah tubuh',f"{s['ratio']:.4f} H"),('Asas',f"{s['base_triangles']:,}"),('Selepas pengubah',f"{s['triangles']:,}")]):
    x=358+250*j
    paint(x,128,240,94,wine)
    txt(x+16,154,lab.upper(),10,'B','#FBE8BD')
    txt(x+16,198,val.replace(',',' '),26,'B',cream)
note(358,265,710,'01     Geometri','Badan, kepala dan kedua-dua telinga ialah empat isipadu tertutup. Kepala bersilang dengan leher di dalam permukaan. Mesh padat ini untuk suntingan bentuk awal sahaja.')
note(358,360,710,'02     Had semasa','Penanda mata, kening, tanda pipi dan bibir ialah permukaan terbuka. Jari serta tapak kaki masih ringkas. Belum ada topologi deformasi, rig, rambut, topi, pakaian atau LOD.')
note(358,455,710,'03     Keputusan untuk pengasas','Semak sama ada wajah, profil dagu ke leher dan keseimbangan siluet sudah memberi asas yang sesuai. Sebarang perubahan direkod sebagai versi baharu selepas arahan pengasas.')
paint(358,548,740,70,'#EDE5F0')
txt(375,576,'MODEL SUMBER    /    MARISA_001_blockout_v001.blend',11,'B',ink)
txt(375,601,'SHA-256    '+json.loads((base/'geometry.json').read_text())['sha256'],11,'R',ink,705)
c.showPage();c.save()
