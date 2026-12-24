import { GLADES, land, solids, groundY, hallBoss } from './land.js';
import { U } from './shade.js';
// What waits beside the road: old stones that lend their strength, and the stairs down to the halls.
const rnd = (a = 1, b) => b === undefined ? Math.random() * a : a + Math.random() * (b - a), hyp = Math.hypot, TAU = Math.PI * 2;
export const BLESS = {
  wrath: { name: 'Stone of Wrath', text: '+40% damage', c: [3.4, .5, .4], css: '#ff6a5a' }, hare: { name: 'Stone of the Hare', text: '+35% running and striking speed', c: [1.2, 3.2, .7], css: '#a6ee6a' }, briar: { name: 'Stone of Briars', text: 'Every hit leaves two marks more', c: [3.2, .6, 2.2], css: '#ff86cf' },
  bark: { name: 'Stone of Bark', text: 'You take half the damage', c: [3.2, 1.9, .6], css: '#ffc66e' }, sap: { name: 'Stone of Sap', text: 'Your skills cost no sap', c: [.5, 2.9, 2.5], css: '#6fe6d2' },
};
const KEYS = Object.keys(BLESS), LONG = 45;
export class Wayside {
  constructor(game) { this.g = game; this.stones = []; this.door = null; this.near = null; this.t = 0; }
  clear() { for (const s of this.stones) if (s.d) s.d.dead = true; if (this.door?.d) this.door.d.dead = true; this.stones.length = 0; this.door = null; this.arm = this.hold = this.told = 0; this.up = null; if (this.near) { this.near = null; this.g.ui.ask(null); } }
  plan() { // which stone gives what comes from the road's own seed
    this.clear(); const g = this.g, r = g.run; if (!r || r.home) return; r.sh ||= []; GLADES.forEach((G, i) => { if (!G.stone) return; const k = KEYS[(r.seed * 7 + i + (r.deep || 1)) % KEYS.length], used = r.sh.includes(i), l = g.world.lamps.find(l => l.stone === i); this.stones.push({ i, k, x: G.stone[0], z: G.stone[1], used, l }); if (l) l.c = used ? [.12, .14, .14] : BLESS[k].c; });
    if (!r.hall && land.way) this.door = { x: land.way[0], z: land.way[1], done: !!r.halls };
  }
  awake() { return this.g.foes.some(f => !f.dead && (!f.far || f.hid) && f.state !== 'sleep'); }
  use() { const g = this.g; if (!this.near || g.state !== 'play' || g.hero.dead) return; if (this.near === 'shut') { g.snd('fizzle', null, .6); return; } this.near = null; g.ui.ask(null); g.descend(); }
  update(dt) {
    const g = this.g, h = g.hero, fx = g.fx, r = g.run; if (!r || r.home) return; this.t += dt; if (h.bless && (h.bless.t -= dt) <= 0) { h.bless = null; g.snd('wither', null, .8); }
    if (h.bless && Math.random() < dt * 16) { const a = rnd(TAU), c = BLESS[h.bless.k].c; fx.spawn({ x: h.x + Math.cos(a) * .55, y: h.y + rnd(.2), z: h.z + Math.sin(a) * .55, vy: rnd(1, 2.4), s: rnd(.08, .17), s1: .02, l: rnd(.5, .9), c: c.map(v => v * .7) }); }
    for (const s of this.stones) { const d = hyp(s.x - h.x, s.z - h.z); if (d > 22) { if (s.d) { s.d.dead = true; s.d = null; } continue; } if (s.used) continue; const c = BLESS[s.k].c; if (!s.d || s.d.dead) s.d = fx.decal(5, s.x, s.z, 4.6, 4.6, { l: 1e9, c: c.map(v => v * .4), a: .8 });
      if (Math.random() < dt * 26) { const a = this.t * 2.2 + rnd(.7), q = rnd(.05, .3); fx.spawn({ x: s.x + Math.cos(a) * q, y: 1.15 + rnd(.45), z: s.z + Math.sin(a) * q, vx: -Math.sin(a) * .5, vz: Math.cos(a) * .5, vy: rnd(.1, .9), s: rnd(.2, .42), s1: .03, l: rnd(.4, .9), c }); }
      if (d < 1.95 && !h.dead && g.state === 'play') { s.used = true; r.sh.push(s.i); s.d.dead = true; if (s.l) s.l.c = [.12, .14, .14]; this.give(s.k); fx.flash(s.x, 1.6, s.z, c.map(v => v * 2.6), 12, 1); fx.sparks(s.x, 1.5, s.z, 26, c, 8); g.keepRun(); } }
    if (g.world.fires && r.hall) for (const [x, z, cold] of g.world.fires) if (hyp(x - h.x, z - h.z) < 18 && Math.random() < dt * 22) { const a = rnd(TAU), q = rnd(.26); fx.spawn({ x: x + Math.cos(a) * q, y: 1.25, z: z + Math.sin(a) * q, vx: rnd(-.2, .2), vz: rnd(-.2, .2), vy: rnd(1.1, 2.7), s: rnd(.34, .62), s1: .05, l: rnd(.3, .62), c: cold ? [.35, 1.7, 1.45] : [3, 1.15, .24], dr: 1.4 }); }
    if (r.hall) { // the light he came down by leads up again, once he has stepped out of it
      const G = GLADES[0], d = hyp(G.x - h.x, G.z + 2.2 - h.z); if (!this.up || this.up.dead) this.up = fx.decal(5, G.x, G.z + 2.2, 4.6, 4.6, { l: 1e9, c: [.35, 1.2, 1.05], a: .9 }); if (d < 12 && Math.random() < dt * 16) { const a = rnd(TAU), q = rnd(.3, 2); fx.spawn({ x: G.x + Math.cos(a) * q, y: .15, z: G.z + 2.2 + Math.sin(a) * q, vy: rnd(.8, 2.6), s: rnd(.07, .16), l: rnd(.7, 1.5), c: [.45, 1.8, 1.6] }); }
      if (d > 4.5) this.arm = 1; const in_ = this.arm && d < 1.6 && !h.dead && g.state === 'play', hunted = in_ && this.awake(); if (h.hurtT > .3 || !in_) this.hold = 0; if (in_ && ((this.hold = (this.hold || 0) + dt) > 1.6 || !hunted)) { this.arm = this.hold = 0; g.ascend(); } else if (hunted) { if (!this.told) { this.told = 1; g.ui.toast('Hold on. The light needs a breath to take you.', 'el'); } this.up.a = 1.4; for (let i = 0; i < 2; i++) { const a = rnd(TAU); g.fx.spawn({ x: G.x + Math.cos(a) * 2, y: .2, z: G.z + 2.2 + Math.sin(a) * 2, vx: -Math.cos(a) * 1.5, vz: -Math.sin(a) * 1.5, vy: rnd(2, 5), s: rnd(.1, .22), s1: .02, l: .8, c: [.6, 2.4, 2.1] }); } } else this.told = 0; return; }
    const D = this.door; if (!D) return; const d = hyp(D.x - h.x, D.z + 1.6 - h.z); if (d < 20) { if (!D.done) { if (Math.random() < dt * 14) fx.spawn({ x: D.x + rnd(-1, 1), y: rnd(-.4, .3), z: D.z + rnd(-1, 1), vz: rnd(.1, .7), vy: rnd(.3, 1), s: rnd(.9, 1.5), s1: rnd(1.8, 2.6), l: rnd(1, 2), k: 5, add: .5, c: [.05, .2, .18], a: .35, fin: .3 }); if (!D.said && d < 13 && !this.awake()) { D.said = 1; if (!g.tale.heard('u1') && g.tale.open()) { g.tale.told('u1'); g.tale.say('u1 u2+'); } } } }
    const n = d < 2.7 && !h.dead && g.state === 'play' && !this.awake() ? D.done ? 'shut' : 'down' : null; if (n !== this.near) { this.near = n; g.ui.ask(n && (n === 'down' ? { name: 'The halls below', verb: 'Go down' } : { name: 'The halls below', verb: 'Nothing stirs there now' })); }
  }
  give(k) { const g = this.g, h = g.hero, B = BLESS[k]; h.bless = { k, t: LONG, l: LONG }; g.snd('bless'); g.buzz(30); g.shake = Math.max(g.shake, .3); g.ui.say(3, `<h2 style="color:${B.css}">${B.name}</h2><small>${B.text}</small>`, 2.2); g.fx.decal(3, h.x, h.z, 10, 10, { l: .8, c: B.c.map(v => v * .5), fout: .2 }); }
}
