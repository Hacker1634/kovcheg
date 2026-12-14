"""Synthesize original Depth audio assets. Python 3 + ffmpeg with libvorbis.

Run python depth_audio.py [path-to-ffmpeg], or --plunge for only the descent.
No input recordings are needed.
Circular oscillators, noise, and reflection paths share a 32-second period.
"""
from array import array
from math import cos, exp, sin, sqrt, tau, pi
from pathlib import Path
from random import Random
import subprocess
import sys
import wave

ART = Path(__file__).resolve().parents[1] / "game/art"
RATE = 24000
SECONDS = 32


def pcm(samples, peak):
    # Leave headroom for mixing and for the Vorbis synthesis filter.
    gain = peak*32767/max(map(abs,samples))
    raw = array("h",(round(s*gain) for s in samples))
    if sys.byteorder != "little":
        raw.byteswap()
    return raw.tobytes()


def tone(duration, frequency, decay, partial, pitch_drop=0):
    """Short rounded transient, then a soft, slightly inharmonic bell tail."""
    for i in range(round(RATE*duration)):
        t = i/RATE
        amp = sin(min(1,t/.011)*pi/2)**2 * exp(-t/decay) * (1-(t/duration)**2)**2
        angle = tau*frequency*(t-pitch_drop*t*t*.5/duration)
        yield amp*(sin(angle)+.18*sin(2*angle)*exp(-9*t)+partial*sin(3.017*angle)*exp(-19*t))


def cue(name, notes):
    track = [0.]*round(.65*RATE)
    for start, freq, level, glide in notes:
        for i,sample in enumerate(tone(.415,freq,.157,.105,glide)):
            track[round(start*RATE)+i] += level*sample
    with wave.open(str(ART/("dive_"+name+".wav")),"wb") as stream:
        stream.setparams((1,2,RATE,0,"NONE","not compressed"))
        stream.writeframes(pcm(track,.64))


def plunge():
    """Three seconds of water passing the dome, speed-scaled by the player."""
    rng = Random(57261)
    count = 3*RATE
    speed = [sin(pi*i/(count-1))**2 for i in range(count)]
    dry = [0.]*count

    # The low vibration of the hull and the pump harmonics share a ramp.
    # Keep a presence above 150 Hz for phones without bass reproduction.
    phase = 0.
    for i, v in enumerate(speed):
        t = i/RATE
        phase += tau*(48.5+33.7*v+1.6*sin(3.1*t))/RATE
        dry[i] = v**.61*(.082*sin(phase)+.051*sin(phase*2+.38*sin(7*t))
                        +.031*sin(phase*3+.92*cos(4.5*t)))

    # Three bands of turbulence. The upper band opens up during acceleration,
    # then recedes well before the last bubbles, leaving a soft braking tail.
    for lo,hi,gain in ((95,193,.63),(232,523,.38),(407,1080,.19)):
        a = b = c = 0.
        for i,v in enumerate(speed):
            t = i/RATE
            cutoff = lo+(hi-lo)*v*(.92+.08*cos(9.6*t))
            k = 1-exp(-tau*cutoff/RATE)
            a += k*(rng.uniform(-1,1)-a)
            b += k*(a-b)
            c += (.52*k)*(b-c)
            ripple = .94+.11*sin(8*t+lo)+.069*cos(17*t-hi)
            dry[i] += (b-c)*sqrt(RATE/cutoff)*gain*ripple*v**(.5+hi/1750)

    # Air is released in uneven clusters. Smaller cavities rise in pitch
    # and decay faster. A few larger ones pass close to the glass.
    for at,freq,amount,level in ((.09,276,6,.22),(.43,427,9,.16),(.74,337,10,.21),
                                 (1.07,671,14,.14),(1.33,361,12,.18),(1.8,486,9,.17),
                                 (2.1,263,7,.21),(2.41,529,5,.11),(2.65,345,2,.073)):
        for j in range(amount):
            start = round(RATE*(at+rng.uniform(.012,.33)*j/amount))
            f = freq*(rng.uniform(.8,1.14) if not j else rng.uniform(.73,2.1))
            amp = level*(1+1.24*speed[start])*(1 if not j else rng.uniform(.25,.78))
            decay = rng.uniform(.025,.051)*sqrt(395/f)
            rise = rng.uniform(.18,.46)
            for k in range(min(count-start,round(6*decay*RATE))):
                t = k/RATE
                phase = tau*f*(t+rise*(t+decay*(exp(-t/decay)-1)))
                env = (1-exp(-t/.004))**2*exp(-t/decay)
                dry[start+k] += amp*env*(sin(phase)+.097*sin(2.02*phase))

    # Damped, non-periodic reflections suggest a larger space in mono.
    mix = dry.copy()
    for lag,gain,hz in ((.031,.22,1100),(.068,-.16,890),(.127,.14,720),
                        (.213,.13,560),(.297,-.091,430),(.421,.061,380)):
        lp = 0.
        delay = round(lag*RATE)
        k = 1-exp(-tau*hz/RATE)
        for i in range(delay,count):
            lp += k*(dry[i-delay]-lp)
            mix[i] += gain*lp
    for i in range(round(.32*RATE)):
        fade = sin(pi*.5*i/(.32*RATE))**2
        mix[-1-i] *= fade
    with wave.open(str(ART/"dive_plunge.wav"),"wb") as stream:
        stream.setparams((1,2,RATE,0,"NONE","not compressed"))
        stream.writeframes(pcm(mix,.78))


