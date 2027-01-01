// Moteur : tout est calculé à partir du temps t (secondes). Aucune animation CSS, aucun setTimeout :
// la même seconde donne toujours la même image, donc le rendu peut se faire image par image.
const LARG=T.projet.largeur,HAUT=T.projet.hauteur,CX=LARG/2,CY=HAUT/2;
document.body.style.width=LARG+'px';document.body.style.height=HAUT+'px';
for(const[k,v]of Object.entries(T.projet.couleurs||{}))document.documentElement.style.setProperty('--'+k,v);
/* ---- mots de la voix : w(bloc, phrase, 'motsansaccent', rang) = seconde où le mot est dit ---- */
const W=T.blocs.map((b,i)=>b.map(w=>({...w,k:w.m.toLowerCase().normalize('NFD').replace(/[^a-z0-9]/g,''),d:w.d+T.off[i],f:w.f+T.off[i]})));
const w=(b,p,m,q=0)=>{let L=W[b].filter(x=>x.p===p&&x.k===m);if(!L[q])L=W[b].filter(x=>x.p===p&&x.k.startsWith(m));if(!L[q])throw Error(`mot introuvable : bloc ${b}, phrase ${p}, « ${m} » (rang ${q}). Mots : ${W[b].filter(x=>x.p===p).map(x=>x.k).join(' ')}`);return L[q].d};
/** MOTSV(bloc, phrase, de, a, styles) : les mots de la phrase, déjà calés, pour MOTS(). styles : {rang:'g'} */
const MOTSV=(b,p,de=0,a=99,st={})=>W[b].filter(x=>x.p===p).slice(de,a).map((x,i)=>[x.m,x.d,st[i]||'']);
const cl=x=>Math.max(0,Math.min(1,x));
const EZ={io:x=>x<.5?8*x**4:1-(-2*x+2)**4/2,out:x=>x>=1?1:1-2**(-10*x),in:x=>x**3,back:x=>1+2.4*(x-1)**3+1.4*(x-1)**2,lin:x=>x,ress:x=>1-Math.exp(-6.5*x)*Math.cos(11*x)*(1-x)};
const EL=[],SON=[],FD=[],SEC=[];const son=(n,t,v=1)=>SON.push([n,+t.toFixed(3),v]);
/** secousse de caméra */const SECOUE=(t,a=22)=>SEC.push([t,a]);
const DEF={x:CX,y:CY,s:1,sx:1,sy:1,r:0,rx:0,ry:0,o:1};
/** K(html, [[temps,{valeurs},courbe],...], options) : un élément et ses images clés. La valeur est ATTEINTE au temps donné.
 *  options : c classe, css, fin (disparition), fl (flottement), maj(t, noeud), flou:0 (sans flou de vitesse), gauche:1 (x = bord gauche) */
let nf=0;function K(html,cle,opt={}){const d=document.createElement('div');d.className='e '+(opt.c||'');if(opt.css)d.style.cssText+=opt.css;d.innerHTML=html;document.getElementById('els').append(d);
 let prec={...DEF};const k=cle.map(([t,v,e])=>{if(!Number.isFinite(t))throw Error('temps invalide pour '+html.slice(0,60));if(e&&!EZ[e])throw Error('courbe inconnue : '+e);prec={...prec,...v};return{t,v:prec,e:EZ[e||'io']}});for(let i=1;i<k.length;i++)if(k[i].t<=k[i-1].t)k[i].t=k[i-1].t+.02;const n=nf++;
 document.getElementById('defs').insertAdjacentHTML('beforeend',`<filter id="f${n}" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="0 0"/></filter>`);
 const E={d,k,fin:opt.fin??1e9,fl:opt.fl??0,ph:n*1.7,g:document.querySelector(`#f${n} feGaussianBlur`),n,maj:opt.maj,flou:opt.flou!==0,gauche:opt.gauche};EL.push(E);return E}
