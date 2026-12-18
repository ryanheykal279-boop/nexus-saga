"""Build a Godot Project Manager ZIP from the checked SHA256SUMS allowlist."""
from hashlib import sha256
from pathlib import Path, PurePosixPath
import re
import sys
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

PROJECT = 'project.godot'
ENTRY = 'roster/select.tscn'
SUMS = 'SHA256SUMS'
RELEASE = 'NEXUS_SAGA_E10_MOBILE_UX_FIXED.zip'


def require(ok, message):
    if not ok:
        raise ValueError(message)


def manifest(text):
    rows = {}
    for line in text.splitlines():
        digest, file = line.split('  ', 1)
        path = PurePosixPath(file)
        require(path.as_posix() == file and not path.is_absolute()
                and not set(path.parts).intersection({'.git', '.godot', '..', 'release'})
                and not re.search(r'[\\:]', file), f'Unsafe path {file}')
        require(file not in rows and path.suffix not in ('.zip', '.apk', '.aab', '.pck', '.keystore'),
                f'Unexpected entry {file}')
        rows[file] = digest
    require([p for p in rows if PurePosixPath(p).name == PROJECT] == [PROJECT],
            'Expected only one project.godot, at the root')
    require(ENTRY in rows and 'roster/select.gd' in rows, 'Hero Select is incomplete')
    return rows


def check_paths(rows, imported=False):
    # Literal paths should match the archive exactly, including case on Windows.
    # Godot generates the destinations of *.import files during the initial scan.
    folders = {str(parent) + '/' for f in rows for parent in PurePosixPath(f).parents}
    require(f'run/main_scene="res://{ENTRY}"' in Path(PROJECT).read_text(encoding='utf-8'),
            'Wrong entry scene')
    refs = set()
    for name in rows:
        source = Path(name)
        if source.suffix not in ('.gd', '.tscn', '.cfg', '.godot', '.tres', '.gdshader', '.import'):
            continue
        text = source.read_text(encoding='utf-8')
        require(not re.search(r'"(?:[A-Za-z]:[\\/]|/[^"]+/|file://)', text), f'Absolute path in {name}')
        for ref in re.findall(r'"res://([^"]+)"', text):
            if ref.startswith('.godot/imported/'):
                if imported:
                    require(Path(ref).is_file(), f'Import missing for {name}: {ref}')
                else:
                    continue
            else:
                require(ref in rows or ref in folders, f'{name} refers to missing {ref}')
            refs.add(ref)
    print('Resolved paths', len(refs), 'after import' if imported else 'in source', flush=True)


def check_zip(archive):
    # Project Manager processes members in order. Generic extractall() can
    # create missing parents and hide a broken Godot archive.
    with ZipFile(archive) as z:
        require(z.testzip() is None, 'ZIP CRC failed')
        seen, folders, files = set(), {'.'}, set()
        for item in z.infolist():
            name = item.filename.rstrip('/')
            require(name.casefold() not in seen, f'Duplicate member {name}')
            seen.add(name.casefold())
            require(str(PurePosixPath(name).parent) in folders, f'Missing parent entry before {name}')
            (folders if item.is_dir() else files).add(name)
        rows = manifest(z.read(SUMS).decode('utf-8'))
        require(files == set(rows) | {SUMS}, 'ZIP differs from manifest')
        expected = {str(p) for f in rows for p in PurePosixPath(f).parents}
        require(folders == expected, 'Unexpected ZIP directory')
        for file, digest in rows.items():
            require(sha256(z.read(file)).hexdigest() == digest, f'Bad hash for {file}')
        print('CRC OK, directories', len(folders)-1, 'files', len(files), 'hashes', len(rows))


def build(dest):
    rows = manifest(Path(SUMS).read_text(encoding='utf-8'))
    for name, digest in rows.items():
        require(sha256(Path(name).read_bytes()).hexdigest() == digest, f'Stale manifest for {name}')
    check_paths(rows)
    dest.parent.mkdir(exist_ok=True, parents=True)
    directories = {p for file in rows for p in PurePosixPath(file).parents if p.parts}
    with ZipFile(dest, 'x') as z:
        # Parent directories precede children. All file names are root-relative.
        for folder in sorted(directories):
            item = ZipInfo(folder.as_posix() + '/')
            item.create_system = 3
            item.external_attr = (0o40755 << 16) | 0x10
            z.writestr(item, b'')
        for name in [PROJECT, *sorted(set(rows) - {PROJECT}), SUMS]:
            item = ZipInfo(name)
            item.create_system = 3
            item.external_attr = 0o100644 << 16
            z.writestr(item, Path(name).read_bytes(), compress_type=ZIP_DEFLATED, compresslevel=8)
    check_zip(dest)
    checksum = sha256(dest.read_bytes()).hexdigest() + '  ' + dest.name
    dest.with_suffix('.zip.sha256').write_bytes((checksum + '\n').encode())
    print(checksum)


if __name__ == '__main__':
    if len(sys.argv) == 3 and sys.argv[1] == '--check':
        check_zip(Path(sys.argv[2]))
    elif len(sys.argv) == 1:
        build(Path('release') / RELEASE)
    else:
        raise SystemExit('Usage: python3 tools/package_e10.py [--check file.zip]')
