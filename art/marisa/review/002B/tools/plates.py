"""Present the unretouched Blender views without overlays on the geometry.
From art/marisa: python3 review/002B/tools/plates.py path-to-new.pdf
"""
from pathlib import Path
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor as color
from reportlab.lib.utils import simpleSplit
import sys,json
base=Path('review/002B')
target=Path(sys.argv[1])
assert not target.exists()
for font,name in [('R','Sans'),('B','Sans-Bold'),('T','Serif-Italic')]:
    fm.registerFont(TTFont(font,'/usr/share/fonts/truetype/dejavu/DejaVu'+name+'.ttf'))
W,H=1140,724
c=Canvas(str(target),pagesize=(W,H),pageCompression=1)
c.setAuthor('NEOFRAME STUDIO  /  Nexus Saga')
c.setTitle('Marisa • 002B — Wajah dan topologi')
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
    txt(865,34,'TRACK A     •     002B     /     MARISA_001',10,'B',rose)
    txt(32,81,title,31,'T',bg)
    txt(32,107,hint,12,'R',ink,1076)
    paint(32,681,1076,1,'#DAD0D9')
    txt(32,705,'MARISA    /    THE TRICKSTER JESTER      •      SEMAKAN PENGASAS',10,'B',wine)
    txt(733,705,'BLENDER 4.3.2    /    CYCLES CPU    /    ORTOGRAFIK',9,'B',bronze)
    txt(1060,705,f'{n:02d} / 05',10,'B',ink)
def view(k,x,w,lab,y=126,full=False):
    h=w*(1.75 if full else 1.)
    path=(base.parent/'002/renders/Face.png' if k=='a02' else base/(k+'.png'))
    c.drawImage(str(path),x,H-y-h,w,h)
    txt(x,y+h+21,lab,11,'B',rose,w+1)
def tag(x,y,w,name,body):
    paint(x,y,w,2,'#DBCBD3')
    txt(x,y+22,name,11,'B',rose,w)
    para(x,y+44,w,body,12,17,5)
head(1,'Marisa   /   Senyuman si pengusik','R02   •   Wajah depan dalam kamera A02 yang sama. Bandingkan kelopak atas, pusat pupil dan sudut bibir di kanan gambar.')
view('a02',32,424,'A02     /     ASAS   v001')
view('face_front',472,424,'002B     /     WAJAH   v002B')
tag(920,126,188,'01    TATAPAN','Soket dan tepi kelopak kini dibentuk dalam kulit. Bukaan yang lebih tinggi memberi kesan lebih berjaga-jaga.')
tag(920,279,188,'02    SENYUMAN','Sudut kiri Marisa terangkat sedikit. Gulungan bibir mengelilingi garis mulut yang masih tertutup.')
tag(920,432,188,'03    TANDA PIPI','Lengkung ungu di kanan pemakai. Wajik magenta di kiri. Tiada titik tambahan.')
paint(32,597,1076,60,bg)
txt(50,622,'UNTUK SEMAKAN PENGASAS',10,'B','#E9B583')
txt(50,643,'Adakah tatapan ini cukup nakal, atau kelopak atas perlu diturunkan sedikit supaya ekspresinya lebih santai?',13,'R',cream)
c.showPage()
head(2,'Tatapan dari kedua-dua sisi','Dua kamera pada 37° dengan skala ortografik 0.34 m. Setiap sisi dirender terus daripada model.')
view('face_three_quarter',32,495,'KANAN MARISA     /     LENGKUNG UNGU')
view('face_three_quarter_left',613,495,'KIRI MARISA     /     WAJIK MAGENTA')
txt(32,664,'Semak lebar mata yang jauh dan ketebalan celak luar. Perhatikan juga peralihan cahaya pada sisi hidung.',12)
c.showPage()
head(3,'Profil   /   Rahang dan tengkuk','Garis dahi ke hidung, hujung bibir dan bahagian bawah dagu kekal terbuka untuk penilaian. Sisi merujuk kepada pemakai.')
view('face_profile_right',32,495,'PROFIL KANAN     /     −X')
view('face_profile',613,495,'PROFIL KIRI     /     +X')
txt(32,664,'Semak unjuran mata, bentuk dagu dan jalur bayang di belakang kepala. Kedalaman tempurung masih anggaran kerja.',12)
c.showPage()
head(4,'Permukaan dan aliran tepi','Tanah liat menyembunyikan tanda serta garis grafik. Jaringan memaparkan tepi sebenar permukaan anatomi tanpa pepenjuru triangulasi.')
view('clay',32,442,'TANAH LIAT     /     37°')
view('wireframe',489,442,'JARINGAN     /     DEPAN')
tag(951,126,157,'58   /   MATA','Bucu setiap gelang kelopak. Jarak sampel minimum ke sisipan mata 0.703 mm.')
tag(951,287,157,'40   /   BIBIR','Bucu setiap gelang. Bukaan mulut masih memerlukan rongga dan gelung berasingan.')
tag(951,448,157,'94 → 96   /   LEHER','Dua segi tiga peralihan. Kepala dan badan berkongsi satu permukaan tertutup.')
txt(32,638,'Tiga sentuhan disengajakan melibatkan dua telinga dan sambungan lengkung kanan. Ujian ini hanya meliputi pose neutral.',12)
txt(32,660,'Pergerakan kelopak, peralihan rahang dan pelekatan tanda ketika ekspresi belum diuji.',12)
c.showPage()
head(5,'Siluet   /   6.5 kepala','R01   •   Dari tapak ke ubun. Lebar bahu, pinggang, pinggul, rentang lutut dan buku lali sepadan dengan keratan A02.')
for i,(key,lab) in enumerate([('profile_right','KANAN'),('three_quarter_right','¾  KANAN'),('front','DEPAN'),('three_quarter_left','¾  KIRI'),('profile_left','KIRI'),('silhouette','SILUET')]):
    view(key,32+181*i,171,lab,y=135,full=True)
for i,(k,v) in enumerate([('6.50005 H','Nisbah diukur pada model. Tinggi kerja 1.625 m. Lebar tempurung pada aras 6.035H ialah 0.820H.'),('254,104 SEGI TIGA','Jumlah selepas pengubah. Model kerja belum dioptimumkan untuk permainan atau peranti mudah alih.'),('KEPUTUSAN SENI','Sahkan bentuk mata, profil dan senyuman dahulu. Kerja dihentikan pada 002B untuk keputusan pengasas.')]):
    tag(32+i*365,498,340,k,v)
txt(32,651,'MARISA_001_blockout_v002B.blend     •     SHA-256     13847a83a01948e4b04c8ba6b882a0a5e11bed9488512fab36b85ec671129952',10,'B',wine)
c.showPage();c.save()
