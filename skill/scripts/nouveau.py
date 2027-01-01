# python nouveau.py dossier-du-projet : crée un projet prêt à modifier et vérifie les outils
import sys as _s; _s.stdout.reconfigure(encoding="utf-8"); _s.stderr.reconfigure(encoding="utf-8")
import sys,shutil,pathlib,subprocess
K=pathlib.Path(__file__).resolve().parent.parent;D=pathlib.Path(sys.argv[1])
if D.exists() and any(D.iterdir()): sys.exit(f'{D} existe déjà et contient des fichiers.')
for o in ('node','ffmpeg','ffprobe'):
    if not shutil.which(o): sys.exit(f'Il manque {o}.')
if int(subprocess.run(['node','-p','process.versions.node.split(".")[0]'],capture_output=True,text=True).stdout)<22: sys.exit('Node 22 ou plus est nécessaire.')
try: import numpy,faster_whisper,PIL
except ImportError as e: sys.exit(f'Il manque {e.name} : python -m pip install numpy faster-whisper pillow')
shutil.copytree(K/'modele',D,dirs_exist_ok=True);(D/'images').mkdir(exist_ok=True);print('Projet créé :',D.resolve())
