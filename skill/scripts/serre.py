# python serre.py [blocs...] : brut/bN.wav -> bN.wav, tous les silences raccourcis à 0,13 s
import sys,glob,re,os,wave,numpy as np
sys.stdout.reconfigure(encoding='utf-8');MAXI=float(os.environ.get('SILENCE','.13'))
def serre(x,sr):
    h=sr//200;e=np.array([(x[j:j+h]**2).mean()**.5 for j in range(0,len(x)-h,h)]);c=e<np.percentile(e,95)*.035;out=[];i=0;f=int(.006*sr)
    while i<len(c):
        j=i
        while j<len(c) and c[j]==c[i]: j+=1
        s=x[i*h:j*h].copy()
        if c[i]:
            n=int((0 if i==0 else .04 if j==len(c) else MAXI)*sr)
            if len(s)>n:
                a=s[:n*2//3];b=s[len(s)-(n-n*2//3):] if n else s[:0];k=min(f,len(a),len(b))
                if k>8: a[-k:]*=np.linspace(1,0,k);b[:k]*=np.linspace(0,1,k)
                s=np.concatenate([a,b])
        out.append(s);i=j
    return np.concatenate(out)
for i in sys.argv[1:] or sorted(re.findall(r'b(\d+)\.wav',' '.join(glob.glob('brut/b*.wav')))):
    w=wave.open(f'brut/b{i}.wav');sr=w.getframerate();x=np.frombuffer(w.readframes(w.getnframes()),'<i2').astype(np.float32);y=serre(x,sr)
    o=wave.open(f'b{i}.wav','wb');o.setparams((1,2,sr,0,'NONE',''));o.writeframes(np.clip(y,-32767,32767).astype('<i2').tobytes());o.close();print(f'bloc {i} : {len(x)/sr:.1f} s -> {len(y)/sr:.1f} s sans blanc')
