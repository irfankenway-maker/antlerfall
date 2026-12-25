// node scripts/steam.mjs [name] [scale]: draws the Steam library pictures into desktop/art with the game's own land, people and light. Needs `npx vite --port 5173` running.
import { createRequire } from 'node:module'; import fs from 'node:fs'; const { chromium } = createRequire(import.meta.url)('playwright');
const only = process.argv[2] || '', scale = +process.argv[3] || 1, OUT = process.env.OUT || 'desktop/art', URL_ = process.env.URL_ || 'http://127.0.0.1:5173/?manual&q=high'; fs.mkdirSync(OUT, { recursive: true });
const b = await chromium.launch({ executablePath: process.env.CHROME || undefined, args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const SHOTS = {
  capsule: { w: 600, h: 900, word: 'low', pair: 1, cam: [.75, 1.25, 6.9], look: [.42, .62, 0], fov: 38 },
  'wide-capsule': { w: 920, h: 430, word: 'left', pair: 1, cam: [1.2, 1.3, 5.6], look: [-1.15, 1.1, 0], fov: 32 },
  hero: { w: 3840, h: 1240, king: 1, cam: [.7, 1.1, 14.2], look: [0, 4.05, 0], fov: 36.5 },
};
const open = async (w, h) => { const p = await b.newPage({ viewport: { width: w, height: h } }); p.setDefaultTimeout(180000); p.on('pageerror', e => console.log('ERR', e.message)); await p.goto(URL_); await p.waitForFunction('window.ready'); await p.addStyleTag({ content: '#hud,#speech,#screens,#ov,#fresh,#cine{display:none!important}' }); return p; };
const word = (p, how, w, h) => p.evaluate(async ([how, w, h]) => {
  ui.title(); const a = document.querySelector('#screens .antlers').cloneNode(true), d = document.createElement('div'), S = how === 'low' ? w * .223 : how === 'left' ? h * .27 : 400; d.id = 'word';
  d.innerHTML = `<style>#word{position:fixed;z-index:9;font:600 ${S}px/.9 Got;color:#f1e6cd;text-align:center;filter:drop-shadow(0 ${S * .03}px ${S * .07}px rgb(2 7 8/.8));${how === 'low' ? `left:0;right:0;bottom:${h * .05}px` : how === 'left' ? `left:${w * .035}px;top:50%;transform:translateY(-52%)` : `left:${S * .2}px;top:${S * .15}px`}}#word svg{display:block!important;position:static!important;margin:0 auto ${-S * .1}px!important;width:${S * 1.75}px!important;height:auto!important;animation:none!important;transform:none!important;opacity:1!important}#word svg *{animation:none!important;stroke-dashoffset:0!important}</style>`; d.append(a, 'Antlerfall');
  const v = document.createElement('div'); v.style.cssText = `position:fixed;inset:0;z-index:8;background:${how === 'low' ? 'linear-gradient(rgb(3 9 11/.15),transparent 30%,transparent 50%,rgb(3 9 11/.86) 80%,rgb(3 9 11/.96))' : how === 'left' ? 'linear-gradient(90deg,rgb(3 9 11/.9),rgb(3 9 11/.6) 38%,transparent 64%)' : 'none'}`; document.body.append(v, d); await document.fonts.ready; const r = d.getBoundingClientRect(); return [r.right, r.bottom];
}, [how, w, h]);
for (const [n, q] of Object.entries(SHOTS)) {
  if (only && !n.includes(only)) continue; const w = Math.round(q.w * scale), h = Math.round(q.h * scale), p = await open(w, h);
  console.log(n, JSON.stringify(await p.evaluate(([q, w, h]) => {
    const C = game.pick('hunter'); C.lv = 14; C.maud = 1; C.deep = 4; C.story = 9; C.told = ['o1', 'u1', 'c1', 'b1']; store.settings.friend = true;
    if (q.king) { game.enter({ ...game.road(4, 0), seed: 7, land: 1, mood: 'moon', tw: [] }); ui.play(); game.dress(); const G = land.GLADES[7], H = game.hero, F = game.friend; const hold = () => { H.hp = H.max; H.vx = H.vz = 0; H.act = null; H.x = G.x + 3; H.z = G.z + 4.2; H.yaw = -1.15; F.x = G.x + 5.1; F.z = G.z + 3.4; F.vx = F.vz = 0; F.yaw = -.75; }; for (let i = 0; i < 330; i++) { hold(); if (i > 200) game.foes = game.foes.filter(f => f.kind === 'king' && (f.x = G.x - 60, 1)); tick(1 / 60); } hold(); const K = game.foes.find(f => f.kind === 'king'); game.foes = game.foes.filter(f => f === K); Object.assign(K, { x: G.x - 1.9, z: G.z - 2.6, clip: 'idle', ct: .3, cx: 0, far: false, hid: false, dis: 0, state: 'move', cd: 99, marks: 0, warn: 0, flash: 0, sink: 0, rx: 0, rz: 0 }); K.y = 0; game.fx.p.length = 0; game.fx.gibs.length = 0; game.fx.things.update(0, 0); window.O = [G.x, G.z + 1]; window.KING = K; K.yaw = .62; }
    else { game.toTitle(); for (let i = 0; i < 90; i++) tick(1 / 60); window.O = [game.hero.x, game.hero.z]; }
    const c = R.cam; c.clearViewOffset?.(); c.position.set(O[0] + q.cam[0], q.cam[1], O[1] + q.cam[2]); c.fov = q.fov; c.aspect = w / h; c.lookAt(O[0] + q.look[0], q.look[1], O[1] + q.look[2]); c.updateProjectionMatrix(); c.updateMatrixWorld();
    R.scale = 1; R.resize(); R.scale = w / R.w; R.resize(); c.aspect = w / h; c.updateProjectionMatrix(); c.updateMatrixWorld(); const H0 = () => { R.final.uniforms.hurt.value = 0; R.final.uniforms.wave.value = 0; }; if (q.king) { crowd.rdt = 0; crowd.draw([KING]); } game.fx.ring.visible = false; H0(); draw(); return [R.w, R.h, c.position.toArray()];
  }, [q, w, h])));
  if (q.word) await word(p, q.word, w, h); await p.screenshot({ path: `${OUT}/${n}.png` }); await p.close();
}
if (!only || only === 'logo') { const p = await open(1280, 720), r = await word(p, 'logo', 1280, 720); await p.addStyleTag({ content: 'html,body{background:none!important}#c,#ui>*,#boot{display:none!important}' }); await p.setViewportSize({ width: Math.ceil(r[0] + 80), height: Math.ceil(r[1] + 60) }); await p.screenshot({ path: `${OUT}/logo.png`, omitBackground: true }); await p.close(); }
await b.close();
