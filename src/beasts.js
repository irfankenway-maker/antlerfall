import * as THREE from 'three';
import { bakeBeast, CLIPS } from './rig.js';
import { material } from './shade.js';
import { ARENA, groundY, solids } from './world.js';
// The Antlered: drawing a crowd in one call per kind, and how each beast thinks.
export const KINDS = {
  wolf: { hp: 26, dmg: 8, speed: 6.3, r: .5, mass: 1, top: 1.6, sc: .92, runLen: 2.6, look: { stride: .52, bounce: 1 }, name: 'Bone wolf' },
  stag: { hp: 130, dmg: 20, speed: 4.2, r: .8, mass: 3.4, top: 2.9, sc: .9, runLen: 3.6, look: { stride: .75, bounce: .8 }, name: 'Bark stag' },
  boar: { hp: 80, dmg: 14, speed: 3.9, r: .75, mass: 2.6, top: 1.75, sc: 1, runLen: 2.1, look: { stride: .4, bounce: .6 }, name: 'Rot boar' },
};
const MAX = 96, LOOP = { idle: 1.6, trot: 1, run: 1, charge: 1, brace: .7, held: .55, fly: .4 };
export class Crowd {
  constructor(scene, pack) {
    this.k = {}; for (const n in KINDS) { const { tex, start } = bakeBeast(pack[n].bones, KINDS[n].look), g = new THREE.InstancedBufferGeometry(), src = pack[n].geo; g.index = src.index; for (const a in src.attributes) g.setAttribute(a, src.attributes[a]); const at = {}; for (const a of ['iPos', 'iAnim', 'iTint', 'iTilt']) { at[a] = new THREE.InstancedBufferAttribute(new Float32Array(MAX * 4), 4).setUsage(THREE.DynamicDrawUsage); g.setAttribute(a, at[a]); } g.instanceCount = 0; const m = material('crowd', { detail: .6, dscale: .9, rim: 1.35 }); m.uniforms.uBones.value = tex; const o = new THREE.Mesh(g, m); o.frustumCulled = false; o.userData.cast = true; scene.add(o); this.k[n] = { g, at, start, o }; }
  }
  frame(f, k) { // which two baked frames to mix
    const st = this.k[f.kind].start, n = CLIPS[f.clip], loop = LOOP[f.clip]; let x = loop ? ((f.ct % 1) + 1) % 1 * n : Math.min(.9999, f.ct) * (n - 1), i = Math.floor(x); const a = st[f.clip] + i, b = st[f.clip] + (loop ? (i + 1) % n : Math.min(n - 1, i + 1)); if (f.cx > 0) return [f.last, b, 1 - f.cx / .1]; f.now = x - i > .5 ? b : a; return [a, b, x - i];
  }
  draw(foes) { const n = { wolf: 0, stag: 0, boar: 0 }; for (const f of foes) { const K = this.k[f.kind], i = n[f.kind]; if (i >= MAX) continue; n[f.kind]++; const o = i * 4, fr = this.frame(f), a = K.at; a.iPos.array.set([f.x, f.y, f.z, f.yaw], o); a.iAnim.array.set([fr[0], fr[1], fr[2], f.sc], o); a.iTint.array.set([f.flash * .7, Math.min(1.1, f.marks * .11 + (f.lit || 0)), f.dis, f.id], o); a.iTilt.array.set([f.rx || 0, f.rz || 0, 0, f.K.top * .5], o); } for (const k in n) { const K = this.k[k]; K.g.instanceCount = n[k]; K.o.visible = n[k] > 0; for (const a in K.at) { K.at[a].clearUpdateRanges(); K.at[a].addUpdateRange(0, n[k] * 4); K.at[a].needsUpdate = true; } } }
}
let ids = 0;
export function make(kind, x, z, mul, o = {}) { const K = KINDS[kind]; return { kind, K, id: ids++, x, z, y: groundY(x, z), vx: 0, vz: 0, vy: 0, yaw: Math.atan2(-x, -z), hp: K.hp * mul, max: K.hp * mul, marks: 0, sc: K.sc * (.92 + Math.random() * .16), state: 'rise', t: 0, clip: 'rise', ct: 0, cx: 0, last: 0, now: 0, flash: 0, dis: 0, cd: .5 + Math.random() * 1.6, side: Math.random() < .5 ? 1 : -1, want: 4.6 + Math.random() * 2.5, held: 0, air: false, rx: 0, rz: 0, ...o }; }
export function anim(f, clip) { if (f.clip === clip) return; f.last = f.now; f.cx = .1; f.clip = clip; f.ct = 0; }
const TAU = Math.PI * 2, turn = (f, a, k) => { const d = ((a - f.yaw + Math.PI * 3) % TAU + TAU) % TAU - Math.PI; f.yaw += Math.max(-k, Math.min(k, d)); return Math.abs(d); };
// one step of thinking and moving. g = the fight (hero, hurt(), fx, sound)
export function think(f, dt, g) {
  const h = g.hero, dx = h.x - f.x, dz = h.z - f.z, D = Math.hypot(dx, dz) || .01, ux = dx / D, uz = dz / D, K = f.K, A = g.level; f.t += dt; f.flash = Math.max(0, f.flash - dt * 9); f.cx = Math.max(0, f.cx - dt); f.lit = Math.max(0, (f.lit || 0) - dt * 3); let tx = 0, tz = 0, acc = 9;
  const go = (s, st) => { f.state = s; f.t = 0; }, face = Math.atan2(dx, dz);
  if (f.air) { f.vy -= 24 * dt; f.y += f.vy * dt; f.x += f.vx * dt; f.z += f.vz * dt; f.rx += f.wx * dt; f.rz += f.wz * dt; f.ct += dt / LOOP.fly; const gy = groundY(f.x, f.z); if (f.y <= gy && f.vy < 0) { f.y = gy; f.air = false; g.fx.splash(f.x, f.z, 9, .9 + K.mass * .15); g.landed(f); if (f.dead) { f.rx = f.rz = 0; f.state = 'dead'; f.t = .2; f.ct = .45; f.clip = 'death'; f.cx = 0; f.vx *= .35; f.vz *= .35; } else { f.rx = f.rz = 0; go('down'); f.clip = 'death'; f.ct = .5; f.cx = 0; } } bounds(f, true); return; }
  if (f.dead) { f.ct += dt / .62; f.vx *= Math.exp(-6 * dt); f.vz *= Math.exp(-6 * dt); f.x += f.vx * dt; f.z += f.vz * dt; if (f.t > (f.stay || 1.5)) { f.dis += dt * .95; f.y -= dt * .1; } return; }
  if (f.held > 0) { f.held -= dt; anim(f, 'held'); f.ct += dt / LOOP.held; f.vx *= Math.exp(-14 * dt); f.vz *= Math.exp(-14 * dt); if (f.tele) { f.tele.dead = true; f.tele = null; } if (f.held <= 0) go('move'); f.x += f.vx * dt; f.z += f.vz * dt; f.y = groundY(f.x, f.z); return; }
  switch (f.state) {
    case 'rise': anim(f, 'rise'); f.ct += dt / .6; if (f.t > .6) go('move'); break;
    case 'down': f.ct = .5; if (f.t > .55) { go('rise'); f.ct = 0; f.clip = 'rise'; } break;
    case 'hit': anim(f, 'hit'); f.ct += dt / .28; if (f.t > .28) go('move'); break;
    case 'move': {
      f.cd -= dt; let sp = K.speed * A.speed, want = f.want; const ready = f.cd <= 0 && !h.dead;
      if (f.kind === 'stag') { want = 7.5; if (ready && D < 14 && D > 3 && g.token(f)) { go('brace'); g.snd('snort', f); break; } if (ready && D < 2.6) { go('bite'); break; } }
      else if (f.kind === 'boar') { want = 1.6; if (ready && D < 2.5) { go('bite'); g.snd('growl', f); break; } }
      else if (ready && D < 6.4 && g.token(f)) { go('stalk'); break; }
      turn(f, face, dt * 7); // circle around the hero, then close in
      const r = D - want; if (r > 1) { tx = ux * sp; tz = uz * sp; if (D < 11) { tx += -uz * f.side * sp * .45; tz += ux * f.side * sp * .45; } } else if (r < -1 && f.kind !== 'boar') { tx = -ux * sp * .5; tz = -uz * sp * .5; } else if (f.kind !== 'boar') { const w = .36; tx = -uz * f.side * sp * w; tz = ux * f.side * sp * w; if (Math.random() < dt * .25) f.side *= -1; }
      break; }
    case 'stalk': turn(f, face, dt * 9); if (D > 3.1) { tx = ux * K.speed * 1.35; tz = uz * K.speed * 1.35; } else go('bite'); if (f.t > 1.3) { go('move'); f.cd = .6; } break;
    case 'bite': { anim(f, 'attack'); const L = f.kind === 'wolf' ? .62 / A.wind : .85 / A.wind; f.ct += dt / L; const p = f.t / L; if (p < .34) { turn(f, face, dt * 6); f.lit = .55; if (!f.said) { f.said = 1; g.snd(f.kind === 'wolf' ? 'snarl' : 'growl', f); } } else if (p < .55) { const s = f.kind === 'wolf' ? 11 : 6; tx = Math.sin(f.yaw) * s; tz = Math.cos(f.yaw) * s; acc = 40; if (!f.bit && D < K.r + 1.05 + (f.kind === 'wolf' ? 0 : .5) && Math.cos(face - f.yaw) > .3) { f.bit = 1; g.hurt(K.dmg, ux, uz, f); } } if (p >= 1) { go('move'); f.bit = f.said = 0; f.cd = (1.1 + Math.random() * 1.6) * A.rest; } break; }
    case 'brace': { anim(f, 'brace'); f.ct += dt / LOOP.brace; const L = 1.05 / A.wind; if (!f.tele) { f.tele = g.fx.decal(2, f.x, f.z, 2.1, 15, { yaw: f.yaw, l: L + .12, c: [2.1, .34, .14], a: .85, fout: .12, prog: 0 }); } if (f.t < L * .72) turn(f, face, dt * 4); f.lit = f.t / L; const T = f.tele; T.prog = f.t / L; T.yaw = f.yaw; T.x = f.x + Math.sin(f.yaw) * 7.2; T.z = f.z + Math.cos(f.yaw) * 7.2; if (f.t > L) { go('charge'); f.tele = null; f.rammed = new Set(); g.snd('charge', f); } break; }
    case 'charge': { anim(f, 'charge'); f.ct += dt * 2.7; const s = 16.5; tx = Math.sin(f.yaw) * s; tz = Math.cos(f.yaw) * s; acc = 14; f.spl = (f.spl || 0) + dt; if (f.spl > .07) { f.spl = 0; g.fx.splash(f.x, f.z, 5, 1.1); } if (!f.bit && D < 1.5 * f.sc + .4) { f.bit = 1; g.hurt(K.dmg, Math.sin(f.yaw), Math.cos(f.yaw), f, 1.6); } g.ram(f); if (f.t > .85 || Math.hypot(f.x, f.z) > ARENA + .6) { go('tired'); f.bit = 0; } break; }
    case 'tired': anim(f, 'idle'); f.ct += dt; if (f.t > .8) { go('move'); f.cd = (2.4 + Math.random() * 2) * A.rest; } break;
  }
  const m = 1 - Math.exp(-acc * dt); f.vx += (tx - f.vx) * m; f.vz += (tz - f.vz) * m; f.x += f.vx * dt; f.z += f.vz * dt; f.y = groundY(f.x, f.z); const v = Math.hypot(f.vx, f.vz);
  if (f.state === 'move' || f.state === 'stalk') { if (v > K.speed * .55) { anim(f, 'run'); f.ct += dt * v / (K.runLen * f.sc); } else if (v > .5) { anim(f, 'trot'); f.ct += dt * Math.max(.6, v / (K.runLen * .42 * f.sc)); } else { anim(f, 'idle'); f.ct += dt / LOOP.idle; } if (f.y < -.05 && v > 2 && Math.random() < dt * 6) g.world.drop(f.x, f.z, .5, .22); }
  bounds(f);
}
export function bounds(f, soft) { const r = Math.hypot(f.x, f.z), M = ARENA + (soft ? 1.2 : .4); if (r > M && f.state !== 'rise') { f.x *= M / r; f.z *= M / r; if (soft) { f.vx *= .3; f.vz *= .3; } } if (!f.air) for (const s of solids) { const dx = f.x - s[0], dz = f.z - s[1], d = Math.hypot(dx, dz), q = s[2] + (f.K ? f.K.r : .35); if (d < q) { f.x = s[0] + dx / (d || 1) * q; f.z = s[1] + dz / (d || 1) * q; } } }
