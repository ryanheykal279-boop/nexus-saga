"""Read the 15 generated non-vocal PCM cues. Run from art/marisa."""
import array
import hashlib
import json
import math
import sys
import wave
from pathlib import Path

root = Path('godot/E08/prototype/marisa')
catalog = json.loads((root/'voice.json').read_text())
seen = set()
report = {}
for path in sorted((root/'sfx').glob('*.wav')):
    with wave.open(str(path),'rb') as f:
        assert (f.getnchannels(),f.getsampwidth(),f.getframerate())==(1,2,24000)
        data = array.array('h',f.readframes(f.getnframes()))
    if sys.byteorder!='little':
        data.byteswap()
    peak = max(map(abs,data))
    rms = math.sqrt(sum(x*x for x in data)/len(data))
    assert 100<rms<peak<32767 and data[0]==0 and abs(data[-1])<50
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    assert digest not in seen
    seen.add(digest)
    report[path.stem]={'duration':len(data)/24000,'peak':peak,'rms':round(rms,2),'sha256':digest}
assert len(report)==15 and len({x[0] for x in catalog.values()})==11
assert not set(x[3] for x in catalog.values()).intersection(p.name for p in root.rglob('*.wav'))
assert {p.stem for p in Path('godot/E08').rglob('*') if '.godot' not in p.parts and p.suffix in ('.wav','.ogg','.mp3')}==set(report)
print(json.dumps(report,indent=2))
