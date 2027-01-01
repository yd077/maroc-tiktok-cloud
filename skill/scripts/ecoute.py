# python ecoute.py [blocs...] : réécoute la voix, signale les mots mal dits, puis place les blocs (temps.js)
import sys as _s; _s.stdout.reconfigure(encoding="utf-8"); _s.stderr.reconfigure(encoding="utf-8")
import sys,json,glob,difflib,re,unicodedata,wave
S=json.load(open('script.json',encoding='utf-8'));PJ=json.load(open('projet.json',encoding='utf-8'))
n=lambda x:re.sub(r'[^a-z0-9]','',unicodedata.normalize('NFD',x.lower()).encode('ascii','ignore').decode())
if '--temps' not in sys.argv:
    from faster_whisper import WhisperModel
    m=WhisperModel('small',device='cpu',compute_type='int8',cpu_threads=6)
    for i in (map(int,sys.argv[1:]) if len(sys.argv)>1 else range(len(S))):
        W=[x for s in m.transcribe(f'b{i}.wav',language=PJ.get('langue','fr'),word_timestamps=True)[0] for x in s.words]
        ref=[(k,x) for k,p in enumerate(S[i]) for x in p.split() if n(x)];a=[n(x) for _,x in ref];h=[n(x.word) for x in W];T=[None]*len(a)
        for op,i1,i2,j1,j2 in difflib.SequenceMatcher(None,a,h,autojunk=False).get_opcodes():
            if op!='equal': print(f'bloc {i} : écrit',' '.join(ref[x][1] for x in range(i1,i2)) or '-','| entendu',''.join(x.word for x in W[j1:j2]) or '-')
            for q in range(i2-i1):
                if j2>j1:
                    # plusieurs mots pour un groupe : on répartit
                    A,B=W[j1].start,W[j2-1].end
                    T[i1+q]=(W[j1+q].start,W[j1+q].end) if op=='equal' or i2-i1==j2-j1 else (A+(B-A)*q/(i2-i1),A+(B-A)*(q+1)/(i2-i1))
        last=0
        for q in range(len(a)):
            if T[q] is None: T[q]=(last,last)
            last=T[q][1]
        json.dump([dict(p=k,m=x,d=round(float(t[0]),3),f=round(float(t[1]),3)) for (k,x),t in zip(ref,T)],open(f'mots{i}.json','w',encoding='utf-8'),ensure_ascii=False)
B=[json.load(open(f'mots{i}.json',encoding='utf-8')) for i in range(len(S))];off=[];lon=[];t=PJ.get('debut',.05);P=PJ.get('pauses',{})
for i in range(len(S)):
    w=wave.open(f'b{i}.wav');L=min(w.getnframes()/w.getframerate(),max(x['f'] for x in B[i])+.12);off.append(round(t,3));lon.append(round(L,3));t+=L+.02+P.get(str(i),0)
total=round(t+PJ.get('fin',.3),2);json.dump(dict(off=off,longueurs=lon,total=total),open('temps.json','w'))
open('temps.js','w',encoding='utf-8').write('window.T='+json.dumps(dict(off=off,total=total,projet=PJ,blocs=B),ensure_ascii=False)+';')
print('Durée de la vidéo :',total,'s')