const val=(E,t)=>{const k=E.k;let i=0;while(i<k.length-1&&t>=k[i+1].t)i++;const A=k[i],B=k[i+1];const o={...A.v};if(B&&t>A.t){const p=B.e(cl((t-A.t)/(B.t-A.t)));for(const c in o)o[c]=A.v[c]+(B.v[c]-A.v[c])*p}
 if(E.fl){o.y+=Math.sin(t*1.7+E.ph)*E.fl;o.r+=Math.sin(t*1.3+E.ph)*E.fl*.06;o.ry+=Math.sin(t*1.1+E.ph)*E.fl*.3}return o};
/** MOTS([[mot,temps,classe],...], {x,y,taille,c,fin,sort}) : les mots arrivent un par un, sur la voix */
function MOTS(L,o){const E=K(L.map(([m,,c])=>`<span class="${c||''}">${m}</span>`).join(''),o.cle||[[L[0][1]-.2,{x:o.x??CX,y:o.y??CY}],...(o.sort?[[o.fin-.28,{}],[o.fin,o.sort,'in']]:[])],{c:'t '+(o.c||''),css:`font-size:${o.taille||130}px`,fin:o.fin,flou:o.flou,maj:t=>{[...E.d.children].forEach((s,i)=>{const p=EZ.out(cl((t-L[i][1]+.09)/.42));s.style.opacity=cl(p*1.5);s.style.transform=`translateY(${(1-p)*90}px) scale(${.8+.2*p})`;s.style.filter=p<.97?`blur(${(1-p)*16}px)`:''})}});return E}
/** FOND(classe, temps, x, y) : le nouveau fond s'ouvre en cercle depuis un point. noir creme or gris rouge vert violet bleu */
function FOND(c,t,x=CX,y=CY,d=.55){const e=document.createElement('div');e.className='fond '+c;if(['noir','violet','bleu'].includes(c))e.innerHTML='<div class="arc" style="left:-500px;top:-700px"></div><div class="arc" style="left:900px;top:100px"></div><div class="arc" style="left:300px;top:-1000px"></div>';document.getElementById('fonds').append(e);FD.push({e,t,x,y,d});if(t>.1)son('souffle',t,.8)}
/** CLIP('nom', imageDepart(s), temps, vitesse) : la vidéo préparée par clip.py */
const CLIP=(n,f0,t0,v=1)=>{const m=(window.CLIPS||{})[n];if(!m)throw Error(`clip inconnu : ${n}. Lance clip.py.`);return t=>`clips/${n}/${String(Math.max(1,Math.min(m,1+Math.round((f0+(t-t0)*v)*30)))).padStart(5,'0')}.jpg`};
const VID=[];const video=(c,cle,clip,opt)=>{const E=K('<div><img><div class="reflet"></div></div>',cle,{c,...opt});E.clip=typeof clip==='string'?()=>clip:clip;VID.push(E);return E};
/** TEL / ECRAN : téléphone ou fenêtre d'ordinateur en relief ; clip = CLIP(...) ou 'images/photo.png' */
const TEL=(cle,clip,opt={})=>video('tel',cle,clip,opt),ECRAN=(cle,clip,opt={})=>video('ecran',cle,clip,opt);
/** Titre qui monte lettre par lettre */
function LETTRES(txt,t,{x=CX,y=CY,taille=300,c='g',fin=1e9,sort={y:-300}}={}){const m=document.createElement('canvas').getContext('2d');m.font=`900 ${taille}px O`;const ls=-.02*taille,L=[...txt].map(l=>m.measureText(l).width+ls),tot=L.reduce((a,b)=>a+b,0);let X=x-tot/2;[...txt].forEach((l,i)=>{const cx=X+L[i]/2;X+=L[i];if(l===' ')return;const d=t-.05+i*.055;K(l,[[d-.12,{x:cx,y:y+800,r:25,rx:70}],[d+.42,{y,r:0,rx:0},'back'],...(fin<1e8?[[fin-.3+i*.015,{}],[fin+i*.015,sort,'in']]:[])],{c:'t '+c,css:`font-size:${taille}px`,fin:fin+.3});if(i%2)son('pop',d+.12,.4)})}
/** Gros tampon qui s'écrase */
function TAMPON(txt,t,fin,{couleur='#14883f',r=-8,taille=270,x=CX,y=CY}={}){son('tampon',t);SECOUE(t,30);return K(txt,[[t-.1,{x,y,s:3.4,r:r*2.5,o:0}],[t+.1,{s:1,r,o:1},'in'],[fin-.35,{s:1.05}],[fin,{y:y-900,r:r*2},'in']],{c:'tampon',css:`background:${couleur};font-size:${taille}px`,fin})}
/** Champ où le texte se tape tout seul */
function SAISIE(txt,t,fin,{x=CX,y=CY,largeur=1130,duree=1}={}){for(let i=0;i<9;i++)son('touche',t+i*duree/9,.5);const E=K('<span></span><i style="display:inline-block;width:5px;height:46px;background:currentColor;vertical-align:-8px;margin-left:4px"></i>',[[t-.45,{x,y:y+500,s:.6}],[t+.05,{y,s:1},'ress'],[fin-.3,{}],[fin,{s:.1,o:0},'in']],{c:'pil',css:`width:${largeur}px;height:118px;padding:34px 48px 0;font-size:52px`,fin,maj:q=>{E.d.children[0].textContent=txt.slice(0,Math.floor(cl((q-t)/duree)*txt.length));E.d.children[1].style.opacity=q%.5<.3?1:0}});return E}
function CONFETTIS(t,fin,{x=CX,y=CY,nb=34,couleurs=['#ffcb52','#ff5fa8','#5fd0ff','#8df07a']}={}){for(let i=0;i<nb;i++){const A=i*2.39,R=520+(i*137%600);K('',[[t,{x,y,s:0}],[t+.8,{x:x+Math.cos(A)*R*1.4,y:y+Math.sin(A)*R*.8,s:1,r:i*70},'out'],[fin,{y:y+160+Math.sin(A)*R*.8,r:i*70+300},'lin']],{css:`width:${18+i%3*8}px;height:30px;border-radius:5px;background:${couleurs[i%couleurs.length]}`,fin,flou:0})}}
/** Trait qui se dessine sous un mot */
const TRAIT=(t,x,y,larg,fin,couleur='var(--accent)')=>K('',[[t,{x,y,sx:0}],[t+.4,{sx:1},'out'],[fin-.12,{}],[fin,{o:0}]],{c:'trait',css:`width:${larg}px;background:${couleur}`,fin,flou:0,gauche:1});