def ocean():
    rng = Random(8783)
    count = RATE*SECONDS
    mix = [0.]*count
    # Noise at six scales. Each is circularly low-passed to avoid hiss, even
    # on small speakers. Warm up on the end of the loop before writing it.
    for cutoff,level in ((43,.30),(89,.55),(157,.60),(258,.29),(559,.15),(928,.04)):
        source = [rng.uniform(-1,1) for _ in range(count)]
        lo = 1-exp(-tau*cutoff/RATE)
        hi = 1-exp(-tau*max(31,cutoff*.48)/RATE)
        a,b,c = 0.,0.,0.
        for i in range(-RATE//3,count):
            a += lo*(source[i]-a)
            b += lo*(a-b)
            c += hi*(b-c)
            if i>=0:
                mix[i] += level*(b-c)*sqrt(RATE/cutoff)
    for i,x in enumerate(mix):
        p = tau*i/count
        swell = .57+.074*sin(p*3-.5)+.056*cos(p*5+1)+.022*sin(p*13)
        mix[i] = x*swell+.09*sin(1814*p+.83*cos(2*p))+.067*sin(2721*p+.36*sin(3*p))
        mix[i] += .046*sin(4078*p+.45*sin(5*p))+.031*cos(5442*p+.68*cos(2*p))

    def call(start,duration,base,rise,fall,vibrato,volume):
        """Bowed contours with a delayed vibrato and a shifting formant."""
        phase = 0.
        for i in range(round(duration*RATE)):
            t = i/RATE
            u = t/duration
            frequency = base+rise*sin(pi*u**.86)-fall*u
            frequency *= 1+.014*sin(t*tau*vibrato+.65*sin(4*t))+.008*cos(4.5*t)
            phase += frequency*tau/RATE
            env = sin(pi*u)**1.35*(.77+.13*cos(t*5)+.1*sin(t*9))
            breath = .05*sin(phase*4+.27*sin(32*t))+.033*cos(phase*5)
            harmonics = (.20+.12*sin(7*u))*sin(phase*2)+.133*cos(phase*3)
            dry[(round(start*RATE)+i)%count] += volume*env*(sin(phase)+harmonics+breath)

    dry = [0.]*count
    call(2.06,4.36,134,83,27,3.8,.34)
    call(5.41,2.32,214,44,124,3.3,.19)
    call(13.71,3.85,275,111,126,4.7,.136)
    call(16.48,2.60,119,51,37,2.75,.224)
    call(22.78,4.09,154,158,56,4.12,.245)
    call(26.65,3.01,232,26,119,4.34,.235)

    for offset in (9.74,30.36):
        for i,s in enumerate(tone(1.46,844,.32,.017,.024)):
            dry[(round(offset*RATE)+i)%count] += .105*s

    # Short rising cavities passing the observation glass.
    for _ in range(19):
        at = rng.randrange(count)
        for _ in range(rng.randint(1,4)):
            at += round(RATE*rng.uniform(.058,.493))
            f,level = rng.uniform(260,1310),rng.uniform(.009,.049)
            for i,s in enumerate(tone(.139,f,.038,.085,-.45)):
                dry[(at+i)%count] += level*s

    # Circular early reflections and a diffuse dark tail. Varying delays
    # avoid a static comb filter, especially on the sonar's sustained note.
    for delay,amount in ((0,1),(.043,.112),(.101,.123),(.226,.193),(.409,.141),
                         (.569,-.091),(.785,.087),(1.134,.071),(1.303,.046),(1.684,.031)):
        lag = round(delay*RATE)
        for i in range(count):
            mix[i] += amount*dry[i-lag]
    # Place the codec boundary in a quiet zero crossing. This also keeps
    # players that independently window Vorbis packets from clicking.
    seam = min(range(128,RATE), key=lambda k:
               sum(mix[i]**2 for i in range(k-24,k+24)))
    mix = mix[seam:]+mix[:seam]
    for k in range(48):
        fade = sin(.5*pi*k/48)**2
        mix[k] *= fade
        mix[-1-k] *= fade
    return pcm(mix,.78)


if __name__ == "__main__":
    ART.mkdir(exist_ok=True,parents=True)
    plunge()
    if sys.argv[1:] == ["--plunge"]:
        sys.exit(0)
    cue("ok",[(0,523.25,.78,0),(.09,783.99,.84,0),(.166,1046.5,.37,0)])
    cue("retry",[(0,329.63,.93,.13),(.136,246.94,.76,.14)])
    encoder = sys.argv[1] if len(sys.argv)>1 else "ffmpeg"
    subprocess.run([encoder,"-v","error","-y","-f","s16le","-ar",str(RATE),"-ac","1",
                    "-i","pipe:0","-c:a","libvorbis","-b:a","32k","-metadata","LOOPSTART=0",
                    "-metadata",f"LOOPEND={SECONDS*RATE}", str(ART/"dive_ambience.ogg")],
                   input=ocean(),check=True)
