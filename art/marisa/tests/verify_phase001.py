"""Semakan pakej dokumentasi. Jalankan dari art/marisa. Python standard sahaja."""
import csv,re,hashlib,math
from pathlib import Path
from html.parser import HTMLParser
assert __debug__,"Jangan aktifkan -O"
D=Path('documentation')
assert Path('AGENTS.md').exists()
texts={p.name:p.read_text() for p in D.glob('*.md')}
assert len(texts)==10
for name,s in texts.items():
    assert s.startswith('# ') and len(s.split())>500
    for ref in re.findall(r'\]\(([^)]+)\)',s):assert ref in texts,ref
master=texts['MARISA_MASTER_SPEC_V1.0.md']
audit=texts['MARISA_REFERENCE_AUDIT.md']
q=texts['MARISA_QUALITY_CHECKLIST.md']
feedback=Path('review/FOUNDER_DECISIONS.md').read_text()
for i in range(1,11):assert all(x.count(f'| U{i:02d} ')==1 for x in (master,feedback))
for i in range(1,16):assert q.count(f'| Q{i:02d} ')==1
for n in (8538,8579,8580,8583,8587):assert '100096'+str(n)+'.png' in audit
idx=list(csv.DictReader(Path('review/PANEL_INDEX.csv').open()))
assert len(idx)==37 and len(set(r['ref'] for r in idx))==5
for r in idx:
    assert r['panel'] in audit and r['panel'][:2]==r['ref']
    assert 0<=int(r['x0'])<int(r['x1'])<=1280 and 0<=int(r['y0'])<int(r['y1'])<=720
s=texts['MARISA_TECHNICAL_STANDARD.md']
budgets=[list(map(int,l.split('|')[2:5])) for l in s.splitlines() if l.startswith('| ') and l.split('|')[2].strip().isdigit()]
assert len(budgets)==10 and list(map(sum,zip(*budgets)))==[50000,25000,12000]
assert round(720/14.1*13/math.hypot(13,14),2)==34.75
assert round(242/37,2)==6.54
class Book(HTMLParser):
    def __init__(self):
        super().__init__();self.ids=set();self.refs=set();self.arts=0;self.tr=0
    def handle_starttag(self,tag,attrs):
        attr=dict(attrs)
        assert tag not in ('script','img','iframe','object')
        if 'id' in attr:
            assert attr['id'] not in self.ids
            self.ids.add(attr['id'])
        if tag=='a':
            assert attr['href'].startswith('#')
            self.refs.add(attr['href'][1:])
        if tag=='article':self.arts+=1
        if tag=='tr':self.tr+=1
b=Book(); b.feed(Path('review/MARISA_BUKU_FASA_001.html').read_text())
assert b.arts==11 and b.refs<=b.ids and b.tr>100
assert Path('review/MARISA_PANDUAN_PENGASAS.pdf').read_bytes().startswith(b'%PDF-')
assert not any(p.suffix.lower() in {'.png','.jpg','.jpeg','.webp','.blend','.glb','.gd','.tscn'} for p in Path().rglob('*'))
print('PASS 10 documents, 5 sheets, 37 areas, U01-U10, Q01-Q15, budgets, anchors, HTML',b.arts,'sections',b.tr,'table rows')
