// node filmer.mjs URL nom secondes [largeur hauteur] [actions.js] : filme une page web, invisible et muette -> nom.mp4
// actions.js (facultatif) est exécuté dans la page, par exemple pour cliquer ou défiler.
import fs from 'fs'; import {execFileSync} from 'child_process'; import {ouvrir,P} from './commun.mjs';
const [url,nom,sec,l='1080',h='1920',act]=process.argv.slice(2);const n=await ouvrir(url,+l,+h);await P(2500);const L=[];
n.ev.push(m=>{if(m.method==='Page.screencastFrame'){L.push([m.params.metadata.timestamp,m.params.data]);n.cmd('Page.screencastFrameAck',{sessionId:m.params.sessionId})}});
await n.cmd('Page.startScreencast',{format:'jpeg',quality:90,maxWidth:1200,maxHeight:1200,everyNthFrame:1});if(act)n.js(fs.readFileSync(act,'utf8')).catch(e=>console.log(e.message));
await P(sec*1000);await n.cmd('Page.stopScreencast');await n.fermer();if(!L.length){console.error('Aucune image filmée.');process.exit(1)}
const d='film-'+nom;fs.rmSync(d,{recursive:true,force:true});fs.mkdirSync(d);const fin=L[0][0]+ +sec;fs.writeFileSync(d+'/liste.txt',L.map(([t,x],i)=>{fs.writeFileSync(`${d}/${i}.jpg`,Buffer.from(x,'base64'));return`file '${i}.jpg'\nduration ${Math.max(.01,(L[i+1]?.[0]??Math.max(fin,t+.04))-t).toFixed(4)}`}).join('\n')+`\nfile '${L.length-1}.jpg'\n`);
execFileSync('ffmpeg',['-v','error','-y','-f','concat','-safe','0','-i',d+'/liste.txt','-vf','fps=30,scale=trunc(iw/2)*2:trunc(ih/2)*2','-c:v','libx264','-crf','14','-pix_fmt','yuv420p',nom+'.mp4']);fs.rmSync(d,{recursive:true});console.log(nom+'.mp4',L.length,'images captées');process.exit();