window.rendre=async t=>{
 for(const f of FD){const k=EZ.io(cl((t-f.t)/f.d)),on=t>=f.t&&!FD.some(g=>g!==f&&g.t>=f.t&&FD.indexOf(g)>FD.indexOf(f)&&t>=g.t+g.d);f.e.style.visibility=on?'visible':'hidden';if(on){if(f.tf)f.e.style.clipPath='none';else if(f.st){const R=k*2500,A=(1-k)*70;f.e.style.clipPath=k>=1?'none':'polygon('+[...Array(16)].map((_,i)=>{const q=i%2?R*.7654:R,a=(i*22.5+A)*Math.PI/180;return`${f.x+q*Math.cos(a)}px ${f.y+q*Math.sin(a)}px`}).join(',')+')'}else if(f.rc){const q=1-k,R=f.rc;f.e.style.clipPath=k>=1?'none':`inset(${(R.y-R.h/2)*q}px ${(LARG-R.x-R.w/2)*q}px ${(HAUT-R.y-R.h/2)*q}px ${(R.x-R.w/2)*q}px round ${60*q}px)`}else f.e.style.clipPath=k>=1?'none':`circle(${k*2700}px at ${f.x}px ${f.y}px)`;if(f.maj)f.maj(t,f.e);if(!f.ph)[...f.e.children].forEach((a,i)=>a.style.transform=`translate(${Math.sin(t*.45+i*2)*110}px,${Math.cos(t*.38+i)*90}px) rotate(${(a.dataset.r||0)*1+Math.sin(t*.3+i)*7}deg)`)}}
 let sx=0,sy=0,sr=0;for(const[u,a]of SEC){const d=t-u;if(d>=0&&d<.5){const k=a*Math.exp(-d*9);sx+=Math.sin(d*95)*k;sy+=Math.cos(d*80)*k;sr+=Math.sin(d*70)*k*.02}}
 document.getElementById('els').style.transform=document.getElementById('fonds').style.transform=`translate(${sx}px,${sy}px) rotate(${sr}deg) scale(${1+(Math.abs(sx)+Math.abs(sy))/700})`;
 for(const E of EL){const on=t>=E.k[0].t&&t<E.fin;E.d.style.visibility=on?'visible':'hidden';if(!on)continue;
  const v=val(E,t);E.d.style.opacity=v.o;E.d.style.transform=`translate(${v.x}px,${v.y}px) translate(${E.gauche?0:-50}%,-50%) perspective(1700px) rotateX(${v.rx}deg) rotateY(${v.ry}deg) rotate(${v.r}deg) scale(${v.s*v.sx},${v.s*v.sy})`;
  if(E.maj)E.maj(t,E.d);
  // flou de vitesse, calculé d'après le vrai déplacement
  if(E.flou){const h=1/240,A=val(E,t-h),B=val(E,t+h),a=-v.r*Math.PI/180,vx=(B.x-A.x)/(2*h),vy=(B.y-A.y)/(2*h),vs=Math.abs(B.s-A.s)/(2*h)*60,q=.0052/Math.max(.3,v.s);const bx=Math.min(48,Math.abs(vx*Math.cos(a)-vy*Math.sin(a))*q+vs*q),by=Math.min(48,Math.abs(vx*Math.sin(a)+vy*Math.cos(a))*q+vs*q);if(bx+by>1.2){E.g.setAttribute('stdDeviation',bx.toFixed(1)+' '+by.toFixed(1));E.d.style.filter=`url(#f${E.n})`}else E.d.style.filter=''}
 }
 const A=[];for(const E of VID){if(E.d.style.visibility==='hidden')continue;const im=E.d.querySelector('img'),u=E.clip(t);if(im.getAttribute('src')!==u){im.src=u;A.push(im.decode().catch(()=>{throw Error('image introuvable : '+u)}))}}
 await Promise.all(A);return 1};
