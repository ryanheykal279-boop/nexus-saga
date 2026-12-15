"""ImageMagick contact sheets. No repainting, cropping or synthetic characters."""
import subprocess,json
from pathlib import Path

root=Path(__file__).resolve().parent
out=root/'review'
out.mkdir(exist_ok=True)
def sheet(id,title,caption,imgs,columns,w,h):
    width=columns*(w+6)
    bg='#221928'
    fg='#fff2e8'
    gold='#efba86'
    def band(height):
        return ['-size',f'{width}x{height}','xc:'+bg]
    cmd=['convert',*band(143),'-gravity','NorthWest','-font','DejaVu-Sans-Bold','-pointsize','21','-fill',gold,
         '-annotate','+20+24','NEOFRAME STUDIO      /      NEXUS SAGA                                     HANA     ·     SINCERITY',
         '-gravity','NorthEast','-annotate','+20+24','003.5     /     '+id[:2],
         '-gravity','NorthWest','-font','DejaVu-Serif','-pointsize','47','-fill',fg,'-annotate','+18+64',title]
    for i,(path,label) in enumerate(imgs):
        if i%columns==0:cmd+=['(']
        cmd+=['(',str(root/path),'-resize',f'{w}x{h}','-background','#efece9','-gravity','center','-extent',f'{w}x{h}',
              '-gravity','South','-background',bg,'-splice','0x62','-font','DejaVu-Sans','-pointsize','23',
              '-fill',fg,'-annotate','+0+18',label,'-bordercolor',bg,'-border','3x3',')']
        if i%columns==columns-1:cmd+=['+append',')']
    cmd+=['(',*band(68),'-gravity','West','-font','DejaVu-Sans','-pointsize','21','-fill',gold,'-annotate',
          '+18+0',caption,')','-append','-bordercolor',bg,'-border','16x10','-sampling-factor','4:4:4',
          '-quality','94',str(out/(id+'.jpg'))]
    subprocess.run(cmd,check=True)

heroes=['mechanic','masked']
tiers=['master','showcase','high','medium','low']
def label(v,t):
    source=root/v/(t+'.json')
    count=(245428 if v=='mechanic' else 155554) if t=='master' else json.loads(source.read_text())['triangles']
    return ('003.4' if t=='master' else t.title())+'   /   '+f'{count:,}'

for id,title,view in [('01-figure','Siluet dan kostum','front'),('02-face','Wajah dan visor','portrait'),
                      ('03-moba','Pandangan MOBA','isometric'),('04-bronze','Harimau Malaya   /   Perisai bahu','armour')]:
    inputs=[(f'renders/{v}/{t}-{view}.png',label(v,t)) for v in (heroes if view!='armour' else ['masked']) for t in tiers]
    sheet(id,title,'Blender Cycles   ·   Kamera ortografik dan lampu tetap   ·   Bilangan segi tiga termasuk garisan geometri',
          inputs,5,416 if view=='front' else 480,650 if view=='front' else 480)
for id,title,tests in [
    ('05-godot','Godot   /   Cahaya dan bahan',[('face','Showcase   /   Kiri'),('side','Showcase   /   Kanan'),('body','High   /   Hadapan')]),
    ('06-crowd','Godot   /   Ujian statik',[('low','1   /   Low'),('five','5   /   Medium'),('ten','10   /   Low')]),
    ('07-godot-lod','Godot   /   Empat tahap',[(t,t.title()) for t in tiers[1:]])]:
    sheet(id,title,'Godot 4.7.2   ·   Compatibility   ·   Mesa llvmpipe   ·   Tangkapan Cloud 960 × 640',
          [(f'godot-proof/{v}-{t}.png',name) for v in heroes for t,name in tests],len(tests),696,464)
