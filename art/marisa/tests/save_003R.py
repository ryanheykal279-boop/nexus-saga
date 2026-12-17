"""Store an immutable 003R stage with matching Blender audit and exact scripts."""
import sys,zipfile,hashlib,json,subprocess
from pathlib import Path
code,model,report,note=sys.argv[1:]
assert code in ('R01','R02','R03')
assert subprocess.check_output(['git','branch','--show-current']).strip()==b'phase-004-marisa'
a=json.loads(Path(report).read_text())
def digest(data):return hashlib.sha256(data).hexdigest()
assert digest(Path(model).read_bytes())==a['sha256']
assert not any(a['totals'][k] for k in ('zero','bad','winding','invalid','broken','inverted','loose'))
assert not a['external'] and not a['self_pairs']
base=json.loads(Path('review/003R/before.json').read_text())
assert a['base_cages']==base['base_cages'] and a['landmarks']==base['landmarks']
target=Path('snapshots')/('Marisa_003R_'+code+'.zip')
dest=target.with_suffix('.restore')
assert not dest.exists()
text=f"""## {code} · Blender {a['version']} · phase-004-marisa

{note}

Model individu disimpan selepas Blender dibuka semula. {a['totals']['triangles']} segi tiga, {a['totals']['boundary']} tepi terbuka, {a['layer_count']} pasangan sekeluarga. Semakan kendiri, topologi dalaman dan padanan muka lulus. Had ujian ialah pose neutral dengan Mask. D04 belum bermula. SHA-256 model {a['sha256']}. Pulih dengan mengekstrak {target} setempat ke folder kosong dan jalankan `blender --disable-autoexec model.blend`. Sumber di src/003R dan ujian bersama audit.json. Perlu D03R dari R00 untuk mengulang perubahan.
"""
files={'model.blend':Path(model).read_bytes(),'audit.json':Path(report).read_bytes(),'README.md':text.encode()}
for p in list(Path('src/003R').glob('*.py'))+[Path('tests/save_003R.py'),Path('review/003R/before.json')]:
    files[str(p)]=p.read_bytes()
if code=='R03':
    for p in list(Path('review/003R').glob('*'))+list(Path('tests').glob('*003R.py')):
        files[str(p)]=p.read_bytes()
with zipfile.ZipFile(target,'x',zipfile.ZIP_DEFLATED) as z:
    for k,v in files.items():z.writestr(k,v)
with zipfile.ZipFile(target) as z:
    assert z.testzip() is None
    z.extractall(dest)
for k,v in files.items():assert (dest/k).read_bytes()==v
sig=digest(target.read_bytes())
with Path('review/003R/STAGES.md').open('a') as f:
    f.write('\n'+text+'\nCRC, ekstraksi bersih dan semakan bait lulus. SHA-256 ZIP '+sig+'.\n')
print(target,sig)
