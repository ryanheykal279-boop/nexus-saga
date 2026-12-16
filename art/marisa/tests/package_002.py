"""Run from art/marisa. Creates a new local package and checks its extraction."""
from pathlib import Path
import hashlib,sys,subprocess,zipfile
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
root=Path.cwd()
assert root.parts[-2:]==('art','marisa') and subprocess.check_output(['git','branch','--show-current']).strip()==b'phase-004-marisa'
name='Marisa_002_'+sys.argv[1]
assert sys.argv[1].isalnum()
snap=Path('snapshots');snap.mkdir(exist_ok=True)
z=snap/(name+'.zip')
dest=snap/(name+'_restore')
assert not z.exists() and not dest.exists()
def include(p):
 return not (p.parts[0] in ['snapshots','.git'] or '__pycache__' in p.parts or str(p).startswith('experiments/002/work'))
allpaths=sorted(p for p in Path('.').rglob('*') if include(p))
assert not any(p.is_symlink() for p in allpaths)
ff=[p for p in allpaths if p.is_file() and p.name!='SHA256SUMS']
assert not any(p.stat().st_size>=45*1024**2 for p in ff)
m=Path('SHA256SUMS')
m.write_text(''.join(digest(p)+'  '+p.as_posix()+'\n' for p in ff))
with zipfile.ZipFile(z,'x',compression=zipfile.ZIP_DEFLATED) as out:
 for p in allpaths:
  out.write(p,'art/marisa/'+p.as_posix())
sig=Path(str(z)+'.sha256')
sig.write_text(digest(z)+'  '+z.name+'\n')
subprocess.run(['sha256sum','--check',sig.name],cwd=snap,check=True)
with zipfile.ZipFile(z) as archive:
 assert archive.testzip() is None
 archive.extractall(dest)
rest=dest/'art/marisa'
assert {p.relative_to(rest) for p in rest.rglob('*')}==set(allpaths)
res=subprocess.check_output(['sha256sum','--check','--strict','SHA256SUMS'],cwd=rest,text=True)
assert len(res.splitlines())==len(ff) and (rest/m).read_bytes()==m.read_bytes()
log=f'PASS CRC, clean extraction and {len(ff)} files. {z.stat().st_size} bytes.\n'+sig.read_text()
print(log);(snap/(name+'.log')).write_text(log+res)
