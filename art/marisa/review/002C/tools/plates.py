"""Present the unretouched Blender views without overlays on the geometry.
From art/marisa: python3 review/002C/tools/plates.py path-to-new.pdf
"""
from pathlib import Path
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor as color
from reportlab.lib.utils import simpleSplit
import sys,json
base=Path('review/002C')
target=Path(sys.argv[1])
assert not target.exists()
for font,name in [('R','Sans'),('B','Sans-Bold'),('T','Serif-Italic')]:
    fm.registerFont(TTFont(font,'/usr/share/fonts/truetype/dejavu/DejaVu'+name+'.ttf'))
W,H=1140,724
c=Canvas(str(target),pagesize=(W,H),pageCompression=1)
c.setAuthor('NEOFRAME STUDIO  /  Nexus Saga')
c.setTitle('Marisa • 002C — Kajian ekspresi neutral')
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
    txt(865,34,'TRACK A     •     002C     /     MARISA_001',10,'B',rose)
    txt(32,81,title,31,'T',bg)
    txt(32,107,hint,12,'R',ink,1076)
    paint(32,681,1076,1,'#DAD0D9')
    txt(32,705,'MARISA    /    THE TRICKSTER JESTER      •      SEMAKAN PENGASAS',10,'B',wine)
    txt(733,705,'BLENDER 4.3.2    /    CYCLES CPU    /    ORTOGRAFIK',9,'B',bronze)
    txt(1060,705,f'{n:02d} / 05',10,'B',ink)
def photo(phase,k,x,y,w,label,aspect=1):
    path=base.parent/phase/(k+'.png')
    h=w*aspect
    c.drawImage(str(path),x,H-y-h,w,h)
    txt(x,y+h+19,label,11,'B',rose,w)
def pair(n,title,hint,old,new,a,b,caption):
    head(n,title,hint)
    photo('002B',old,32,126,466,'002B     /     '+a)
    photo('002C',new,642,126,466,'002C     /     '+b)
    paint(515,126,110,466,'#EEE6E6')
    for j,(value,what) in enumerate(caption):
        y=228+j*126
        txt(525,y,value,16,'B',wine,99)
        para(525,y+21,90,what,10.6,14,5)
    txt(32,650,'Kamera dan pencahayaan sepadan. Sisi kiri dan kanan mengikut Marisa. H merujuk kepada satu unit kepala 0.25 m.',12)
    c.showPage()
pair(1,'Marisa   /   Tatapan lebih santai','R02   •   Bandingkan tepi atas iris, sapuan di luar mata dan bentuk dagu. Sudut senyuman dan tanda pipi kekal.',
     'face_front','face_front','DEPAN','DEPAN',
     [('−11.5%', 'Tinggi bukaan mata'),('−1.6%', 'Lebar bukaan depan'),('1.70 ×','Tinggi pupil berbanding lebar')])
pair(2,'Mata jauh   /   Tiga suku kanan','Kamera pada 37°. Ukuran mengambil rentang gelang bukaan mata yang jauh pada paksi mendatar kamera.',
     'face_three_quarter','face_three_quarter_right','KANAN MARISA','KANAN MARISA',
     [('0.128 H','Lebar asal'),('0.118 H','Lebar baharu'),('−8.0%','Perubahan unjuran')])
pair(3,'Garis celak   /   Tiga suku kiri','Hujung luar lebih tirus. Ukuran celak merujuk kepada lebar menegak maksimum jalur Outer flick sahaja.',
     'face_three_quarter_left','face_three_quarter_left','KIRI MARISA','KIRI MARISA',
     [('0.025 H','Jalur asal'),('0.011 H','Jalur baharu'),('58','Bucu setiap gelang bukaan')])
pair(4,'Hidung, dagu dan tengkuk','Bandingkan satah sisi hidung dan jalur bayang di atas tengkuk. Cahaya yang sama memudahkan semakan perubahan bentuk.',
     'face_profile','face_profile','PROFIL KIRI','PROFIL KIRI',
     [('1.30 mm','Gerakan maks. zon hidung'),('3.53 mm','Gerakan maks. zon dagu'),('1.97 mm','Gerakan maks. zon belakang')])
head(5,'Bukti geometri   /   002C','Tiga paparan diagnostik dan satu profil kanan. Tiada penambahan tepi, tulang atau bahan akhir.')
photo('002C','clay',32,130,308,'TANAH LIAT')
photo('002C','wireframe',352,130,308,'TEPI ANATOMI')
photo('002C','face_profile_right',672,130,308,'PROFIL KANAN')
photo('002C','silhouette',994,130,114,'SILUET',1.75)
for x,v,t in [(32,'0.702 mm','Jarak terdekat daripada sampel bucu gelang mata ke permukaan sisipan. Hanya pose neutral diuji.'),
              (352,'254,104 segi tiga','Struktur indeks 34 mesh kekal. Anatomi utama masih satu permukaan tertutup dari kepala hingga kaki.'),
              (672,'6.50005 H','Nisbah badan dikekalkan. Kedudukan 111,403 bucu hingga paras 5.49H sepadan dengan 002B.')]:
    txt(x,502,v,15,'B',wine)
    para(x,526,296,t,12,17,5)
paint(32,599,1076,58,bg)
txt(49,621,'KEPUTUSAN PENGASAS',10,'B','#F6C89D')
txt(49,643,'Adakah kelopak yang lebih rendah masih mengekalkan ekspresi nakal Marisa dari depan dan kedua-dua sudut tiga suku?',12,'R',cream)
c.showPage();c.save()
