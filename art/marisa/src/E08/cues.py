"""Original E08 instrumental cues. Run with a new output directory, never voice."""
from pathlib import Path
import sys, wave
import numpy as np
out = Path(sys.argv[1])
out.mkdir(exist_ok=True)
sr = 24000
rng = np.random.default_rng(508)
# Duration, melody, note interval, metallic, pitch fall in octaves/s, noise, tail
cues = {
    'basic': (.31,[1250,1860],.045,.14,3,.12,.09),
    'trap_cast': (.46,[554,831,1109],.09,.45,.18,.02,.16),
    'card_cast': (.57,[660,784,988,1318],.075,.22,-.3,.07,.17),
    'dynamite': (.84,[140,88,1046,1318,1976],.048,.40,1.45,.46,.28),
    'trap': (.76,[330,660,988,1320],.035,.6,1,.24,.19),
    'stun': (.58,[1661,1245,1661],.096,.65,.45,.01,.15),
    'slow': (.64,[494,415,330],.115,.1,1,.07,.2),
    'mark': (.46,[1397,2093],.065,.63,.12,.01,.21),
    'dash': (.38,[260,494,988],.042,.08,-1.15,.32,.13),
    'clone_burst': (.88,[165,1568,1244,988,622],.055,.65,1.55,.28,.21),
    'horn': (.9,[277,415,554],.19,.42,.0,.012,.38),
    'impact': (1.26,[140,98,73,554,1109],.055,.55,1.8,.55,.46),
    'zone': (4,[277,415,554,830,740,554,415,370]*2,.225,.52,0,.008,.38),
    'hit': (.3,[240,160],.02,.4,4,.29,.09),
    'death': (1.45,[587,494,415,294,147],.192,.46,.3,.06,.48)
}
for name,(duration,notes,interval,metal,drop,noise,decay) in cues.items():
    path=out/(name+'.wav')
    assert not path.exists()
    t=np.arange(round(duration*sr))/sr
    y=np.zeros_like(t)
    for i,f in enumerate(notes):
        a=np.maximum(0,t-interval*i)
        phase=2*np.pi*f*np.cumsum(2.0**(-drop*a))/sr
        env=np.exp(-a/decay)*np.minimum(1,a/.007)
        if name=='horn':
            phase+=.18*np.sin(a*33)
            env*=np.clip((.22-a)*36,0,1) if i<2 else 1.
        y+=env*(np.sin(phase)+metal*(np.sin(2.005*phase)+.57*np.sin(3.01*phase)))
    hiss=np.convolve(rng.normal(size=len(t)),np.ones(8)/3,'same')
    y+=noise*hiss*np.exp(-t/decay)
    y*=np.minimum(1,t/.006)*np.clip((duration-t)/.065,0,1)
    with wave.open(str(path),'wb') as sound:
        sound.setparams((1,2,sr,len(t),'NONE','NONE'))
        sound.writeframes(np.round(24500*y/np.abs(y).max()).astype('<i2').tobytes())
