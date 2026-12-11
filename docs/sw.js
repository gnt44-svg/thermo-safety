'use strict';
const CACHE='thermo-safety-offline-v1.3.0';
const ASSETS=['./','./index.html','./style.css','./app.js','./manifest.webmanifest','./icon-192.png','./icon-512.png'];
self.addEventListener('install',event=>event.waitUntil((async()=>{const c=await caches.open(CACHE);await c.addAll(ASSETS.map(p=>new Request(new URL(p,self.registration.scope),{cache:'reload'})));await self.skipWaiting();})()));
self.addEventListener('activate',event=>event.waitUntil((async()=>{for(const key of await caches.keys())if(key.startsWith('thermo-safety-offline-')&&key!==CACHE)await caches.delete(key);await self.clients.claim();})()));
self.addEventListener('fetch',event=>{const req=event.request;const url=new URL(req.url);if(req.method!=='GET'||url.origin!==self.location.origin||!url.href.startsWith(self.registration.scope))return;const known=ASSETS.some(p=>new URL(p,self.registration.scope).href===url.href);if(!known&&req.mode!=='navigate')return;event.respondWith((async()=>{const c=await caches.open(CACHE);if(req.mode==='navigate'){const cached=await c.match(new URL('./index.html',self.registration.scope));if(cached)return cached;}const hit=await c.match(req);return hit||fetch(req);})());});
