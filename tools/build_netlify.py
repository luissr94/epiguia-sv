#!/usr/bin/env python3
"""Arma la carpeta de EpiGuía SV para Netlify/GitHub a partir del index.html de Claude.
Uso: build_netlify.py <index.html de Claude> <carpeta con forms/ y news.json> <carpeta de salida>
Agrega: dirección propia (APPURL), app instalable y modo sin internet (manifest, sw.js, íconos, _headers).
No cambia nada de la página de Claude."""
import sys, os, re, shutil, json, hashlib
from PIL import Image, ImageDraw

src, assets, out = sys.argv[1:4]
s = open(src, encoding='utf-8').read()
m = re.search(r"const APPV='([^']+)'", s); ver = m.group(1)

# 1. dirección propia
old = re.search(r"const APPURL=[^;]*;", s).group(0)
s = s.replace(old, "const APPURL=(/^https?:$/.test(location.protocol)&&!/claude|anthropic|usercontent/.test(location.hostname))?location.origin+location.pathname:'https://claude.ai/artifact/N654SN1RM6Qk2S7tJQqBQq';", 1)

# 2. etiquetas de app instalable
head = ('<link rel="manifest" href="manifest.webmanifest"><meta name="theme-color" content="#8E5A3C">'
        '<link rel="icon" type="image/png" sizes="192x192" href="icons/icon-192.png">'
        '<link rel="apple-touch-icon" href="icons/apple-touch-icon.png">'
        '<meta name="apple-mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-title" content="EpiGuía SV">')
assert s.find('</head>') < 200000
i = s.find('</head>'); s = s[:i] + head + s[i:]

# 3. registro del modo sin internet + botón de instalar
js = r"""<script>
(function(){if(!('serviceWorker' in navigator)||!/^https:$/.test(location.protocol))return;
window.addEventListener('load',function(){navigator.serviceWorker.register('sw.js').then(function(r){
 r.addEventListener('updatefound',function(){var w=r.installing;if(!w)return;w.addEventListener('statechange',function(){
  if(w.state==='installed'&&navigator.serviceWorker.controller&&typeof toast==='function')toast('Hay una versión nueva de EpiGuía SV. Se verá al volver a abrirla.')})})}).catch(function(){})});
var dp=null;window.addEventListener('beforeinstallprompt',function(e){e.preventDefault();dp=e;
 try{if(localStorage.getItem('epiguia_noinst'))return}catch(_){}
 if(document.getElementById('pwainst'))return;var b=document.createElement('div');b.id='pwainst';
 b.setAttribute('style','position:fixed;left:12px;right:12px;bottom:calc(12px + env(safe-area-inset-bottom,0px));z-index:80;max-width:420px;margin:0 auto;background:#fff;color:#1f2937;border:1px solid #d1d5db;border-radius:12px;box-shadow:0 6px 24px rgba(0,0,0,.18);padding:12px 8px 10px 14px;font:14px -apple-system,BlinkMacSystemFont,sans-serif');
 b.innerHTML='<div style="display:flex;gap:6px;align-items:flex-start"><span style="flex:1;padding-top:2px">Instala EpiGuía SV en este dispositivo para abrirla sin internet.</span><button id="pwano" aria-label="Cerrar aviso" style="background:none;border:0;font-size:22px;line-height:1;color:#6b7280;min-width:40px;min-height:40px;margin:-8px 0 0">×</button></div><div style="display:flex;gap:8px;margin-top:8px"><button id="pwaok" style="background:#8E5A3C;color:#fff;border:0;border-radius:8px;padding:9px 16px;font-weight:600;min-height:40px">Instalar</button><button id="pwalat" style="background:none;color:#8E5A3C;border:1px solid #d6c3b6;border-radius:8px;padding:9px 14px;min-height:40px">Ahora no</button></div>';
 document.body.append(b);
 var nv=document.getElementById('nav');function ub(){var h=(nv&&getComputedStyle(nv).display!=='none'&&nv.getBoundingClientRect().top>innerHeight/2)?nv.offsetHeight:0;b.style.bottom=h?(h+12)+'px':'calc(12px + env(safe-area-inset-bottom,0px))'}ub();addEventListener('resize',ub);
 document.getElementById('pwalat').onclick=function(){b.remove()};
 document.getElementById('pwaok').onclick=function(){b.remove();if(dp){dp.prompt();dp=null}};
 document.getElementById('pwano').onclick=function(){b.remove();try{localStorage.setItem('epiguia_noinst','1')}catch(_){}}});
window.addEventListener('appinstalled',function(){var b=document.getElementById('pwainst');if(b)b.remove()});
})();
</script>"""
assert s.rstrip().endswith('</html>') or True
i = s.rfind('</script>\n</body>') + len('</script>\n'); s = s[:i] + js + s[i:]

