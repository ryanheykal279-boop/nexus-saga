from pathlib import Path
import csv,re
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor as C
from reportlab.lib.utils import simpleSplit
A=Path('art/marisa')
T=A/'review'
rows=list(csv.DictReader((T/'PANEL_INDEX.csv').open()))
for k,n in [('reg','Sans'),('bold','Sans-Bold'),('head','Serif-Bold'),('it','Serif-Italic')]:
 fm.registerFont(TTFont(k,'/usr/share/fonts/truetype/dejavu/DejaVu'+n+'.ttf'))
W,H=640,870
import sys
out=Path(sys.argv[1])
if out.exists():raise FileExistsError(out)
c=Canvas(str(out),pagesize=(W,H),pageCompression=1)
c.setTitle('Marisa • Panduan pengasas dan peta lima helaian')
c.setAuthor('NEOFRAME STUDIO / NEXUS SAGA')
ink='#291735'; violet='#4B2766'; pink='#A32C63'; gold='#E8B76E'; cream='#FCF8F1'; white='#FFFFFF'; soft='#F1E9F7'
def rect(x,y,w,h,f,stroke=None):
 c.setFillColor(C(f))
 if stroke: c.setStrokeColor(C(stroke))
 c.rect(x,H-y-h,w,h,fill=1,stroke=int(bool(stroke)))
def txt(x,y,t,sz=10,font='reg',color=ink,bound=None):
 c.setFillColor(C(color));c.setFont(font,sz)
 if bound: assert fm.stringWidth(t,font,sz)<=bound,(t,bound)
 c.drawString(x,H-y,t)
def para(x,y,t,w,sz=11,ld=17,color=ink,mx=8,font='reg'):
 lines=simpleSplit(t,font,sz,w);assert len(lines)<=mx,(lines,mx)
 for l in lines:txt(x,y,l,sz,font,color,w+.05);y+=ld
 return y
def top(i,sub,title):
 rect(0,0,W,H,cream);rect(0,0,10,H,violet);rect(10,0,W-10,5,gold)
 txt(40,34,'N E O F R A M E    /    N E X U S   S A G A',9,'bold',violet)
 txt(457,34,'TRACK  A     /     FASA 001',9,'bold',pink)
 txt(40,72,sub,11,'bold',pink)
 txt(40,107,title,25,'head',ink,565)
 rect(40,825,560,1,'#E2D5CA')
 txt(40,846,'MARISA_001    /    SPESIFIKASI  v1.0     ·     UNTUK SEMAKAN PENGASAS',8,'bold',violet)
 txt(560,846,f'{i:02d} / 08',9,'bold',pink)
def page(): c.showPage()
top(1,'KEPUTUSAN    /    CONDITIONAL PASS','Marisa')
rect(40,132,560,193,violet)
txt(60,176,'The Trickster Jester',28,'it',white)
para(61,212,'Senyum kecil, mata ungu dan dua tanda pipi yang berbeza. Dari atas, dua lobus topi, seluar belon dan hujung kasut melengkung perlu terbaca walaupun semua kesan cahaya dimatikan.',507,14,21,white,4)
txt(61,305,'PANDUAN PEMBACAAN    /    05 HELAIAN     ·     37 KAWASAN     ·     10 KEPUTUSAN',9,'bold',gold)
txt(40,369,'Kiri gambar tidak semestinya kiri watak',18,'head',ink,557)
para(40,398,'Peta ini mengikut pandangan depan tanpa cermin. Sisi topi dan tanda masih menunggu pengasas. Pakaian berkotak pada pinggul perlu diperiksa berasingan.',551,11,16,ink,3)
for x,t,f,ls in [(40,'KW   /   KANAN WATAK',soft,['Kiri gambar depan','Lengkung ungu','Tanduk dan seluar polos']),(326,'KiW   /   KIRI WATAK','#FAE4E7',['Kanan gambar depan','Wajik magenta','Tanduk dan seluar petak'])]:
 rect(x,449,274,139,f)
 txt(x+16,475,t,10,'bold',violet)
 for j,l in enumerate(ls):txt(x+16,505+j*26,l,12,'bold' if j else 'reg',ink)
