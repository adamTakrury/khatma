// Offline reading: mushaf pages never change (cache first), everything else prefers the network.
const C='khatma-2';
self.addEventListener('install',e=>e.waitUntil(caches.open(C).then(c=>c.addAll(['./','finish.js','manifest.webmanifest','icon-192.png'])).then(()=>skipWaiting())));
self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(n=>n!=C).map(n=>caches.delete(n)))).then(()=>clients.claim())));
const save=async(k,r)=>{if(r.ok)await (await caches.open(C)).put(k,r.clone());return r};
self.addEventListener('fetch',e=>{
  const u=new URL(e.request.url);
  if(e.request.method!='GET'||u.pathname.endsWith('.pdf')||u.pathname.endsWith('pick.html'))return;
  // every ?d= link is the same page, so one copy opens any day
  const key=e.request.mode=='navigate'?new URL('./',registration.scope).href:e.request.url;
  const net=()=>fetch(e.request).then(r=>save(key,r));
  e.respondWith(/\.(webp|woff2)$/.test(u.pathname)
    ?caches.match(key).then(r=>r||net())
    :net().catch(()=>caches.match(key).then(r=>r||Response.error())));
});
