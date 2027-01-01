// MODÈLE COURT : remplace tout. Les temps viennent de la voix : w(bloc, phrase, 'motsansaccent', rang).
/* ===== décors : un nouveau toutes les 1 à 3 secondes, dans l'ordre du temps ===== */
PHOTO('kasB',-1,'zoom');
PHOTO('zelA',w(0,1,'voici')-.08,'etoile');
PHOTO('desB',w(0,1,'numero')-.05,'haut');
PHOTO('d:verre',w(1,0,'numero')-.08,'etoile');
PHOTO('kasA',w(1,0,'dait')-.05,'zoom');
PHOTO('kasB',w(1,1,'murs')-.05,'droite');
PHOTO('d:nuit',w(1,2,'numero')-.08,'etoile');
PHOTO('zelC',w(1,2,'bahia')-.05,'tour');
PHOTO('zelB',w(1,3,'ces')-.05,'bas');
PHOTO('d:royal',w(2,0,'abonnetoi')-.08,'carte');
PHOTO('zelA',w(2,0,'tu')-.05,'gauche');
PHOTO('d:verre',w(2,1,'et')-.06,'etoile');
PHOTO('desA',w(2,1,'dunes')-.05,'flash');
PHOTO('desB',w(2,2,'sable')-.05,'droite');
PHOTO('desA',w(2,2,'portes')-.05,'zoom');
/* ===== A : accroche, carte du Maroc ===== */
{const v=w(0,1,'voici'),c=CARTE(-.15);
CT([['Tu',w(0,0,'tu')],['prépares',w(0,0,'prepares')]],250,140,v-.12);CT([['un',w(0,0,'un')],['voyage',w(0,0,'voyage'),'g']],410,170,v-.1);
K(MEDINA,[[-.1,{x:540,y:2300}],[.6,{y:1640},'out'],[v-.1,{y:1620}],[v+.2,{y:2400},'in']],{fin:v+.2,flou:0});
K(c.h,[[-.1,{x:640,y:1050,s:2.5,rx:55,r:-24}],[.75,{x:555,y:1030,s:1,rx:16,r:0,ry:-6},'out'],[v-.15,{s:1.08,ry:8}],[v+.15,{s:3,o:0},'in']],{fin:v+.15,maj:c.maj,fl:4});son('coup',w(0,0,'maroc'),.9)}
/* ===== B : trois lieux, n° 1 verrouillé ===== */
{const v=w(0,1,'voici'),n=w(0,1,'numero'),f=w(1,0,'numero');
CT([['Trois',w(0,1,'trois'),'g'],['lieux',w(0,1,'lieux')]],330,170,f-.06);
LISTE([['3','Terre rouge','image'],['2','Zellige','etoile'],['1','La n° 1 arrive…','cadenas']],v+.1,f-.02,760);SECOUE(n,18);son('ding',n,.7)}
/* ===== C : n° 3 ===== */
{const n=w(1,0,'numero'),k=w(1,0,'la'),u=w(1,1,'murs'),f=w(1,2,'numero');
CHAPITRE('3','Aït Ben Haddou',n-.05,w(1,0,'trois'),k,f);
CT([['Terre',w(1,1,'terre')],['rouge',w(1,1,'rouge'),'g']],440,170,f-.05);
PIL('Classé à l’Unesco',w(1,1,'classes'),f-.04,540,1500,'n',{css:'font-size:72px'});son('tampon',w(1,1,'classes')+.05,.6)}
/* ===== D : n° 2 ===== */
{const n=w(1,2,'numero'),f=w(2,0,'abonnetoi');
CHAPITRE('2','Palais Bahia',n-.05,w(1,2,'deux'),w(1,2,'le'),f);
CT([['À',w(1,2,'a')],['Marrakech',w(1,2,'marrakech'),'g']],440,150,w(1,3,'regarde')-.04);
CT([['Regarde',w(1,3,'regarde')],['ces',w(1,3,'ces')]],440,140,f-.05);CT([['motifs',w(1,3,'motifs'),'g']],610,190,f-.04);
OBJ(ROSACE(820),w(1,3,'motifs'),f,540,1180,{r:-90,dy:300},{s:3,o:0});LANTERNES(w(1,3,'regarde'),f-.05)}
/* ===== E : abonne-toi, juste avant la n° 1 ===== */
{const a=w(2,0,'abonnetoi'),d=w(2,0,'dismoi'),q=w(2,0,'tu'),f=w(2,1,'et');
CT([['Abonne-toi',a,'g']],440,170,d-.05);ABONNE(a,d-.02);
CT([['Dis-moi',d],['en',w(2,0,'en')]],330,130,q-.05);CT([['commentaire',w(2,0,'commentaire'),'g']],490,140,q-.04);
OBJ(TUILE('bulle',420),d,q,540,1080,{dy:700,r:-30},{y:-500});
CT([['Tu',q],['commences',w(2,0,'commences')]],330,130,f-.05);CT([['par',w(2,0,'par')],['lequel ?',w(2,0,'lequel'),'g']],490,150,f-.04);
LISTE([['3','Aït Ben Haddou','image'],['2','Palais Bahia','etoile'],['1','À toi de deviner…','cadenas']],q,f-.05,800)}
/* ===== F : n° 1, dernière phrase ; l'image finale reste lisible ===== */
{const n=w(2,1,'numero'),z=T.total+1,s=w(2,2,'sable');
CHAPITRE('1','Dunes de Merzouga',n-.05,w(2,1,'un'),w(2,1,'les'),z);
CT([['Du',w(2,2,'du')],['sable',s,'g']],450,190,w(2,2,'aux')-.04);CT([['à',w(2,2,'a')],['perte',w(2,2,'perte')],['de',w(2,2,'de')],['vue',w(2,2,'vue')]],630,120,w(2,2,'aux')-.03);
CT([['Aux',w(2,2,'aux')],['portes',w(2,2,'portes')]],450,150,z);CT([['du',w(2,2,'du',1)],['Sahara',w(2,2,'sahara'),'g']],620,170,z);son('coup',w(2,2,'sahara'),.8);SECOUE(w(2,2,'sahara'),16)}
/* ===== frises de zellige en haut et en bas ===== */
FRISES();
