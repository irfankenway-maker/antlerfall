import { defineConfig } from 'vite';
import { readFileSync, readdirSync } from 'node:fs';
const { version } = JSON.parse(readFileSync('./package.json', 'utf8'));
// Writes version.json (for the update notice) and a service worker that knows every file, so the game also opens offline.
const release = () => ({
  name: 'release', configureServer(s) { s.middlewares.use('/version.json', (q, r) => r.end(JSON.stringify({ version }))); },
  generateBundle(o, bundle) {
    this.emitFile({ type: 'asset', fileName: 'version.json', source: JSON.stringify({ version }) });
    const files = ['/', ...Object.keys(bundle).filter(f => !/\.html$|\.map$/.test(f)).map(f => '/' + f), ...readdirSync('public').map(f => '/' + f)];
    this.emitFile({ type: 'asset', fileName: 'sw.js', source: `const V=${JSON.stringify('antlerfall-' + version)},F=${JSON.stringify(files)};
addEventListener('install',e=>e.waitUntil(caches.open(V).then(c=>c.addAll(F.map(f=>new Request(f,{cache:f.startsWith('/assets/')?'default':'reload'})))).then(()=>skipWaiting())));
addEventListener('activate',e=>e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x.startsWith('antlerfall-')&&x!==V).map(x=>caches.delete(x)))).then(()=>clients.claim())));
addEventListener('fetch',e=>{const u=new URL(e.request.url);if(e.request.method!=='GET'||u.origin!==location.origin||u.pathname==='/version.json')return;if(e.request.mode==='navigate'){e.respondWith(fetch(e.request).catch(()=>caches.match('/',{ignoreVary:true})));return;}e.respondWith(caches.match(e.request,{ignoreVary:true}).then(r=>r||fetch(e.request)));});` });
  },
});
export default defineConfig({ define: { __VERSION__: JSON.stringify(version) }, build: { target: 'es2022', assetsInlineLimit: 0, chunkSizeWarningLimit: 900 }, plugins: [release()] });
