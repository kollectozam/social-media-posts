import numpy as np, wave, sys, os
SR=48000; out=sys.argv[1]; rng=np.random.default_rng(7)
def save(n,x):
    x=np.clip(x/ (np.max(np.abs(x))+1e-9)*0.9,-1,1); s=(x*32767).astype(np.int16)
    st=np.stack([s,s],1)
    with wave.open(os.path.join(out,n+'.wav'),'w') as w: w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes(st.tobytes())
def t(d): return np.arange(int(SR*d))/SR
def lp(x,a):  # one-pole lowpass with time-varying coef array or scalar
    y=np.zeros_like(x); a=np.broadcast_to(a,x.shape); p=0.
    for i in range(len(x)): p+=a[i]*(x[i]-p); y[i]=p
    return y
def env(n,att,rel): e=np.ones(n); a=int(att*SR); r=int(rel*SR); e[:a]=np.linspace(0,1,a); e[-r:]*=np.linspace(1,0,r)**2; return e
# whoosh
T=t(0.55); n=rng.standard_normal(len(T)); cut=0.02+0.35*np.sin(np.pi*T/T[-1])**2
w=lp(n,cut)-lp(n,cut*0.15); save('whoosh',w*np.sin(np.pi*T/T[-1])**1.5)
# impact / boom
T=t(1.2); f=55+90*np.exp(-T*18); ph=2*np.pi*np.cumsum(f)/SR
b=np.sin(ph)*np.exp(-T*3.2)+0.6*lp(rng.standard_normal(len(T)),0.08)*np.exp(-T*14)
save('impact',np.tanh(b*2.2))
# pop
T=t(0.12); f=900*np.exp(-T*30)+300; save('pop',np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-T*40))
# tick
T=t(0.04); save('tick',np.sin(2*np.pi*2400*T)*np.exp(-T*160)+0.3*rng.standard_normal(len(T))*np.exp(-T*300))
# riser
T=t(1.6); f=200*np.exp(T*1.6); r=0.5*np.sin(2*np.pi*np.cumsum(f)/SR)+0.5*lp(rng.standard_normal(len(T)),np.linspace(0.01,0.5,len(T)))
save('riser',r*(T/T[-1])**2)
# shimmer / ding (hit reveal)
T=t(1.4); d=sum(np.sin(2*np.pi*fr*T)*np.exp(-T*k) for fr,k in [(1318.5,3),(1975.5,4),(2637,5),(3951,7)])
save('ding',d*env(len(T),0.005,0.3))
# cash / coin
T=t(0.5); c=sum(np.sin(2*np.pi*fr*T)*np.exp(-T*9) for fr in [2093,2637,3136]); c[int(0.08*SR):]+=0.8*sum(np.sin(2*np.pi*fr*T[:-int(0.08*SR)])*np.exp(-T[:-int(0.08*SR)]*9) for fr in [2637,3520])
save('coin',c)
# rip (pack tear): crackly noise burst
T=t(0.45); n=rng.standard_normal(len(T)); cr=(rng.random(len(T))<0.08)*rng.standard_normal(len(T))*3
r=(lp(n,0.6)-lp(n,0.05))+cr; save('rip',r*np.exp(-((T-0.15)/0.12)**2))
# glitch
T=t(0.25); g=np.sign(np.sin(2*np.pi*np.repeat(rng.integers(200,1600,10),len(T)//10+1)[:len(T)]*T))*0.5; save('glitch',g*env(len(T),0.002,0.05))
# background beat 100s @ 128bpm (kick, clap, hats, bass pulse)
bpm=128; beat=60/bpm; L=40; mix=np.zeros(int(SR*L))
kT=t(0.35); kick=np.sin(2*np.pi*np.cumsum(45+120*np.exp(-kT*30))/SR)*np.exp(-kT*8)
hT=t(0.05); hat=(lp(rng.standard_normal(len(hT)),0.9)-lp(rng.standard_normal(len(hT)),0.3))*np.exp(-hT*90)
cT=t(0.2); clap=lp(rng.standard_normal(len(cT)),0.4)*np.exp(-cT*25)
bT=t(beat/2); 
notes=[41.2,41.2,49.0,36.7]
def add(x,at,g):
    i=int(at*SR); j=min(len(mix),i+len(x)); mix[i:j]+=g*x[:j-i]
nb=int(L/beat)
for k in range(nb):
    tt=k*beat; add(kick,tt,1.0)
    if k%2==1: add(clap,tt,0.35)
    add(hat,tt+beat/2,0.25); add(hat,tt+beat/4*3,0.12)
    fr=notes[(k//4)%4]*2; bs=np.tanh(3*np.sin(2*np.pi*fr*bT))*np.exp(-bT*6)
    add(bs,tt+beat/2,0.35)
# pad
pT=np.arange(len(mix))/SR; pad=sum(np.sin(2*np.pi*f*pT+np.sin(pT*0.3+i)) for i,f in enumerate([164.8,196,246.9,329.6]))
mix+=0.05*pad; save('beat',np.tanh(mix*0.9))
