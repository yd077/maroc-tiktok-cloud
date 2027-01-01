// node voix.mjs [blocs...] : lit script.json, écrit brut/b0.wav... puis b0.wav sans silence (Gemini, voix Sadaltager par défaut)
import fs from 'fs'; import path from 'path'; import {fileURLToPath} from 'url'; import {execFileSync} from 'child_process';
const ici=path.dirname(fileURLToPath(import.meta.url));let cle=process.env.GEMINI_API_KEY;
for(const f of ['../config.json','../../video-presentation-motion/config.json'])if(!cle)try{const c=JSON.parse(fs.readFileSync(path.join(ici,f),'utf8'));cle=fs.readFileSync(c.cle_fichier,'utf8').match(/^GEMINI_API_KEY=(.+)$/m)?.[1].trim()}catch{}
if(!cle){console.error('Clé Gemini introuvable : mets GEMINI_API_KEY dans le fichier indiqué par config.json.');process.exit(1)}
const M=process.env.MODELE?[process.env.MODELE]:['gemini-3.8-flash-tts','gemini-3.8-flash-lite-tts','gemini-3.1-flash-tts-preview','gemini-2.5-pro-preview-tts','gemini-2.5-flash-preview-tts'];
const blocs=JSON.parse(fs.readFileSync('script.json','utf8')),pj=JSON.parse(fs.readFileSync('projet.json','utf8')),liste=process.argv.length>2?process.argv.slice(2).map(Number):blocs.map((_,i)=>i);let rate=0;fs.mkdirSync('brut',{recursive:true});
async function un(i){let m=0;for(let e=0;e<12&&m<M.length;e++){
 const r=await fetch(`https://generativelanguage.googleapis.com/v1beta/models/${M[m]}:generateContent`,{method:'POST',headers:{'x-goog-api-key':cle,'Content-Type':'application/json'},body:JSON.stringify({contents:[{role:'user',parts:[{text:blocs[i].join('\n\n')}]}],generationConfig:{responseModalities:['AUDIO'],speechConfig:{voiceConfig:{prebuiltVoiceConfig:{voiceName:pj.voix||'Sadaltager'}}}}})}),t=await r.text();
 if(!r.ok){console.log('bloc',i,M[m],r.status);if(r.status===429&&/PerDay/i.test(t)||[400,404].includes(r.status))m++;else await new Promise(k=>setTimeout(k,12000));continue}
 const p=JSON.parse(t).candidates?.[0]?.content?.parts?.find(x=>x.inlineData);if(!p)continue;
 const f=(p.inlineData.mimeType.match(/rate=(\d+)/)||[])[1]||'24000',b=Buffer.from(p.inlineData.data,'base64');
 // réponse WAV : ffmpeg la lit, car elle finit par des métadonnées (C2PA) qui feraient un bruit si on les lisait comme du son
 const wav=b.toString('latin1',0,4)==='RIFF',src=`brut/b${i}.${wav?'src.wav':'pcm'}`;fs.writeFileSync(src,b);
 execFileSync('ffmpeg',['-v','error','-y',...(wav?[]:['-f','s16le','-ar',f,'-ac','1']),'-i',src,'-map_metadata','-1','-ac','1','-ar','48000',`brut/b${i}.wav`]);fs.rmSync(src);console.log('ok bloc',i,M[m]);return}
 rate++;console.log('ÉCHEC bloc',i)}
await Promise.all(liste.map(un));if(!rate)execFileSync(process.platform==='win32'?'python':'python3',[path.join(ici,'serre.py'),...liste.map(String)],{stdio:'inherit'});process.exit(rate?1:0);
