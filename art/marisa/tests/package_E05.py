"""Create a new, portable E05 release, from art/marisa on phase-004-marisa."""
import hashlib,subprocess,zipfile
from pathlib import Path
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def manifest(files):
    return ''.join(sha(p)+'  '+str(p)+'\n' for p in sorted(files))
root=Path.cwd()
assert root.parts[-2:]==('art','marisa')
assert subprocess.check_output(['git','branch','--show-current']).strip()==b'phase-004-marisa'
assert sha(Path('models/MARISA_001_D04_materials_v001.blend'))=='2edda2408dc5c082dfbba29d75cd716bd9381ea9b93340d02b9253d534974da3'
paths=set(Path('.').glob('*.md'))
for pattern in ('documentation/*.md','models/MARISA_001_D04_materials_v001.blend','models/MARISA_001_E05_rig_v001.blend',
                'src/003R/audit.py','review/D04/geometry.json','review/E05/*','src/E05/*.py','tests/*E05.py'):
    paths.update(Path('.').glob(pattern))
assert all(p.is_file() and not p.is_symlink() and p.stat().st_size<45*1024**2 for p in paths)
assert len([p for p in paths if p.suffix=='.png'])==15
assert len([p for p in paths if p.suffix=='.blend'])==2
assert sum(p.stat().st_size for p in paths)<45*1024**2
assert sha(Path('models/MARISA_001_E05_rig_v001.blend'))=='9ee53b27619ac03a64c5b5417952910f459bb6387f771a7d241cedac0af82675'
folder=Path('recovery')
folder.mkdir(exist_ok=True)
z=folder/'Marisa_E05.zip'
sig=z.with_suffix('.zip.sha256')
dest=Path('snapshots/Marisa_E05_restore')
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