txt(40,634,'Cara menggunakan peta',17,'head')
para(40,661,'Buka helaian persendirian mengikut nama fail. Cari kod pada peta dan padankan dengan catatan audit. Kotak menandakan kawasan anggaran dalam paparan 1280 × 720. Warna kotak hanya membezakan kawasan. Tiada imej asal atau bukti model 3D disertakan.',552,11,17,ink,5)
rect(40,757,560,45,'#F7EDD7')
txt(55,784,'HENTI DI FASA 001     /     Kelulusan reka bentuk dan penghasilan ialah dua keputusan.',10,'bold',violet,535)
page()
notes=[
('1000968538','Tubuh dan siluet','Dua bentuk lebar mengapit pinggang sempit. Periksa ruang antara pergelangan dan kain serta lengkung kasut di kedua-dua sisi.','Bandingkan lapik petak depan di atas kaki polos dengan susunan belakang. Jangan guna satu operasi cermin untuk kedua-dua lapik.','U04   /   U05   /   U08'),
('1000968579','Mata dan tanda pipi','Garis kelopak atas lebih tebal di hujung luar. Iris beralih daripada ungu tua ke lila cerah. Pupil tegak dan kilau besar berada pada lapisan berbeza.','Panel profil menyokong lengkung pada kanan pemakai. Label Left Cheek kelihatan mengikut kiri gambar. Semak titik berasingan di potret R05.','U01   /   U06   /   U07'),
('1000968580','Rambut dan topi','Ikuti pusaran ubun hingga ke bentuk berlapis di tengkuk. Poni dan jumbai membingkai mata. Jalur emas menekan akar tanpa memadamkan isi padu sisi.','Pecahan berlabel Left Horn untuk bahagian polos. Periksa paparan depan dan profil Right sebelum mengunci orientasi topi.','U02   /   U10'),
('1000968583','Lapisan pakaian','Periksa ruf, bahu, gelang puff, lipatan lengan, tabard, bahagian buku lali dan loceng kasut. Bezakan kedua-dua pasang loceng daripada bebola bahu.','Pecahan pakaian tidak memperincikan laluan sambungan pinggul. Semak bagaimana lapik depan dan belakang bertemu pada sisi.','U05   /   U08'),
('1000968587','Mutu persembahan','Periksa senyum dan arah pandangan tanpa rim magenta. Lindungi bentuk luar dan rentak petak ketika tangan atau kad menutupi sebahagian badan.','Gambar berkotak dan panel aksi ialah sasaran seni. Ia tidak membuktikan topologi, prestasi, skala, rig atau kualiti eksport.','U03   /   U07   /   U09')]
for i,(fn,title,detail,warn,u) in enumerate(notes,1):
 top(i+1,f'R0{i}     /     {fn}.png',title)
 txt(40,133,'INDEKS LOKASI    /    PAPARAN RUJUKAN',9,'bold',pink)
 txt(461,133,'SUDUT ASAL   /   ATAS KIRI',8,'bold',violet)
 s=560/1280
 rect(40,145,560,315,'#EEE4DE')
 items=[r for r in rows if int(r['ref'])==i]
 for j,r in enumerate(items):
  a,b,x,y=[int(r[k]) for k in ('x0','y0','x1','y1')]
  X=40+a*s;Y=145+b*s;w=(x-a)*s;h=(y-b)*s
  inner=r['panel']=='01c'
  rect(X,Y,w,h,pink if inner else ['#E2D6EF','#F2D6DC','#F5E6C9','#D1C3DF'][j%4],white)
  lab=r['panel']
  txt(X+6,Y+16,lab,9,'bold',white if inner else violet)
 rect(40,475,560,1,'#E2D5CA')
 for j,r in enumerate(items):
  x=40+284*(j//4);y=497+24*(j%4)
  txt(x,y,r['panel'],10,'bold',pink)
  txt(x+34,y,r['periksa'],10,'reg',ink,243)
 txt(40,615,'Apa yang perlu kekal',16,'head')
 para(40,640,detail,554,11.5,17,ink,4)
 rect(40,711,560,94,violet)
 txt(54,735,'SEMAKAN PENGASAS     /     '+u,10,'bold',gold)
 para(54,758,warn,526,10.5,15,white,3)
 page()
top(7,'WARNA    /    TRANSKRIPSI SEMENTARA','Dua palet, dua fungsi')
para(40,140,'Bandingkan warna fabrik asas R01 dengan sasaran R05. Semak kod kecil pada PNG asal dahulu. Tompok ini memaparkan bacaan teks dan tidak diambil daripada kawasan berbayang.',550,11,17,ink,4)
def swatch(x,y,w,co,l):
 rect(x,y,w,40,co,'#D9CBD6')
 txt(x,y+57,l,9,'bold',ink,w)
 txt(x,y+72,co,9,'reg',violet)
for j,(name,v) in enumerate([('R01   /   ASAS',['#4B286B','#8B3B6A','#F6E5D2','#D4AF64']),('R05   /   SASARAN',['#4B2766','#853665','#F5DFC2','#D7A45C'])]):
 txt(40,222+j*116,name,10,'bold',pink)
 for k,co in enumerate(v):swatch(40+k*142,234+116*j,133,co,['Ungu utama','Aksen','Gading','Emas'][k])
txt(40,462,'R02   /   KEPALA DAN WAJAH',10,'bold',pink)
for j,(co,l) in enumerate(zip(['#D9C8DF','#B997F2','#F4E8F8','#FFE7D9','#A764D9','#6E3AA6','#7A3DA6','#C13A7A'],['Rambut','Bayang','Kilau','Kulit','Iris','Iris gelap','Lengkung','Wajik'])):swatch(40+142*(j%4),475+95*(j//4),133,co,l)
txt(40,692,'Jangan satukan kawalan warna',16,'head')
para(40,719,'Magenta pada wajik dan kemasan boleh berkongsi kod tetapi memerlukan respons cahaya yang berbeza. Begitu juga violet R01 dan bayang rambut R02. Bandingkan di bawah cahaya neutral dahulu, kemudian uji rim magenta.',545,11,17,ink,5)
page()
top(8,'PINTU KELULUSAN    /    U01–U10','Keputusan sebelum produksi')
for i,t in enumerate(['Pipi kanan Marisa dengan lengkung ungu dan pipi kiri dengan wajik magenta?','Tanduk kanan polos dan kiri petak, selari dengan seluar?','R02 untuk muka serta rambut, R05 untuk fabrik dan emas?','6.5 kepala diukur tanpa topi, rambut dan kasut?','Lapik pinggul dua bahagian atau satu balutan serong?','Adakah titik di sebelah lengkung pipi tanda tambahan yang wajib?','Kenyit menggunakan mata kiri Marisa sebagai lalai atau kedua-dua variasi?','Bagaimana labuh belakang, lambang tapak dan pengikat pinggang dibina?','Kad dan rim magenta sebagai persembahan berasingan?','Dua keadaan rambut dengan topi dan tanpa topi, fabrik kusam berkilau terarah?']):
 y=135+42*i
 rect(40,y,560,39,soft if i%2==0 else '#F5ECE5')
 txt(50,y+24,f'U{i+1:02d}',10,'bold',pink)
 para(91,y+23,t,505,10.3,12,ink,1)
txt(40,597,'Peruntukan kerja, dalam segi tiga',16,'head')
for j,(a,b,d) in enumerate([('LOD0','50 000','40 000 – 60 000'),('LOD1','25 000','20 000 – 30 000'),('LOD2','12 000','8 000 – 15 000')]):
 x=40+190*j;rect(x,617,180,92,violet)
 txt(x+12,640,a,10,'bold',gold);txt(x+12,670,b,19,'head',white);txt(x+12,693,d,10,'reg',white)
para(40,744,'Angka di atas ialah cadangan. Model, rig dan ujian prestasi belum dibuat. Lengkapkan borang keputusan dalam review/FOUNDER_DECISIONS.md. Izin cabang, penerbitan dan Fasa 002 perlu dinyatakan berasingan.',550,11,17,ink,4)
page()
c.save()
