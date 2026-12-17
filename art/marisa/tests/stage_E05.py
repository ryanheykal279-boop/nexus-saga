"""Local, no-overwrite checkpoint including scripts and observations. Run in art/marisa."""
import sys,subprocess,hashlib,zipfile
from pathlib import Path
assert subprocess.check_output(['git','branch','--show-current']).strip()==b'phase-004-marisa'
name,model,message,*extra=sys.argv[1:]
z=Path('snapshots')/('Marisa_E05_'+name+'.zip')
dest=z.with_suffix('.restore')
assert not dest.exists()
def sha(b):return hashlib.sha256(b).hexdigest()
files={str(p):p.read_bytes() for p in [*Path('src/E05').glob('*.py'),*Path('tests').glob('*E05.py')]}
files['model.blend']=Path(model).read_bytes()
for k in extra:
    p=Path(k)
    files['review/'+p.name]=p.read_bytes()
note=f"""## {name} · Blender 4.3.2

{message}

Model SHA-256 `{sha(files['model.blend'])}`. Ekstrak {z} tempatan ke folder kosong dan buka model.blend tanpa autoexec. Kekalkan sumber D04 dan mandat E05 sahaja.
"""
files['README.md']=note.encode()
files['SHA256SUMS']=''.join(sha(b)+'  '+k+'\n' for k,b in files.items()).encode()
with zipfile.ZipFile(z,'x',zipfile.ZIP_DEFLATED) as t:
    for k,b in files.items():t.writestr(k,b)
with zipfile.ZipFile(z) as t:
    assert not t.testzip()
    t.extractall(dest)
for k,b in files.items():assert (dest/k).read_bytes()==b
with Path('review/E05/STAGES.md').open('a') as f:f.write('\n'+note+'\nCRC dan bait pulih lulus. SHA-256 arkib '+sha(z.read_bytes())+'.\n')
print(z,sha(z.read_bytes()))
