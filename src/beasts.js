import * as THREE from 'three';
import { bakeBeast, CLIPS } from './rig.js';
import { material } from './shade.js';
import { edge, groundY, inside } from './land.js';
// The Antlered: drawing a crowd in one call per kind, and how each beast thinks.
export const KINDS = {
  wolf: { hp: 26, dmg: 5.5, speed: 5.5, r: .5, mass: 1, top: 1.6, sc: .92, runLen: 2.6, look: { stride: .52, bounce: 1 }, name: 'Bone wolf' },
  stag: { hp: 130, dmg: 20, speed: 3.9, r: .8, mass: 3.4, top: 2.9, sc: .9, runLen: 3.6, look: { stride: .75, bounce: .8 }, name: 'Bark stag' },
  boar: { hp: 80, dmg: 14, speed: 3.5, r: .75, mass: 2.6, top: 1.75, sc: 1, runLen: 2.1, look: { stride: .4, bounce: .6 }, name: 'Rot boar' },
};
const MAX = 96, LOOP = { idle: 1.6, trot: 1, run: 1, charge: 1, brace: .7, held: .55, fly: .4 };
export class Crowd {
  constructor(scene, pack) {
    this.k = {}; for (const n in KINDS) { const { tex, start } = bakeBeast(pack[n].bones, KINDS[n].look), g = new THREE.InstancedBufferGeometry(), src = pack[n].geo; g.index = src.index; for (const a in src.attributes) g.setAttribute(a, src.attributes[a]); const at = {}; for (const a of ['iPos', 'iAnim', 'iTint', 'iTilt']) { at[a] = new THREE.InstancedBufferAttribute(new Float32Array(MAX * 4), 4).setUsage(THREE.DynamicDrawUsage); g.setAttribute(a, at[a]); } g.instanceCount = 0; const m = material('crowd', { detail: .6, dscale: .9, rim: 1.35 }); m.uniforms.uBones.value = tex; const o = new THREE.Mesh(g, m); o.frustumCulled = false; o.userData.cast = true; scene.add(o); if (n === 'boar') m.uniforms.uGlow.value = .3; this.k[n] = { g, at, start, o }; }
  }
  frame(f, k) { // which two baked frames to mix
    const st = this.k[f.kind].start, n = CLIPS[f.clip], loop = LOOP[f.clip]; let x = loop ? ((f.ct % 1) + 1) % 1 * n : Math.min(.9999, f.ct) * (n - 1), i = Math.floor(x); const a = st[f.clip] + i, b = st[f.clip] + (loop ? (i + 1) % n : Math.min(n - 1, i + 1)); if (f.cx > 0) return [f.last, b, 1 - f.cx / .1]; f.now = x - i > .5 ? b : a; return [a, b, x - i];
  }
  draw(foes) { const n = { wolf: 0, stag: 0, boar: 0 }; for (const f of foes) { if (f.far) continue; const K = this.k[f.kind], i = n[f.kind]; if (i >= MAX) continue; n[f.kind]++; const o = i * 4, fr = this.frame(f), a = K.at; a.iPos.array.set([f.x, f.y, f.z, f.yaw], o); a.iAnim.array.set([fr[0], fr[1], fr[2], f.sc * (1 + .15 * (f.pop = Math.max(0, (f.pop || 0) - this.rdt * 8)))], o); a.iTint.array.set([f.dead ? -Math.min(1, (f.dk = (f.dk || 0) + this.rdt * 4)) : (f.flash = Math.max(0, f.flash - this.rdt * 12)), Math.min(1.1, f.marks * .11 + (f.lit || 0)), f.dis, f.warn || 0], o); a.iTilt.array.set([f.rx || 0, (f.rz || 0) + (f.lean || 0), 0, f.K.top * .5], o); } for (const k in n) { const K = this.k[k]; K.g.instanceCount = n[k]; K.o.visible = n[k] > 0; for (const a in K.at) { K.at[a].clearUpdateRanges(); K.at[a].addUpdateRange(0, n[k] * 4); K.at[a].needsUpdate = true; } } }
}
const laneHalf = f => f.boss ? 1.95 : 1.28 * f.sc; // the painted lane is exactly what hurts
let ids = 0;
export function make(kind, x, z, mul, o = {}) { const K = KINDS[kind]; return { kind, K, id: ids++, x, z, y: groundY(x, z), vx: 0, vz: 0, vy: 0, yaw: Math.atan2(-x, -z), hp: K.hp * mul, max: K.hp * mul, marks: 0, sc: K.sc * (.92 + Math.random() * .16), state: 'rise', t: 0, clip: 'rise', ct: 0, cx: 0, last: 0, now: 0, flash: 0, dis: 0, cd: .5 + Math.random() * 1.6, side: Math.random() < .5 ? 1 : -1, want: 4.6 + Math.random() * 2.5, held: 0, air: false, rx: 0, rz: 0, ...o }; }
export function anim(f, clip) { if (f.clip === clip) return; f.last = f.now; f.cx = .1; f.clip = clip; f.ct = 0; }
const TAU = Math.PI * 2, turn = (f, a, k) => { const d = ((a - f.yaw + Math.PI * 3) % TAU + TAU) % TAU - Math.PI; f.yaw += Math.max(-k, Math.min(k, d)); return Math.abs(d); };
// one step of thinking and moving. g = the fight (hero, hurt(), fx, sound)
export function think(f, dt, g) {
  const h = g.hero, dx = h.x - f.x, dz = h.z - f.z, D = Math.hypot(dx, dz) || .01, ux = dx / D, uz = dz / D, K = f.K, A = g.level; f.t += dt;  f.cx = Math.max(0, f.cx - dt); f.lit = Math.max(0, (f.lit || 0) - dt * 3); f.warn = Math.max(0, (f.warn || 0) - dt * 5); f.lean = (f.lean || 0) * Math.exp(-9 * dt); f.stg = Math.max(0, (f.stg || 0) - dt * 22); let tx = 0, tz = 0, acc = 9;
  const go = (s, st) => { f.state = s; f.t = 0; }, face = Math.atan2(dx, dz); f.far = D > 25;
  if (f.far) { if (f.dead) { f.dis = 2; return; } if (f.state === 'sleep') return; if (D > 40 && !f.boss) { if (f.pack < 0) { f.dead = true; f.dis = 2; return; } f.x = f.hx; f.z = f.hz; f.y = groundY(f.x, f.z); f.hp = f.max; f.air = false; f.rx = f.rz = 0; f.marks = 0; go('sleep'); return; } }
  if (f.elite && !f.dead) { if (!f.aura || f.aura.dead) f.aura = g.fx.decal(6, f.x, f.z, 1, 1, { l: 1e9, c: [.35, .9, 1.6], a: .8 }); const A2 = f.aura; A2.x = f.x; A2.z = f.z; A2.w = A2.h = (f.K.r + .9) * 2.2 + .1 * Math.sin(f.t * 3); A2.yaw = f.t * .5; if (f.tr.thorn && f.state !== 'sleep' && f.state !== 'rouse' && !h.dead && (f.sp = (f.sp || 1.5) - dt) < 0 && D < 13) { f.sp = 3.2; g.spikes(f); } }
  if (f.air) { f.vy -= 24 * dt; f.y += f.vy * dt; f.x += f.vx * dt; f.z += f.vz * dt; f.rx += f.wx * dt; f.rz += f.wz * dt; f.ct += dt / LOOP.fly; const gy = groundY(f.x, f.z); if (f.y <= gy && f.vy < 0) { f.y = gy; f.air = false; g.fx.splash(f.x, f.z, 9, .9 + K.mass * .15); g.landed(f); if (f.dead) { f.rx = f.rz = 0; f.state = 'dead'; f.t = .2; f.ct = .45; f.clip = 'death'; f.cx = 0; f.vx *= .35; f.vz *= .35; } else { f.rx = f.rz = 0; go('down'); f.clip = 'death'; f.ct = .5; f.cx = 0; } } if (inside(f, 0, true)) { f.vx *= .3; f.vz *= .3; } return; }
  if (f.dead) { f.ct += dt / .62; f.vx *= Math.exp(-6 * dt); f.vz *= Math.exp(-6 * dt); f.x += f.vx * dt; f.z += f.vz * dt; if (f.t > (f.stay || 1.5)) { f.dis += dt * .95; f.y -= dt * .1; } return; }
  if (f.held > 0) { f.held -= dt; anim(f, 'held'); f.ct += dt / LOOP.held; f.vx *= Math.exp(-14 * dt); f.vz *= Math.exp(-14 * dt); if (f.tele) { f.tele.dead = true; f.tele = null; } if (f.held <= 0) go('move'); f.x += f.vx * dt; f.z += f.vz * dt; f.y = groundY(f.x, f.z) - .22; return; }
  if (f.boss && !f.ph2 && f.hp < f.max * .5 && f.state !== 'brace' && f.state !== 'charge') { f.ph2 = true; f.n = 0; go('howl'); f.said = 0; }
  switch (f.state) {
    case 'sleep': { if (!h.dead && D < (f.boss ? 12 : 8.5) && g.state === 'play') { g.wake(f); break; } f.nap -= dt; if (f.nap < 0) { f.nap = 3 + Math.random() * 9; f.go = f.boss || Math.random() < .4 ? 0 : [f.hx + (Math.random() - .5) * 3, f.hz + (Math.random() - .5) * 3]; } if (f.go) { const ax = f.go[0] - f.x, az = f.go[1] - f.z, l = Math.hypot(ax, az); if (l < .3 || f.nap < 1) f.go = 0; else { turn(f, Math.atan2(ax, az), dt * 3); tx = ax / l * 1.1; tz = az / l * 1.1; } } const w = Math.hypot(f.vx, f.vz); if (w > .4) { anim(f, 'trot'); f.ct += dt * .75; } else { anim(f, 'idle'); f.ct += dt / 2.4; } break; }
    case 'rouse': turn(f, face, dt * 9); if (f.t > 0) { anim(f, 'brace'); f.ct += dt / LOOP.brace; } if (f.t > (f.boss ? 1.4 : .42)) { go('move'); f.cd = Math.random() * .8; } break;
    case 'rise': anim(f, 'rise'); f.ct += dt / .6; if (f.t > .6) go('move'); break;
    case 'down': f.ct = .5; if (f.t > .55) { go('rise'); f.ct = 0; f.clip = 'rise'; } break;
    case 'hit': anim(f, 'hit'); f.ct += dt / .28; if (f.t > .28) go('move'); break;
    case 'move': {
      f.cd -= dt; let sp = K.speed * A.speed, want = f.want; const ready = f.cd <= 0 && !h.dead;
      if (f.kind === 'stag') { want = 7.5; if (f.boss) { if (ready) { go(D < 4.6 && f.last_ !== 'stomp' ? 'stomp' : 'brace'); f.last_ = f.state; f.n = 0; g.snd('snort', f); break; } want = 3.4; }
        if (ready && D < 14 && D > 3 && g.seen(f) && g.token(f)) { go('brace'); g.snd('snort', f); break; } if (ready && D < 2.6) { go('bite'); break; } }
      else if (f.kind === 'boar') { want = 1.6; if (ready && D < 2.5) { go('bite'); g.snd('growl', f); break; } }
      else if (ready && D < (f.slot ? f.slot.r + 1.2 : 5) && (!f.slot || f.slot.r < 3) && g.token(f)) { go('stalk'); break; }
      if (f.slot && D < 16) { const s = f.slot, a = Math.atan2(-dx, -dz), da = ((s.a - a + Math.PI * 3) % TAU + TAU) % TAU - Math.PI, far = Math.abs(da) > .5, r = far ? Math.max(s.r, Math.min(D, 4.2)) : s.r, b = a + Math.max(-.6, Math.min(.6, da)), X = h.x + Math.sin(b) * r - f.x, Z = h.z + Math.cos(b) * r - f.z, l = Math.hypot(X, Z) || 1, v = sp * (far ? 1.35 : 1.1) * Math.min(1, l / .7); tx = X / l * v; tz = Z / l * v; turn(f, l > 1.6 ? Math.atan2(X, Z) : face, dt * 9); break; }
      turn(f, face, dt * 7); // circle around the hero, then close in
      const r = D - want; if (r > 1) { tx = ux * sp; tz = uz * sp; if (D < 11) { tx += -uz * f.side * sp * .45; tz += ux * f.side * sp * .45; } } else if (r < -1 && f.kind !== 'boar') { tx = -ux * sp * .5; tz = -uz * sp * .5; } else if (f.kind !== 'boar') { const w = .36; tx = -uz * f.side * sp * w; tz = ux * f.side * sp * w; if (Math.random() < dt * .25) f.side *= -1; }
      break; }
    case 'stalk': turn(f, face, dt * 9); if (D > 3.1) { tx = ux * K.speed * 1.35; tz = uz * K.speed * 1.35; } else if (g.biting() < A.bites) go('bite'); if (f.t > 1.3) { go('move'); f.cd = .6; } break;
    case 'bite': { anim(f, 'attack'); const L = f.kind === 'wolf' ? .8 / A.wind : .95 / A.wind; f.ct += dt / L; const p = f.t / L; if (p < .44) { turn(f, face, dt * 6); f.warn = 1; if (!f.said) { f.said = 1; g.snd(f.kind === 'wolf' ? 'snarl' : 'growl', f); } } else if (p < .62) { const s = f.kind === 'wolf' ? 12.5 : 6; tx = Math.sin(f.yaw) * s; tz = Math.cos(f.yaw) * s; acc = 40; if (!f.bit && D < K.r + 1.05 + (f.kind === 'wolf' ? 0 : .5) && Math.cos(face - f.yaw) > .3) { f.bit = 1; g.hurt(K.dmg, ux, uz, f); } } if (p >= 1) { go('move'); f.bit = f.said = 0; f.cd = (1.1 + Math.random() * 1.6) * A.rest; } break; }
    case 'brace': { anim(f, 'brace'); f.ct += dt / LOOP.brace; const L = (f.boss && f.n ? .62 : 1.05) / A.wind; if (!f.tele) { f.tele = g.fx.decal(2, f.x, f.z, laneHalf(f) * 2.1, 15, { yaw: f.yaw, l: L + .12, c: [2.1, .34, .14], a: .85, fout: .12, prog: 0 }); } if (f.t < L * .72) turn(f, face, dt * 4); f.warn = (.5 + .5 * f.t / L) * (f.boss ? .55 : 1); const T = f.tele; T.prog = f.t / L; T.yaw = f.yaw; T.x = f.x + Math.sin(f.yaw) * 7.2; T.z = f.z + Math.cos(f.yaw) * 7.2; if (f.t > L) { go('charge'); f.tele = null; f.rammed = new Set(); g.snd('charge', f); } break; }
    case 'charge': { anim(f, 'charge'); f.ct += dt * 2.7; const s = 16.5; tx = Math.sin(f.yaw) * s; tz = Math.cos(f.yaw) * s; acc = 14; f.spl = (f.spl || 0) + dt; if (f.spl > .07) { f.spl = 0; g.fx.splash(f.x, f.z, 5, 1.1); } const ahead = dx * Math.sin(f.yaw) + dz * Math.cos(f.yaw), aside = Math.abs(dx * Math.cos(f.yaw) - dz * Math.sin(f.yaw)); if (!f.bit && aside < laneHalf(f) && ahead > -.6 && ahead < 1.5 * f.sc + .3) { f.bit = 1; g.hurt(K.dmg, Math.sin(f.yaw), Math.cos(f.yaw), f, 1.6); } g.ram(f); if (f.t > .85 || edge(f.x, f.z) > .1) { go('tired'); f.bit = 0; } break; }
    case 'broken': anim(f, 'held'); f.ct += dt / LOOP.held * .5; if (f.t > 1.7) { go('move'); f.cd = .3; } break;
    case 'tired': anim(f, 'idle'); f.ct += dt; if (f.boss && f.ph2 && f.n < 2) { if (f.t > .22) { f.n++; go('brace'); } break; } if (f.t > (f.boss ? 1.5 : .8)) { go('move'); f.cd = (f.boss ? .9 : 2.4 + Math.random() * 2) * A.rest; } break;
    case 'stomp': { anim(f, 'brace'); f.ct += dt / LOOP.brace; const L = .95 / A.wind, R = 5; if (!f.tele) f.tele = g.fx.decal(1, f.x, f.z, R * 2, R * 2, { l: L + .1, c: [2.1, .34, .14], a: .9, fout: .1, prog: 0 }); f.tele.prog = f.t / L; f.warn = .55; if (f.t > L) { f.tele = null; g.stomp(f, R); if (D < R) g.hurt(24, ux, uz, f, 1.5); go('tired'); f.n = 9; } break; }
    case 'howl': { anim(f, 'attack'); f.ct = .35 + .15 * Math.sin(f.t * 9); f.warn = .6; if (!f.said) { f.said = 1; g.howl(f); } if (f.t > 1.3) { f.said = 0; f.n = 0; go('brace'); } break; }
  }
  const m = 1 - Math.exp(-acc * dt); f.vx += (tx - f.vx) * m; f.vz += (tz - f.vz) * m; f.x += f.vx * dt; f.z += f.vz * dt; f.y = groundY(f.x, f.z) - (f.state === 'broken' ? .6 * Math.min(1, f.t * 6, (1.7 - f.t) * 6) : 0); const v = Math.hypot(f.vx, f.vz);
  if (f.state === 'move' || f.state === 'stalk') { if (v > K.speed * .55) { anim(f, 'run'); f.ct += dt * v / (K.runLen * f.sc); } else if (v > .5) { anim(f, 'trot'); f.ct += dt * Math.max(.6, v / (K.runLen * .42 * f.sc)); } else { anim(f, 'idle'); f.ct += dt / LOOP.idle; } if (f.y < -.05 && v > 2 && Math.random() < dt * 6) g.world.drop(f.x, f.z, .5, .22); }
  inside(f, K.r * .8);
}