/** Contrôle : textes posés (immobiles) qui sortent du cadre ou se chevauchent. À appeler après rendre(t). */
window.controler=t=>{const B=[],pb=[];for(const E of EL){if(E.d.style.visibility==='hidden'||!E.d.matches('.t,.pil,.tampon'))continue;const v=val(E,t),a=val(E,t-.05),b=val(E,t+.05);if(v.o<.8||Math.abs(a.x-b.x)+Math.abs(a.y-b.y)>14||Math.abs(a.s-b.s)>.06)continue;const mots=[...E.d.children].filter(s=>s.tagName==='SPAN'&&+(s.style.opacity||1)>.8);if(E.d.children.length&&!mots.length)continue;const r=E.d.getBoundingClientRect(),n=E.d.textContent.trim().slice(0,30);if(!n)continue;if(r.left<24||r.right>LARG-24||r.top<16||r.bottom>HAUT-16)pb.push(`hors cadre : « ${n} » (${Math.round(r.left)}..${Math.round(r.right)}, ${Math.round(r.top)}..${Math.round(r.bottom)})`);B.push([n,r])}
 for(let i=0;i<B.length;i++)for(let j=i+1;j<B.length;j++){const[a,r]=B[i],[b,q]=B[j],x=Math.min(r.right,q.right)-Math.max(r.left,q.left),y=Math.min(r.bottom,q.bottom)-Math.max(r.top,q.top);if(x>12&&y>.22*Math.min(r.height,q.height))pb.push(`chevauchement : « ${a} » et « ${b} »`)}return pb};
window.SCENES=SON;window.CHANGEMENTS=()=>FD.map(f=>f.t);
