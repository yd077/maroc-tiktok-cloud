# python finir.py "Nom de la video.mp4" : bruitages + mixage + assemblage + contrôles
import sys as _s; _s.stdout.reconfigure(encoding="utf-8"); _s.stderr.reconfigure(encoding="utf-8")
import sys,json,subprocess,re,os,pathlib
V=sys.argv[1];PJ=json.load(open('projet.json',encoding='utf-8'));T=json.load(open('temps.json'));N=len(T['off']);ici=pathlib.Path(__file__).parent;ff=['ffmpeg','-v','error','-y']
nb=int(T['total']*PJ.get('ips',60));L=len(os.listdir('img'))
if L!=nb: sys.exit(f'{L} images au lieu de {nb} : relance « rendu.mjs film ».')
subprocess.run([sys.executable,str(ici/'sons.py')],check=True)
def mesure(f):
    t=subprocess.run(['ffmpeg','-hide_banner','-i',f,'-vn','-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True,encoding='utf-8',errors='ignore').stderr
    return float(re.findall(r'I:\s+(-?[\d.]+) LUFS',t)[-1]),float(re.findall(r'Peak:\s+(-?[\d.]+|-inf)',t)[-1])
F=[]
for i in range(N): F.append(f"[{i}]atrim=0:{T['longueurs'][i]},volume={-18-mesure(f'b{i}.wav')[0]:.2f}dB,adelay={int(T['off'][i]*1000)}[v{i}]")
F.append(''.join(f'[v{i}]' for i in range(N))+f"amix=inputs={N}:normalize=0:duration=longest,apad=whole_dur={T['total']},aformat=channel_layouts=stereo,asplit[v][k]")
F.append(f'[{N}]volume=-9dB[s0];[s0][k]sidechaincompress=threshold=0.05:ratio=2.5:attack=5:release=140[s];[v][s]amix=inputs=2:normalize=0:duration=first,loudnorm=I=-14.5:TP=-1.5:LRA=11')
subprocess.run(ff+[x for i in range(N) for x in('-i',f'b{i}.wav')]+['-i','sons.wav','-filter_complex',';'.join(F),'-ar','48000','-ac','2','mix.wav'],check=True)
# l'encodage AAC ajoute des pointes : on limite avant
subprocess.run(ff+['-i','mix.wav','-af','acompressor=threshold=-18dB:ratio=2.5:attack=8:release=120:makeup=2dB,volume=3.3dB,lowpass=f=16000,aresample=192000,alimiter=limit=0.78:attack=5:release=80:level=false:latency=true,aresample=48000','-c:a','aac','-aac_tns','0','-aac_pns','0','-b:a','256k','son.m4a'],check=True)
subprocess.run(ff+['-framerate',str(PJ.get('ips',60)),'-i','img/%05d.jpg','-i','son.m4a','-c:v','libx264','-preset','fast','-crf','18','-pix_fmt','yuv420p','-c:a','copy','-movflags','+faststart','-shortest',V],check=True)
subprocess.run(ff+['-i',V,'-vf',f"fps={min(1,63/T['total']):.4f},scale=420:-1,tile=8x8:padding=3:color=gray",'-frames:v','1','planche.jpg'],check=True)
e=subprocess.run(['ffmpeg','-v','error','-i',V,'-f','null','-'],capture_output=True,text=True).stderr
p=json.loads(subprocess.run(['ffprobe','-v','error','-show_entries','stream=width,height,r_frame_rate:format=duration','-of','json',V],capture_output=True,text=True).stdout)
I,pk=mesure(V);d=float(p['format']['duration']);print(p['streams'][0],f"{d:.1f} s | volume {I} LUFS, pointe {pk} dB")
bl=[(float(a),float(b)) for a,b in re.findall(r'silence_end: ([\d.]+) \| silence_duration: ([\d.]+)',subprocess.run(['ffmpeg','-hide_banner','-i',V,'-vn','-af','silencedetect=n=-32dB:d=0.25','-f','null','-'],capture_output=True,text=True,encoding='utf-8',errors='ignore').stderr)]
pb=[x for x,c in [('lecture : '+e[:200],e),('durée inattendue',abs(d-T['total'])>.3),('pointe trop forte',pk>-.5),('blanc dans le son vers '+', '.join(f'{a-b:.1f} s ({b:.2f} s)' for a,b in bl),any(b>.45 if a>d-.3 else True for a,b in bl)),('volume inhabituel',not -19<I<-13)] if c]
print('PROBLÈME : '+' ; '.join(pb) if pb else 'Contrôles OK. Regarde planche.jpg.');sys.exit(bool(pb))
