"""Local portable checkpoint. Run inside art/marisa."""
import sys,hashlib,subprocess,zipfile
from pathlib import Path
id,model,code,preview,note=sys.argv[1:]
assert subprocess.check_output(['git','branch','--show-current']).strip()==b'phase-004-marisa'
def sha(data):return hashlib.sha256(data).hexdigest()
t=Path('snapshots')/('Marisa_D04_'+id+'.zip')
dest=t.with_suffix('.restore')
assert not dest.exists()
files={'model.blend':Path(model).read_bytes(),'shade.py':Path(code).read_bytes()}
for p in Path(preview).iterdir():
    if p.suffix in ('.png','.csv','.json'):files['review/'+p.name]=p.read_bytes()
info=f"""## {id} · Blender 4.3.2 · CPU

{note}

SHA-256 model {sha(files['model.blend'])}. Untuk pulih, ekstrak {t} tempatan ke direktori kosong dan buka model.blend dengan autoexec dimatikan. Binaan semula menggunakan model M00 dan shade.py. Kekalkan semua model asal, tiada kebenaran E05.
"""
files['README.md']=info.encode()
files['SHA256SUMS']=''.join(sha(b)+'  '+n+'\n' for n,b in files.items()).encode()
with zipfile.ZipFile(t,'x',zipfile.ZIP_DEFLATED) as z:
    for n,b in files.items():z.writestr(n,b)
with zipfile.ZipFile(t) as z:
    assert z.testzip() is None
    z.extractall(dest)
for n,b in files.items():assert (dest/n).read_bytes()==b
sig=sha(t.read_bytes())
with Path('review/D04/STAGES.md').open('a') as f:f.write('\n'+info+'\nCRC dan semakan bait lulus. SHA-256 ZIP '+sig+'.\n')
print(t,sig)
