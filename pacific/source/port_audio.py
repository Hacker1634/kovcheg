"""Short radio chime, fog signal and gently breaking water. No recorded samples."""
from pathlib import Path
import math, random, struct, wave
dst=Path(__file__).resolve().parents[1]/'game/art'
rate=22050
random.seed(1907)

def write(name,samples):
    with wave.open(str(dst/(name+'.wav')),'wb') as w:
        w.setparams((1,2,rate,0,'NONE','not compressed'))
        w.writeframes(b''.join(struct.pack('<h',int(max(-1,min(1,value))*31000)) for value in samples))

def ramp(x):return max(0.,min(x,1.))
def tone(f,t):return math.sin(math.tau*f*t)
def signal(t):
    sound=0.
    for i,f in enumerate((660,880,1174.66)):
        a=t-.107*i
        if a>0:sound+=.28*tone(f,a)*ramp(a*90)*math.exp(-7*a)
    for offset,amp in ((.42,1.),(.64,.19),(1.,.07)):
        a=t-offset
        if a<0:continue
        env=ramp(a*6.)*ramp((2.03-a)*1.8)**2
        for f,v in ((109,.32),(164,.18),(218.3,.14),(326.9,.09),(439,.06),(656,.024)):
            sound+=amp*env*v*tone(f,a+.00021*tone(2.34,a))
    return sound
write('foghorn',(signal(i/rate) for i in range(3*rate)))
r=b=g=0.
track=[]
for i in range(rate*13):
    t=i/rate
    rain=random.gauss(0,.5)
    b=.985*b+.015*rain
    r=.904*r+.096*rain
    g=.998*g+.002*rain
    swell=.63+.23*tone(.25,t)+.17*tone(.5833,t+.26)
    track.append((b-g)*swell*2.7+(r-b)*swell**2*.59+rain*.027*swell**3)
for i in range(rate):track[i]=track[i]*i/rate+track[rate*12+i]*(1.-i/rate)
write('waterline',track[:12*rate])
# Preserve the loop metadata when regenerating the file in a fresh tree.
settings=dst/'waterline.wav.import'
if settings.exists():
    content=settings.read_text(encoding='utf8')
    settings.write_text(content.replace('edit/loop_mode=0','edit/loop_mode=2'),encoding='utf8')
