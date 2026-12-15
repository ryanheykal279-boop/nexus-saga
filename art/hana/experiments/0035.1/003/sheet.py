import sys
from pathlib import Path
from PIL import Image, ImageDraw
import numpy as np
folder=Path(sys.argv[1])
ids=['showcase_old','showcase_002','low_old','low_002','low_003']
for shot in ('body','face','ear','bun'):
    sheet=Image.new('RGB',(1600,350),'#25202f')
    draw=ImageDraw.Draw(sheet)
    frames=[]
    for i,name in enumerate(ids):
        im=Image.open(folder/f'{shot}_{name}.png').convert('RGB')
        assert im.size==(320,320) and im.getcolors(100) is None
        sheet.paste(im,(320*i,30))
        draw.text((320*i+10,8),name.replace('old','003.5').replace('_','  /  ').upper(),fill='white')
        frames.append(np.asarray(im))
    sheet.save(shot+'.png')
    for a,b in [(0,1),(2,3),(3,4),(2,4)]:
        x,y=frames[a],frames[b]
        mask=lambda t: np.any(t!=t[0,0],axis=2)
        print(shot,ids[a],ids[b],np.any(x!=y,axis=2).sum(),(mask(x)!=mask(y)).sum())
