# Bruitages de synthèse (aucune musique) : lit sons.json, écrit sons.wav
import json,numpy as np,wave
from numpy.fft import rfft,irfft,rfftfreq
SR=48000;rg=np.random.default_rng(3);T=json.load(open('temps.json'))['total'];N=int(T*SR);out=np.zeros((N+SR*3,2))
tt=lambda d:np.arange(int(d*SR))/SR
def bande(x,a,b):
    X=rfft(x);f=rfftfreq(len(x),1/SR);X*=np.exp(-np.maximum(0,(a-f)/(a*.3+1))**2)*np.exp(-np.maximum(0,(f-b)/(b*.3))**2);return irfft(X,len(x))
def souffle(d=.55,a=250,b=3800):
    t=tt(d);x=rg.standard_normal(len(t));lo=bande(x,a,900);hi=bande(x,1200,b);e=np.sin(np.pi*(t/d)**.75)**2.4;m=np.sin(np.pi*t/d);y=(lo*1.5*(1-m*.4)+hi*m)*e;return y/abs(y).max()*.42
def pop():t=tt(.13);return np.sin(2*np.pi*(420*t+900*t*t*2.2))*np.exp(-t*38)*.5
def touche():t=tt(.05);return bande(rg.standard_normal(len(t)),1400,5200)*np.exp(-t*130)*.75
def coup():t=tt(.6);k=np.sin(2*np.pi*(48*t+5.2*(1-np.exp(-t*26))))*np.exp(-t*7.5);c=bande(rg.standard_normal(len(t)),500,2600)*np.exp(-t*60)*.35;return(k*.85+c)
def tampon():a=coup();t=tt(.6);return a*1.05+bande(rg.standard_normal(len(t)),250,2200)*np.exp(-t*30)*.8
def ding():t=tt(1.1);return sum(g*np.sin(2*np.pi*f*t)*np.exp(-t*k) for f,g,k in[(1318,.26,5),(1976,.17,6),(2637,.08,9)])*np.minimum(1,t*400)
def met(L,d):
    o=np.zeros(int(d*SR))
    for t,x in L:i=int(t*SR);o[i:i+len(x)]+=x[:len(o)-i]
    return o
def cle():
    t=tt(.16);c=lambda f:np.sin(2*np.pi*f*t)*np.exp(-t*45)*.3+bande(rg.standard_normal(len(t)),1500,5000)*np.exp(-t*90)*.6
    return met([(0,c(1900)),(.17,c(1500)),(.33,c(2300)*1.2)],.7)
def barriere():t=tt(.7);m=np.sin(2*np.pi*(110*t+95*t*t))*.16*np.minimum(1,t*30)*np.minimum(1,(.7-t)*12);return m+souffle(.7)*.5
def vague():
    d=2.0;t=tt(d);x=bande(rg.standard_normal(len(t)),70,1700);e=np.minimum(1,t/.45)**1.6*np.exp(-np.maximum(0,t-.5)*2.1);y=x*e;return y/abs(y).max()*.8
def fusee():return souffle(1.0,90,2600)*1.5
def epee():
    t=tt(.8);m=sum(g*np.sin(2*np.pi*f*t)*np.exp(-t*k) for f,g,k in[(2210,.17,7),(3370,.13,9),(4730,.07,12),(1480,.1,6)]);c=coup()*.7;m[:len(c)]+=c;return m+bande(rg.standard_normal(len(t)),2000,7000)*np.exp(-t*55)*.4
SONS=('souffle','pop','touche','coup','tampon','ding','cle','barriere','vague','fusee','epee')
av=-9;nb=0
for n,t,v in sorted(json.load(open('sons.json')),key=lambda x:x[1]):
    if n=='souffle' and t-av<.12: continue
    if n=='souffle': av=t; t-=.16
    if n not in SONS: raise SystemExit(f'Bruitage inconnu : {n}. Choix : '+', '.join(SONS))
    x=globals()[n]()*v; i=max(0,int(t*SR)); p=rg.uniform(-.35,.35) if n in('pop','touche','souffle') else 0
    m=min(len(x),len(out)-i); out[i:i+m,0]+=x[:m]*(1-p)**.5; out[i:i+m,1]+=x[:m]*(1+p)**.5; nb+=1
out=np.tanh(out[:N]*.9)*.75
w=wave.open('sons.wav','wb');w.setparams((2,2,SR,0,'NONE',''));w.writeframes((out*32767).astype('<i2').tobytes());print(nb,'bruitages',abs(out).max())
