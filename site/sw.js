/* EpiGuía SV: modo sin internet. Generado por build_site.py */
const CACHE='epiguia-3.19-a41bc352e8';
/* Los formularios (8 MB) van aparte: no frenan la instalación y solo se bajan de nuevo si cambian */
const CFORM='epiguia-forms-b06021acb7';
const PRE=["./", "index.html", "manifest.webmanifest", "news.json", "icons/apple-touch-icon.png", "icons/favicon-32.png", "icons/icon-192.png", "icons/icon-512.png", "icons/icon-maskable-512.png", "icons/og.png"];
const FORMS=["forms/cie10.pdf", "forms/cie10_p1.jpg", "forms/cie10_p2.jpg", "forms/vigepes01.pdf", "forms/vigepes01_p1.jpg", "forms/vigepes02.pdf", "forms/vigepes02_p1.jpg", "forms/vigepes03.pdf", "forms/vigepes03_p1.jpg", "forms/vigepes03_p2.jpg", "forms/vigepes04.pdf", "forms/vigepes04_p1.jpg", "forms/vigepes05.pdf", "forms/vigepes05_p1.jpg", "forms/vigepes06.pdf", "forms/vigepes06_p1.jpg", "forms/vigepes07.pdf", "forms/vigepes07_p1.jpg", "forms/vigepes07_p2.jpg", "forms/vigepes08.pdf", "forms/vigepes08_p1.jpg", "forms/vigepes09.pdf", "forms/vigepes09_p1.jpg", "forms/vigepes09_p2.jpg", "forms/vigepes10.pdf", "forms/vigepes10_p1.jpg", "forms/vigepes11.pdf", "forms/vigepes11_p1.jpg", "forms/vigepes11_p2.jpg"];
self.addEventListener('install',e=>{e.waitUntil(caches.open(CACHE).then(c=>c.addAll(PRE)).then(()=>self.skipWaiting()))});
/* Hasta la 3.18 los formularios iban en la caché general: se pasan a la suya para no bajarlos otra vez */
let pasando=null;
const pasaForms=()=>pasando||(pasando=(async()=>{try{const k=(await caches.keys()).find(n=>/^epiguia-3[.]/.test(n)&&n!==CACHE);if(!k)return;const v=await caches.open(k),c=await caches.open(CFORM);for(const f of FORMS){if(await c.match(f))continue;const x=await v.match(f);if(x)await c.put(f,x)}}catch(_){}})());
self.addEventListener('activate',e=>{e.waitUntil(pasaForms().then(()=>caches.keys()).then(k=>Promise.all(k.filter(n=>n.startsWith('epiguia-')&&n!==CACHE&&n!==CFORM).map(n=>caches.delete(n)))).then(()=>self.clients.claim()))});
/* La página lo pide en cada apertura: completa los que falten, uno por uno, y un fallo no detiene a los demás */
let bajando=null;
const bajaForms=()=>bajando||(bajando=pasaForms().then(()=>caches.open(CFORM)).then(async c=>{for(const f of FORMS){try{if(!await c.match(f)){const x=await fetch(f);if(x.ok)await c.put(f,x)}}catch(_){}}}).finally(()=>{bajando=null}));
self.addEventListener('message',e=>{if(e.data==='formularios')e.waitUntil(bajaForms())});
self.addEventListener('fetch',e=>{const r=e.request;if(r.method!=='GET')return;const u=new URL(r.url);if(u.origin!==location.origin)return;
 const fresh=r.mode==='navigate'||/\/(index\.html|news\.json)?$/.test(u.pathname)||u.pathname.endsWith('news.json');
 if(fresh){e.respondWith(fetch(r).then(x=>{if(x.ok){const y=x.clone();caches.open(CACHE).then(c=>c.put(r.mode==='navigate'?'index.html':r,y))}return x}).catch(()=>caches.match(r,{ignoreSearch:true}).then(x=>x||caches.match('index.html'))));return}
 e.respondWith(caches.match(r,{ignoreSearch:true}).then(x=>x||fetch(r).then(y=>{if(y.ok){const z=y.clone();caches.open(u.pathname.includes('/forms/')?CFORM:CACHE).then(c=>c.put(r,z))}return y})))});
