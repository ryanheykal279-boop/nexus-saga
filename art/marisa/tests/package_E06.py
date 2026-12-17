"""Portable E06 only. Run from art/marisa. No overwrite."""
import hashlib,subprocess,zipfile,json,ast
from pathlib import Path
from PIL import Image
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def manifest(files):return ''.join(sha(p)+'  '+str(p)+'\n' for p in sorted(files))
assert Path.cwd().parts[-2:]==('art','marisa')
assert subprocess.check_output(['git','branch','--show-current']).strip()==b'phase-004-marisa'
model=Path('models/MARISA_001_E06_rig_refined_v001.blend')
review=Path('review/E06')
assert sha(model)==json.loads((review/'verify.json').read_text())['sha256']==json.loads((review/'summary.json').read_text())['sha256']
assert sha(Path('models/MARISA_001_E05_rig_v001.blend'))=='9ee53b27619ac03a64c5b5417952910f459bb6387f771a7d241cedac0af82675'
assert sha(Path('recovery/Marisa_E05.zip'))=='e10d51b42168a55b699c123e4c6bb60d72774d45beeec93b0e106fc825c23ec1'
paths={model}
for pattern in ('*.md','documentation/*.md','review/E06/*','review/E05/geometry.json','src/003R/audit.py','src/E06/*.py','tests/*E06.py'):
    paths.update(Path('.').glob(pattern))
assert all(p.is_file() and not p.is_symlink() and p.stat().st_size<45*1024**2 for p in paths)
assert len([p for p in paths if p.suffix=='.png'])==23 and sum(p.stat().st_size for p in paths)<45*1024**2
z=Path('recovery/Marisa_E06.zip')
sig=z.with_suffix('.zip.sha256')
dest=Path('snapshots/Marisa_E06_restore')
assert not (z.exists() or sig.exists() or dest.exists())
with zipfile.ZipFile(z,'x',zipfile.ZIP_DEFLATED) as archive:
    for p in sorted(paths):archive.write(p,'art/marisa/'+str(p))
    archive.writestr('art/marisa/SHA256SUMS',manifest(paths))
assert z.stat().st_size<45*1024**2
with sig.open('x') as f:f.write(sha(z)+'  '+z.name+'\n')
subprocess.run(['sha256sum','--check',sig.name],cwd=z.parent,check=True)
with zipfile.ZipFile(z) as archive:
    assert archive.testzip() is None
    assert len(archive.namelist())==len(paths)+1
    archive.extractall(dest)
work=dest/'art/marisa'
assert {p.relative_to(work) for p in work.rglob('*') if p.is_file()}==paths|{Path('SHA256SUMS')}
subprocess.run(['sha256sum','--check','--strict','--quiet','SHA256SUMS'],cwd=work,check=True)
assert (work/'SHA256SUMS').read_text()==manifest(paths)
for p in paths:
    q=work/p
    if p.suffix=='.png':
        with Image.open(q) as im:im.load()
    elif p.suffix=='.py':ast.parse(q.read_text())
    elif p.suffix=='.md':assert q.read_text().strip()
    elif p.suffix=='.json':json.loads(q.read_text())
    else:assert p==model and sha(q)==sha(p)
print(len(paths),'files plus manifest. CRC and extracted hashes OK.',sha(z),z.stat().st_size)
