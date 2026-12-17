"""Standalone E08 archive. Run once from art/marisa in the source checkout."""
import ast
import hashlib
import json
from pathlib import Path
import subprocess
import zipfile
from PIL import Image


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    assert Path.cwd().parts[-2:]==('art','marisa')
    assert subprocess.check_output(['git','branch','--show-current']).strip()==b'phase-004-marisa'
    review=Path('review/E08')
    project=Path('godot/E08')
    asset=project/'prototype/marisa/MARISA_001_E07_godot_v001.glb'
    assert digest(asset)=='821edaf38cdbea2c4724ff622f745e20534a1ad8b3cb23c0bab3f7b3ec4e84f0'
    assert digest(Path('recovery/Marisa_E07.zip'))=='76c752af0ed8bcce6004f4a020f7786369ce2123c2180125645d22ec5cef6eeb'
    for name in ('arena','rules'):
        assert not json.loads((review/(name+'.json')).read_text())['errors']
    docs=['PHASE_E08_REPORT','MARISA_SKILL_SYSTEM','MARISA_VOICE_FRAMEWORK','VFX_AUDIO_MAPPING','KNOWN_ISSUES_E08']
    files={Path('documentation')/(d+'.md') for d in docs}
    for pattern in ('godot/E08/**/*','tests/*E08.py','tests/*E08.gd','src/E08/*.py','review/E08/*'):
        files.update(p for p in Path().glob(pattern) if p.is_file() and '.godot' not in p.parts)
    assert asset in files and all(not p.is_symlink() and p.exists() for p in files)
    assert all(p.suffix in {'.md','.txt','.json','.gd','.py','.godot','.gdshader','.uid','.glb','.wav','.import','.tscn','.png'} for p in files)
    assert len([p for p in files if p.suffix=='.wav'])==15
    assert len([p for p in files if p.suffix=='.png'])==17
    assert all(p.parent==review for p in files if p.suffix=='.png')
    assert sum(p.stat().st_size for p in files)<45*1024**2
    target=Path('recovery/Marisa_E08.zip')
    sig=target.with_suffix('.zip.sha256')
    dest=Path('snapshots/Marisa_E08_restore')
    assert not (target.exists() or sig.exists() or dest.exists())
    prefix='art/marisa/'
    manifest=''.join(digest(p)+'  '+p.as_posix()+'\n' for p in sorted(files))
    with zipfile.ZipFile(target,'x',zipfile.ZIP_DEFLATED) as z:
        for p in sorted(files):
            z.write(p,prefix+p.as_posix())
        z.writestr(prefix+'SHA256SUMS',manifest)
    with sig.open('x') as f:
        f.write(digest(target)+'  '+target.name+'\n')
    with zipfile.ZipFile(target) as z:
        assert z.testzip() is None and len(z.namelist())==len(files)+1
        z.extractall(dest)
    copy=dest/prefix
    assert {p.relative_to(copy) for p in copy.rglob('*') if p.is_file()}==files|{Path('SHA256SUMS')}
    assert (copy/'SHA256SUMS').read_text()==manifest
    for p in files:
        q=copy/p
        assert digest(q)==digest(p)
        if p.suffix=='.png':
            with Image.open(q) as image:
                image.load()
                assert image.size==(1280,720)
        elif p.suffix=='.py':
            ast.parse(q.read_text())
        elif p.suffix=='.json':
            json.loads(q.read_text())
        elif p.suffix not in {'.wav','.glb'}:
            assert q.read_text().strip()
    print(len(files),'files + manifest. CRC, extraction and hashes OK.',target.stat().st_size,digest(target))


if __name__=='__main__':
    main()
