# python photo.py source.jpg nom [x y zoom teinte] : recadre en 9:16 et teinte rouge / or -> ph/nom.jpg
# x, y : place du cadre de 0 à 1 ; zoom : part de la hauteur gardée (1 = tout) ; teinte : 0 à 1 (.4 conseillé)
# python photo.py --planche : aperçu de toutes les photos, pour vérifier qu'aucune personne n'apparaît
import sys,os,glob
from PIL import Image,ImageDraw,ImageEnhance,ImageOps
if sys.argv[1]=='--planche':
    F=sorted(glob.glob('ph/*.jpg'));im=Image.new('RGB',(2100,(len(F)+5)//6*600));d=ImageDraw.Draw(im)
    for i,f in enumerate(F):
        t=Image.open(f);t.thumbnail((340,580));im.paste(t,(i%6*350,i//6*600+16));d.text((i%6*350,i//6*600+2),os.path.basename(f),fill='yellow')
    im.save('photos.jpg');sys.exit('photos.jpg')
src,nom=sys.argv[1:3];x,y,z,k=[float(v) for v in (sys.argv[3:]+['.5','.5','1','.4'][len(sys.argv)-3:])][:4]
im=ImageOps.exif_transpose(Image.open(src)).convert('RGB');W,H=im.size;h=int(H*z);w=int(h*9/16)
if w>W: w=W;h=int(w*16/9)
a=int((W-w)*x);b=int((H-h)*y);im=im.crop((a,b,a+w,b+h)).resize((1080,1920),Image.LANCZOS)
duo=ImageOps.colorize(ImageOps.grayscale(im),'#080102','#ffe9b8',mid='#a83a1c',midpoint=112);os.makedirs('ph',exist_ok=True)
ImageEnhance.Contrast(Image.blend(ImageEnhance.Color(im).enhance(.95),duo,k)).enhance(1.1).save(f'ph/{nom}.jpg',quality=88);print(f'ph/{nom}.jpg',(w,h),'pris dans',(W,H))
