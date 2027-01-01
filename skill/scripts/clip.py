# python clip.py video.mp4 nom [debut] [duree] : prépare une vidéo pour TEL(...) ou ECRAN(...) avec CLIP('nom',...)
import sys as _s; _s.stdout.reconfigure(encoding="utf-8"); _s.stderr.reconfigure(encoding="utf-8")
import sys,subprocess,os,re,json,shutil
v,nom,*r=sys.argv[1:]
if not re.fullmatch(r'[a-z0-9_-]+',nom): sys.exit('nom : lettres minuscules, chiffres, tirets')
d=f'clips/{nom}';shutil.rmtree(d,ignore_errors=True);os.makedirs(d)
subprocess.run(['ffmpeg','-v','error','-y',*(['-ss',r[0]] if r else []),*(['-t',r[1]] if len(r)>1 else []),'-i',v,'-vf','fps=30,scale=w=1200:h=1200:force_original_aspect_ratio=decrease','-q:v','3',d+'/%05d.jpg'],check=True)
C={x:len(os.listdir('clips/'+x)) for x in os.listdir('clips')};open('clips.js','w').write('window.CLIPS='+json.dumps(C)+';');print(C)
subprocess.run(['ffmpeg','-v','error','-y','-framerate','30','-i',d+'/%05d.jpg','-vf','fps=1,scale=200:-1,tile=10x4:padding=4','-frames:v','1',f'clips-{nom}.jpg']);print(f'aperçu : clips-{nom}.jpg (une image par seconde)')