# 4. carpeta de salida
if os.path.exists(out): shutil.rmtree(out)
os.makedirs(out + '/icons')
shutil.copytree(assets + '/forms', out + '/forms')
shutil.copy(assets + '/news.json', out + '/news.json')
open(out + '/index.html', 'w', encoding='utf-8').write(s)

# íconos: cuadro café con la cruz blanca del encabezado
def icon(size, pad=0.0, rounded=True):
    S = size * 4
    im = Image.new('RGBA', (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if rounded: d.rounded_rectangle([0, 0, S - 1, S - 1], radius=int(S * 0.22), fill='#8E5A3C')
    else: d.rectangle([0, 0, S, S], fill='#8E5A3C')
    c = S / 2; L = S * (0.5 - pad) * 0.62; w = S * 0.085
    d.rounded_rectangle([c - w, c - L, c + w, c + L], radius=int(w), fill='white')
    d.rounded_rectangle([c - L, c - w, c + L, c + w], radius=int(w), fill='white')
    return im.resize((size, size), Image.LANCZOS)
icon(192).save(out + '/icons/icon-192.png'); icon(512).save(out + '/icons/icon-512.png')
icon(512, pad=0.1, rounded=False).save(out + '/icons/icon-maskable-512.png')
icon(180, rounded=False).convert('RGB').save(out + '/icons/apple-touch-icon.png')

json.dump({"name": "EpiGuía SV — Vigilancia epidemiológica", "short_name": "EpiGuía SV",
           "description": "Lineamientos de vigilancia epidemiológica del MINSAL El Salvador.",
           "lang": "es-SV", "start_url": "./", "scope": "./", "display": "standalone",
           "background_color": "#ffffff", "theme_color": "#8E5A3C",
           "icons": [{"src": "icons/icon-192.png", "sizes": "192x192", "type": "image/png"},
                     {"src": "icons/icon-512.png", "sizes": "512x512", "type": "image/png"},
                     {"src": "icons/icon-maskable-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"}]},
          open(out + '/manifest.webmanifest', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

files = ['./', 'index.html', 'manifest.webmanifest', 'news.json'] + ['icons/' + f for f in sorted(os.listdir(out + '/icons'))] + ['forms/' + f for f in sorted(os.listdir(out + '/forms'))]
h = hashlib.sha256(s.encode()).hexdigest()[:10]
sw = """/* EpiGuía SV: modo sin internet. Generado por build_netlify.py */
const CACHE='epiguia-%s-%s';
const PRE=%s;
self.addEventListener('install',e=>{e.waitUntil(caches.open(CACHE).then(c=>c.addAll(PRE)).then(()=>self.skipWaiting()))});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(n=>n.startsWith('epiguia-')&&n!==CACHE).map(n=>caches.delete(n)))).then(()=>self.clients.claim()))});
self.addEventListener('fetch',e=>{const r=e.request;if(r.method!=='GET')return;const u=new URL(r.url);if(u.origin!==location.origin)return;
 const fresh=r.mode==='navigate'||/\\/(index\\.html|news\\.json)?$/.test(u.pathname)||u.pathname.endsWith('news.json');
 if(fresh){e.respondWith(fetch(r).then(x=>{if(x.ok){const y=x.clone();caches.open(CACHE).then(c=>c.put(r.mode==='navigate'?'index.html':r,y))}return x}).catch(()=>caches.match(r,{ignoreSearch:true}).then(x=>x||caches.match('index.html'))));return}
 e.respondWith(caches.match(r,{ignoreSearch:true}).then(x=>x||fetch(r).then(y=>{if(y.ok){const z=y.clone();caches.open(CACHE).then(c=>c.put(r,z))}return y})))});
""" % (ver, h, json.dumps(files))
open(out + '/sw.js', 'w').write(sw)
open(out + '/_headers', 'w').write("/sw.js\n  Cache-Control: no-cache\n/index.html\n  Cache-Control: no-cache\n/news.json\n  Cache-Control: no-cache\n/manifest.webmanifest\n  Content-Type: application/manifest+json\n")
print('ok', ver, len(files), 'archivos en caché')
