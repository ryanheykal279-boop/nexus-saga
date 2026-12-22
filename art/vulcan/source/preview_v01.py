"""Render from the saved mesh without changing the blend file."""
import sys
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
import forge as f
a=sys.argv[sys.argv.index('--')+1:]
target=Path(a[0]).resolve()
if target.exists():
    raise FileExistsError(target)
f.frame(*map(float,a[1:7]),*map(int,a[7:9]))
f.render(target,int(a[9]))
