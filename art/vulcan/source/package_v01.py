"""Create a reproducible V01 recovery archive in a fresh release directory."""
from pathlib import Path
from hashlib import sha256
import json
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

root=Path(__file__).resolve().parents[1]
release=root/'release'
zipname='VULCAN_V01_RECOVERY.zip'
archive=release/zipname
manifest=root/'SHA256SUMS'

def digest(p):
    return sha256(p.read_bytes()).hexdigest()

def contents():
    files=[root/name for name in ('.gdignore','.gitignore','VULCAN_V01_PROGRESS.md',
            'PHASE_V01_REPORT.md','VISUAL_COMPARISON.md','KNOWN_ISSUES_V01.md','RECOVERY.md')]
    for d,pattern in [('checkpoints','*.blend'),('checkpoints/studies','*.png'),
                      ('models','*.blend'),('models','*.glb'),('source','*.py'),
                      ('textures','*.png'),('review','*.png'),('validation','*.json')]:
        files.extend((root/d).glob(pattern))
    return sorted(files)

def validate():
    audit=json.loads((root/'validation/model.json').read_text())
    preview=json.loads((root/'validation/preview.json').read_text())
    assert not audit['failed_checks']
    assert audit['totals']['triangles']==preview['reimport']['triangles']
    for check in [audit,preview]:
        assert digest(root/'models'/check['file'])==check['sha256']
    for k in ['C01','C02','C03']:
        item=json.loads((root/'validation'/(k+'.json')).read_text())
        assert not item['failed_checks'] and digest(root/'checkpoints'/item['file'])==item['sha256']
    assert json.loads((root/'validation/triangle_match.json').read_text())['same_triangles_and_material_assignments']
    assert all(all(hand['seats'].values()) for hand in json.loads((root/'validation/contacts.json').read_text()).values())
    textures={digest(img) for img in (root/'textures').glob('*.png')}
    assert len(textures)==4
    assert textures=={i['sha256'][0] for i in audit['resources']['images'].values()}
    assert textures=={i['sha256'] for i in preview['glb']['embedded_images']}
    assert {p.stem for p in (root/'review').glob('*.png')}==set(
        'front back left right three_quarter face_closeup hand_closeup moba_camera'.split())
    assert len(list((root/'checkpoints/studies').glob('*.png')))==4

def make():
    validate()
    files=contents()
    release.mkdir(exist_ok=True)
    with manifest.open('x',encoding='utf-8',newline='\n') as stream:
        for path in files:
            stream.write(digest(path)+'  '+path.relative_to(root).as_posix()+'\n')
    files.append(manifest)
    def entry(name,isdir):
        z=ZipInfo('VULCAN_V01/'+name,(2026,1,1,0,0,0))
        z.create_system=3
        z.external_attr=(0o40755<<16|16) if isdir else (0o100644<<16)
        return z
    with ZipFile(archive,'x') as z:
        z.writestr(entry('',True),b'')
        folders={p for path in files for p in path.relative_to(root).parents if p.parts}
        for folder in sorted(folders):
            z.writestr(entry(folder.as_posix()+'/',True),b'')
        for p in files:
            z.writestr(entry(p.relative_to(root).as_posix(),False),p.read_bytes(),compress_type=ZIP_DEFLATED,compresslevel=8)
    with ZipFile(archive) as z:
        assert z.testzip() is None
        for p in files:
            assert z.read('VULCAN_V01/'+p.relative_to(root).as_posix())==p.read_bytes()
    row=digest(archive)+'  '+zipname
    with (release/(zipname+'.sha256')).open('x',encoding='ascii',newline='\n') as out:
        out.write(row+'\n')
    print('files',len(files),'hashes',len(files)-1,'bytes',archive.stat().st_size)
    print(row)

if __name__=='__main__':
    make()
