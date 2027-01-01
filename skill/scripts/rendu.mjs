// node rendu.mjs test [secondes...]  : images d'essai + contrôle automatique des textes
// node rendu.mjs film                : toutes les images (img/)
import fs from 'fs'; import {pathToFileURL} from 'url'; import {ouvrir} from './commun.mjs';
const [mode='test',...arg]=process.argv.slice(2),pj=JSON.parse(fs.readFileSync('projet.json','utf8')),total=JSON.parse(fs.readFileSync('temps.json','utf8')).total,FPS=pj.ips||60,nb=Math.floor(total*FPS);
async function page(){const n=await ouvrir(pathToFileURL('scene.html').href,pj.largeur,pj.hauteur);
 if(n.erreurs.length){console.error('ERREUR dans la scène :\n'+n.erreurs.join('\n').slice(0,900));await n.fermer();process.exit(1)}
 await n.js("Promise.all([400,600,800,900].map(n=>document.fonts.load(n+' 40px O')).concat(document.fonts.load('40px M'),[...document.images].filter(i=>i.getAttribute('src')).map(i=>i.decode()))).then(()=>1)");
 n.photo=async(t,f)=>{await n.js(`rendre(${t})`);const d=await n.cmd('Page.captureScreenshot',{format:'jpeg',quality:93});fs.writeFileSync(f,Buffer.from(d.data,'base64'))};return n}
if(mode==='test'){fs.rmSync('essai',{recursive:true,force:true});fs.mkdirSync('essai');const p=await page();
 fs.writeFileSync('sons.json',JSON.stringify(await p.js('SCENES')));
 const L=arg.length?arg.map(Number):Array.from({length:Math.min(63,Math.ceil(total/1.05))},(_,i)=>.5+i*Math.max(1.05,total/63)).filter(t=>t<total);
 let k=0;for(const t of L)await p.photo(t,`essai/${String(k++).padStart(3,'0')}.jpg`);
 const vu=new Map();for(let t=.2;t<total;t+=.1){await p.js(`rendre(${t})`);for(const m of await p.js(`controler(${t})`)){const c=m.replace(/\(.*/,'');if(!vu.has(c))vu.set(c,[t,m,0]);vu.get(c)[2]++}}
 const G=[...vu.values()].filter(x=>x[2]>=3);console.log(k,'images dans essai/ :',L.map(x=>x.toFixed(1)).join(' '));console.log(G.length?'À REGARDER :\n'+G.map(([t,m,n])=>`  ${t.toFixed(1)} s, pendant ${(n/10).toFixed(1)} s : ${m}`).join('\n'):'Textes : aucun débordement ni chevauchement.');const E=await p.js("typeof ECARTS==='function'?ECARTS():[]");const l=E.filter(x=>x[2]>3.2),c=E.filter(x=>x[2]<.5);console.log(E.length,'décors, durée moyenne',(E.reduce((a,x)=>a+x[2],0)/(E.length||1)).toFixed(1),'s');for(const x of l)console.log(`  DÉCOR TROP LONG : ${x[0]} à ${x[1]} s, pendant ${x[2]} s (ajoute un PHOTO)`);for(const x of c)console.log(`  décor trop court ou dans le désordre : ${x[0]} à ${x[1]} s`);await p.fermer()}
else{fs.rmSync('img',{recursive:true,force:true});fs.mkdirSync('img');let suivant=0,fait=0;const N=Number(process.env.NAVIGATEURS)||6,t0=Date.now();
 await Promise.all([...Array(N)].map(async(_,q)=>{const p=await page();if(!q)fs.writeFileSync('sons.json',JSON.stringify(await p.js('SCENES')));while(true){const a=suivant;suivant+=30;if(a>=nb)break;for(let i=a;i<Math.min(nb,a+30);i++){await p.photo(i/FPS,`img/${String(i).padStart(5,'0')}.jpg`);if(++fait%600===0)console.log(fait+'/'+nb)}}await p.fermer()}));console.log(nb,'images en',Math.round((Date.now()-t0)/1000),'s')}
process.exit();
