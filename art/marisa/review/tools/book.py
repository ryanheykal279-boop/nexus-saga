from pathlib import Path
import subprocess,re,sys,html
A=Path('art/marisa')
D=A/'documentation'
names=['MASTER','REFERENCE','VISUAL','ANATOMY','HAIR','COSTUME','ANIME','TECHNICAL','QUALITY','PRODUCTION']
titles=['Spesifikasi induk','Lima helaian','Identiti visual','Anatomi','Rambut dan topi','Kostum','Shader anime','Standard teknikal','Semakan mutu','Pelan pembangunan','Keputusan pengasas']
paths=[next(D.glob('MARISA_'+n+'*.md')) for n in names]+[A/'review/FOUNDER_DECISIONS.md']
out=Path(sys.argv[1])
if out.exists():raise FileExistsError(out)
body='';nav=''
for i,(title,p) in enumerate(zip(titles,paths)):
    part=subprocess.check_output(['pandoc','--from=gfm','--to=html5','--wrap=none',str(p)],text=True)
    part=re.sub(' id="[^"]+"','',part)
    for j,q in enumerate(paths):
        part=part.replace('href="'+q.name+'"','href="#s'+str(j)+'"')
    assert '<h1>' in part
    part=part.replace('<table>','<div class="table"><table>').replace('</table>','</table></div>')
    body+=f'<article id="s{i}"><small>NEOFRAME STUDIO &nbsp; / &nbsp; {html.escape(p.name)}</small>'+part+'<a href="#mula">Kembali ke indeks ↑</a></article>\n'
    nav+=f'<a href="#s{i}"><b>{i:02d}</b> {title}</a>\n'
head="""<!doctype html>
<html lang="ms"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Marisa · Spesifikasi Fasa 001</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#FCF9F4;color:#271534;font:17px/1.66 system-ui,sans-serif}a{color:#902056;text-decoration-thickness:1px;text-underline-offset:3px}header{background:#2E163E;color:#FCF0EB;padding:3.8rem max(5%,calc((100% - 1100px)/2));border-top:5px solid #D4AF64}header b{letter-spacing:.12em;color:#EAC280;font-size:.86rem}header h1{font:italic 3.4rem/1.1 Georgia,serif;margin:1.2rem 0}header p{max-width:710px}main{max-width:1140px;margin:auto;padding:0 24px 70px}nav{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:1px;background:#DAC8CB;border:1px solid #DAC8CB;margin:2em 0}nav a{padding:12px;color:#4B2766;text-decoration:none;background:#fff}nav b{color:#AB3168;padding-right:8px}nav a:hover,nav a:focus{background:#FAEDDB}article{border-top:3px solid #D4AF64;padding:2.4em 0;overflow-wrap:anywhere}article:target{border-color:#A32C63}h1,h2,h3{line-height:1.22;font-family:Georgia,serif}article h1{font-size:2.2rem}h2{font-size:1.55rem;margin-top:1.75em;color:#552563}small{font-size:.76rem;color:#86506A;letter-spacing:.05em}p,li{max-width:84ch}li{padding-left:.25em;margin-bottom:.75em}.table{overflow-x:auto;margin:1.1em 0}table{border-collapse:collapse;width:100%;font-size:.915rem;line-height:1.46;min-width:640px}td,th{text-align:left;padding:12px 14px;vertical-align:top;border:1px solid #DDCFD9;min-width:92px}th{background:#49245F;color:white}td:first-child{font-weight:600}tr{background:white}tr:nth-child(even){background:#F3EDF5}code{font-size:.91em;background:#F4E6EA}
@media(max-width:650px){header h1{font-size:2.25rem}body{font-size:16px}main{padding:0 16px}article h1{font-size:1.78rem}}@media print{body{font-size:10pt}article{break-before:page}.table{overflow:visible}table{min-width:0}td,th{min-width:0;padding:5px}tr{break-inside:avoid}h2{break-after:avoid}th,header,header b{color:#2E163E;background:white}}
</style><body id="mula"><header><b>NEXUS SAGA &nbsp; / &nbsp; TRACK A &nbsp; / &nbsp; FASA 001</b><h1>Marisa · The Trickster Jester</h1>
<p>Spesifikasi seni dan teknikal v1.0 untuk keputusan pengasas. Sepuluh dokumen dan borang semakan. Tiada model dihasilkan.</p>
<b>CONDITIONAL PASS &nbsp; · &nbsp; U01–U10 TERBUKA</b></header><main><nav>"""
out.write_text(head+nav+'</nav>'+body+'</main></body></html>\n')
