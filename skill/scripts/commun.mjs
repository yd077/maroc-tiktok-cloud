import {spawn} from 'child_process'; import fs from 'fs'; import path from 'path'; import os from 'os';
export const P=k=>new Promise(r=>setTimeout(r,k));
const pf=[process.env['ProgramFiles(x86)'],process.env.ProgramFiles,process.env.LOCALAPPDATA].filter(Boolean);
const NAV=[process.env.NAVIGATEUR,...pf.map(d=>path.join(d,'Microsoft/Edge/Application/msedge.exe')),...pf.map(d=>path.join(d,'Google/Chrome/Application/chrome.exe')),'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome','/usr/bin/google-chrome','/usr/bin/chromium-browser','/usr/bin/chromium'].find(f=>f&&fs.existsSync(f));
/** Ouvre une page dans un navigateur invisible et muet. */
export async function ouvrir(url,l,h){
 if(!NAV)throw Error('Edge ou Chrome introuvable (variable NAVIGATEUR pour donner son chemin)');
 const prof=fs.mkdtempSync(path.join(os.tmpdir(),'motion-'));
 const b=spawn(NAV,[`--user-data-dir=${prof}`,'--headless=new','--no-sandbox','--disable-dev-shm-usage','--mute-audio','--no-first-run','--allow-file-access-from-files','--hide-scrollbars','--remote-debugging-port=0','about:blank'],{stdio:'ignore'});
 let port;for(let i=0;i<120&&!port;i++){await P(150);try{port=fs.readFileSync(path.join(prof,'DevToolsActivePort'),'utf8').split('\n')[0]}catch{}}
 let t;for(let i=0;i<40&&!t;i++){try{t=(await(await fetch(`http://127.0.0.1:${port}/json`)).json()).find(x=>x.type==='page')}catch{}if(!t)await P(150)}
 if(!t)throw Error('le navigateur ne répond pas');
 const w=new WebSocket(t.webSocketDebuggerUrl);await new Promise((r,x)=>{w.onopen=r;w.onerror=x});let id=0;const att=new Map(),ev=[];
 w.onmessage=m=>{m=JSON.parse(m.data);if(att.has(m.id)){att.get(m.id)(m);att.delete(m.id)}else ev.forEach(f=>f(m))};
 const cmd=(method,params={})=>new Promise((r,x)=>{att.set(++id,m=>m.error?x(Error(m.error.message)):r(m.result));w.send(JSON.stringify({id,method,params}))});
 const erreurs=[];ev.push(m=>{if(m.method==='Runtime.exceptionThrown'){const d=m.params.exceptionDetails;erreurs.push(d.exception?.description||d.text)}});
 await cmd('Runtime.enable');await cmd('Page.enable');await cmd('Emulation.setDeviceMetricsOverride',{width:l,height:h,deviceScaleFactor:1,mobile:false});
 const charge=new Promise(r=>ev.push(m=>m.method==='Page.loadEventFired'&&r()));await cmd('Page.navigate',{url});await Promise.race([charge,P(20000)]);
 return{cmd,ev,erreurs,
  js:async x=>{const r=await cmd('Runtime.evaluate',{expression:x,awaitPromise:true,returnByValue:true});if(r.exceptionDetails)throw Error((r.exceptionDetails.exception?.description||JSON.stringify(r.exceptionDetails)).slice(0,500));return r.result.value},
  fermer:async()=>{await cmd('Browser.close').catch(()=>0);w.close();for(let i=0;i<20;i++){await P(150);try{fs.rmSync(prof,{recursive:true,force:true});break}catch{}}}}}
