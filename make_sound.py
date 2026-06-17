import math, wave, struct, os, random
BASE=os.path.dirname(os.path.abspath(__file__))
OUT=os.path.join(BASE,'assets')
os.makedirs(OUT, exist_ok=True)
SR=48000
DUR=6.0
N=int(SR*DUR)
random.seed(3)

def env(t):
    # cinematic swell + hit pulses
    swell=min(1,t/1.2)*(1-min(1,max(0,t-5.2)/.8))
    pulse=sum(math.exp(-((t-x)/0.055)**2) for x in [0.3,1.4,2.55,3.7,4.85,5.55])
    return 0.18*swell + 0.12*pulse

def tone(freq,t,phase=0):
    return math.sin(2*math.pi*freq*t+phase)

samples=[]
for i in range(N):
    t=i/SR
    # deep drone, rising harmonic, metallic plasma shimmer
    sub=0.46*tone(48,t) + 0.22*tone(72,t,0.4)
    rise=0.18*tone(120+38*t/DUR,t)
    shimmer=0.0
    for k,f in enumerate([360,512,760,980,1320]):
        shimmer += 0.026*tone(f+18*math.sin(t*1.7+k),t,k)
    # filtered-ish noise bursts at impacts
    burst=0
    for x in [0.3,1.4,2.55,3.7,4.85,5.55]:
        g=math.exp(-((t-x)/0.045)**2)
        burst += g*(random.random()*2-1)*0.16
    s=(sub+rise+shimmer)*env(t)+burst
    # soft limiter
    s=math.tanh(s*1.5)*0.72
    samples.append(s)

path=os.path.join(OUT,'kinetic_forge_sound.wav')
with wave.open(path,'w') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    for i,s in enumerate(samples):
        t=i/SR
        pan=0.22*math.sin(t*math.pi*0.7)
        l=s*(1-pan); r=s*(1+pan)
        w.writeframes(struct.pack('<hh', int(max(-1,min(1,l))*32767), int(max(-1,min(1,r))*32767)))
print(path)
