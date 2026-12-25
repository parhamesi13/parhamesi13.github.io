/* keeps the app on the phone, so it opens with no internet */
const V='bitewise-6733be44a6',F=["./", "index.html", "app.js", "body.js", "coach.js", "exercises.json", "zxing.js", "zxing_reader.wasm", "geist.woff2", "manifest.webmanifest", "icon-180.png", "icon-192.png", "icon-512.png", "coach/me-talk.webp", "coach/me-hi.webp", "coach/me-think.webp", "coach/me-cheer.webp", "coach/me-flex.webp"];
/* exercise pictures stay on the phone once they have been seen. Raise the number when they change */
const PIC=/\/(coach|demo)\/.+\.webp$/,PV='bitepics-1',picture=async q=>{const c=await caches.open(PV),r=await c.match(q);if(r)return r;const n=await fetch(q);if(n.ok)await c.put(q,n.clone());return n};
self.addEventListener('install',e=>e.waitUntil(caches.open(V).then(c=>c.addAll(F.map(f=>new Request(f,{cache:'reload'})))).then(()=>self.skipWaiting())));
self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x.startsWith('bitewise-')&&x!==V||x.startsWith('bitepics-')&&x!==PV).map(x=>caches.delete(x)))).then(()=>self.clients.claim())));
self.addEventListener('fetch',e=>{const u=new URL(e.request.url);if(e.request.method!=='GET'||u.origin!==location.origin)return;e.respondWith(caches.open(V).then(c=>c.match(e.request,{ignoreSearch:true})).then(r=>r||(PIC.test(u.pathname)?picture(e.request):fetch(e.request))))});
