"""Create a standalone E07 recovery snapshot from art/marisa and verify its contents."""
import ast
import hashlib
import json
from pathlib import Path
import subprocess
import zipfile
from PIL import Image


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def pack():
    assert Path.cwd().parts[-2:] == ('art','marisa')
    assert subprocess.check_output(['git','branch','--show-current']).strip() == b'phase-004-marisa'
    project = Path('godot/E07')
    review = Path('review/E07')
    model = Path('models/MARISA_001_E06_rig_refined_v001.blend')
    asset = project/'prototype/marisa/MARISA_001_E07_godot_v001.glb'
    assert sha(model) == '5976161bbe1f4cd195404f5096702f18d02e69bd5de08ee87511c6d38d692072'
    assert sha(asset) == '821edaf38cdbea2c4724ff622f745e20534a1ad8b3cb23c0bab3f7b3ec4e84f0'
    assert not json.loads((review/'godot_validation.json').read_text())['errors']
    docs = ['PHASE_E07_REPORT','ANIMATION_MAPPING','GODOT_IMPORT_NOTES','KNOWN_ISSUES_E07']
    files = {model, project/'project.godot', *(Path('documentation')/(d+'.md') for d in docs)}
    for pattern in ('src/E07/*.py','tests/*E07.py','tests/*E07.gd','review/E07/*',
                    'godot/E07/assets/models/*','godot/E07/assets/shaders/*','godot/E07/prototype/marisa/*'):
        files.update(Path().glob(pattern))
    assert len([p for p in files if p.suffix=='.png']) == 10 and asset in files
    assert all(p.is_file() and not p.is_symlink() and '.godot' not in p.parts for p in files)
    assert sum(p.stat().st_size for p in files) < 45*1024**2
    target = Path('recovery/Marisa_E07.zip')
    sig = target.with_suffix('.zip.sha256')
    dest = Path('snapshots/Marisa_E07_restore')
    assert not (target.exists() or sig.exists() or dest.exists())
    prefix = 'art/marisa/'
    manifest = ''.join(sha(p)+'  '+p.as_posix()+'\n' for p in sorted(files))
    with zipfile.ZipFile(target,'x',zipfile.ZIP_DEFLATED) as archive:
        for p in sorted(files):
            archive.write(p,prefix+p.as_posix())
        archive.writestr(prefix+'SHA256SUMS',manifest)
    assert target.stat().st_size < 45*1024**2
    with sig.open('x') as stream:
        stream.write(sha(target)+'  '+target.name+'\n')
    with zipfile.ZipFile(target) as archive:
        assert archive.testzip() is None and len(archive.namelist())==len(files)+1
        archive.extractall(dest)
    copy = dest/prefix
    assert {p.relative_to(copy) for p in copy.rglob('*') if p.is_file()}==files|{Path('SHA256SUMS')}
    assert (copy/'SHA256SUMS').read_text()==manifest
    for p in files:
        q = copy/p
        assert sha(q)==sha(p)
        if p.suffix=='.png':
            with Image.open(q) as image:
                image.load()
                assert image.size==(1280,720)
        elif p.suffix=='.py':
            ast.parse(q.read_text())
        elif p.suffix=='.json':
            json.loads(q.read_text())
        elif p.suffix not in {'.blend','.glb'}:
            assert q.read_text().strip()
    print(len(files),'files + manifest. CRC, extraction and hashes OK.',target.stat().st_size,sha(target))


if __name__=='__main__':
    pack()
