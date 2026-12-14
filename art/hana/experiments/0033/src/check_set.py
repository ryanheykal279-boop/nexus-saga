"""Cross-check the three saved experiments and their raw PNGs using Python 3."""
from pathlib import Path
import json
import struct
import zlib
import hashlib

ROOT = Path(__file__).resolve().parents[1]


def verify(ok, detail):
    if not ok:
        raise ValueError(str(detail))


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def png(path):
    raw = path.read_bytes()
    verify(raw[:8] == b'\x89PNG\r\n\x1a\n', path)
    i = 8
    chunks = []
    compressed = bytearray()
    while i < len(raw):
        length, tag = struct.unpack_from('>I4s',raw,i)
        end = i+8+length
        verify(zlib.crc32(raw[i+4:end]) == struct.unpack_from('>I',raw,end)[0],path)
        data = raw[i+8:end]
        if tag == b'IHDR':
            width,height,bits,mode,_,_,interlace = struct.unpack('>2I5B',data)
            verify((width,height,bits,interlace)==(1024,1024,8,0) and mode in (2,6),path)
        if tag == b'IDAT':
            compressed.extend(data)
        chunks.append(tag)
        i = end+4
    verify(i==len(raw) and chunks[0]==b'IHDR' and chunks[-1]==b'IEND',path)
    pixels = zlib.decompress(compressed)
    verify(len(pixels) == (1+width*(3 if mode==2 else 4))*height,path)
    return hashlib.sha256(pixels).hexdigest()


def main():
    images = []
    for variant in ('mechanic','masked'):
        master = digest(ROOT.parents[1]/'models'/'refined'/(variant+'.blend'))
        for shot in ('portrait','close_turn','profile'):
            images.append(png(ROOT/'control'/f'{variant}-{shot}.png'))
        checks = []
        shots = ['front','turn','profile','mirror','rake','bust']
        if variant == 'mechanic':
            shots.append('bun')
        for style in 'ABC':
            folder = ROOT/style
            blend = folder/(variant+'.blend')
            result = json.loads(blend.with_suffix('.json').read_text())
            verify(result['style']==style and result['source_sha256']==master,blend)
            verify(result['sha256']==digest(blend) and not result['findings'],blend)
            tests = list(result['isolated_states'].values())
            verify(len(tests)==int(variant=='mechanic'),blend)
            for states in tests:
                verify(len(states)==51,blend)
                for key, state in states.items():
                    verify(not state['tiny_triangles'] and not state['self_overlap_pairs']
                           and not state['other_contacts'],key)
            checks.append((result['geometry_sha256'],result['packed_maps'],result['shape_keys']))
            for shot in shots:
                images.append(png(folder/f'{variant}-{shot}.png'))
        verify(checks[0]==checks[1]==checks[2],variant)
        print(variant, 'A/B/C geometry and packed data matched', checks[0][0])
    verify(len(images)==len(set(images))==45,'Missing or duplicated view')
    print('6 reopened Blender audits matched files, 45 distinct PNG streams verified at 1024 x 1024')


if __name__ == '__main__':
    main()
