"""Create a new, portable D04 release, from art/marisa on phase-004-marisa."""
import hashlib,subprocess,zipfile
from pathlib import Path
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def manifest(files):
    return ''.join(sha(p)+'  '+str(p)+'\n' for p in sorted(files))
root=Path.cwd()
assert root.parts[-2:]==('art','marisa')
assert subprocess.check_output(['git','branch','--show-current']).strip()==b'phase-004-marisa'
assert sha(Path('models/MARISA_001_D03R_clean.blend'))=='8a393322525b01a03def944cf4cf35caa8234aec0f5d16bb1eb8dcb0362980ed'
paths=set(Path('.').glob('*.md'))
for pattern in ('documentation/*.md','models/MARISA_001_D03R_clean.blend','models/MARISA_001_D04_materials_v001.blend',
                'src/003R/audit.py','review/003R/after.json','review/003R/silhouette.png','review/D04/*','src/D04/*.py','tests/*D04.py'):
    paths.update(Path('.').glob(pattern))
assert all(p.is_file() and not p.is_symlink() and p.stat().st_size<45*1024**2 for p in paths)
assert len([p for p in paths if p.suffix=='.png'])==12
assert len([p for p in paths if p.suffix=='.blend'])==2
folder=Path('recovery')
folder.mkdir(exist_ok=True)
z=folder/'Marisa_D04.zip'
sig=z.with_suffix('.zip.sha256')
dest=Path('snapshots/Marisa_D04_restore')
assert not (z.exists() or sig.exists() or dest.exists())
with zipfile.ZipFile(z,'x',zipfile.ZIP_DEFLATED) as archive:
    for p in sorted(paths):archive.write(p,'art/marisa/'+str(p))
    archive.writestr('art/marisa/SHA256SUMS',manifest(paths))
assert z.stat().st_size<45*1024**2
with sig.open('x') as f:f.write(sha(z)+'  '+z.name+'\n')
subprocess.run(['sha256sum','--check',sig.name],cwd=folder,check=True)
with zipfile.ZipFile(z) as archive:
    assert archive.testzip() is None
    archive.extractall(dest)
work=dest/'art/marisa'
assert {p.relative_to(work) for p in work.rglob('*') if p.is_file()}==paths|{Path('SHA256SUMS')}
subprocess.run(['sha256sum','--check','--strict','--quiet','SHA256SUMS'],cwd=work,check=True)
assert (work/'SHA256SUMS').read_text()==manifest(paths)
print(len(paths),'files plus manifest. CRC and extracted hashes OK.',sha(z),z.stat().st_size)
