import * as THREE from 'three';
import { U } from './shade.js';
import { GLADES, PATHS, edge, solids, rnd, hallBoss } from './land.js';
// The halls under the kingdom: rooms of pale stone standing in black water. Walls to the north stand tall; those the eye looks over are broken off low.
const FIRE = [6.2, 2.7, .82], COLD = [1.1, 4.4, 3.8], TAU = Math.PI * 2;
export function buildHalls(W, g, put, M) {
  const L = { bay: [], pillar: [], snapped: [], kerb: [], tomb: [], brazier: [], statue: [], rock1: [], rock2: [] }, shafts = []; W.lamps = []; W.fires = [];
  const add = (k, x, z, ry = 0, s = 1, dy = 0, y0 = 0) => L[k].push(M(x, z, ry, s, y0 + dy - 0)), at = (k, x, z, ry, s) => { const m = M(x, z, ry, s); m.elements[13] = k === 'rock1' || k === 'rock2' ? -.5 : -.08; L[k].push(m); }, solid = (x, z, r) => { const q = [x, z, r]; q.mark = 'hall'; solids.push(q); return q; };
  const open = (x, z) => edge(x, z) < .12, post = (x, z, tall) => { if (!open(x, z)) at(tall ? 'pillar' : 'snapped', x, z, rnd() * 6, tall ? .92 : .72 + rnd() * .2); };
  const fire = (x, z, c = FIRE) => { at('brazier', x, z, rnd() * 6, 1.05); solid(x, z, .5); W.lamps.push(Object.assign(new THREE.Vector3(x, 2.1, z), { c, r: 13.5 })); W.fires.push([x, z, c === COLD]); };
  GLADES.forEach((G, i) => {
    const boss = i === hallBoss();
    if (G.round) { const n = 14; for (let k = 0; k < n; k++) { const a = k / n * TAU + .22, R = G.r + .55, x = G.x + Math.cos(a) * R, z = G.z + Math.sin(a) * R, up = Math.sin(a) < -.25; if (up && !open(x, z) && Math.abs(Math.cos(a)) < .93) { const w = TAU * R / n / 6 * 1.04; at('bay', x, z, -a - 1.5708, [w, .96, 1]); } else { post(x, z, up); } if (!up) for (const d of [-.16, 0, .16]) { const b = a + d + .22, X = G.x + Math.cos(b) * R, Z = G.z + Math.sin(b) * R; if (!open(X, Z)) at('kerb', X, Z, -b - 1.5708, [.62, .75 + rnd() * .5, 1]); } } }
    else {
      const doors = PATHS.filter(p => p.includes(i)).map(p => GLADES[p[0] === i ? p[1] : p[0]]), N = doors.find(D => D.z < G.z - 12), zn = G.z - G.h - .5, runs = N ? [[G.x - G.w, N.x - 2.7], [N.x + 2.7, G.x + G.w]] : [[G.x - G.w, G.x + G.w]];
      for (const [a, b] of runs) { const l = b - a, n = Math.max(1, Math.round(l / 5.4)); for (let k = 0; k < n; k++) at('bay', a + (k + .5) * l / n, zn, 0, [l / n / 6, .94 + .05 * (k % 2), 1]); post(a, zn + .1, true); post(b, zn + .1, true); }
      for (const s of [-1, 1]) { const x = G.x + s * (G.w + .55), n = Math.round(G.h * 2 / 3); for (let k = 0; k < n; k++) { const z = G.z - G.h + (k + .5) * G.h * 2 / n; if (!open(x, z)) at('kerb', x, z, 1.5708, [G.h * 2 / n / 3, 1 + .5 * (1 - k / n), 1]); } for (let k = 0; k < n; k++) post(x, G.z - G.h + (k + 1) * G.h * 2 / n, k < n * .5 && !(!i && s > 0)); }
      const n = Math.round(G.w * 2 / 3); for (let k = 0; k < n; k++) { const x = G.x - G.w + (k + .5) * G.w * 2 / n; if (!open(x, G.z + G.h + .5)) at('kerb', x, G.z + G.h + .5, 0, [G.w * 2 / n / 3, .8, 1]); }
    }
    // what stands inside
    const w = G.round ? G.r * .68 : G.w - .75, h = G.round ? G.r * .5 : G.h - .8; if (i || 1) { fire(G.x - w, G.z - h, boss ? COLD : FIRE); fire(G.x + w, G.z - h, boss ? COLD : FIRE); }
    if (boss) { for (const s of [-1, 1]) { fire(G.x + s * w, G.z + h - .4, COLD); for (const z of [-3.6, 1.2]) { at('pillar', G.x + s * (G.w * .62), G.z + z, 0, 1.05); const q = solid(G.x + s * G.w * .62, G.z + z, .85); q.post = 1; W.stones.set(q, [L.pillar, L.pillar.length - 1]); } } at('statue', G.x, G.z - G.h + 1.5, 0, 1.45); solid(G.x, G.z - G.h + 1.6, 1.9); W.lamps.push(Object.assign(new THREE.Vector3(G.x, 2.6, G.z - G.h + 3), { c: COLD, r: 13 })); }
    else if (G.kind === 'tombs') for (const s of [-1, 1]) for (const z of [-.42, .34]) { const x = G.x + s * G.w * .55, Z = G.z + z * G.h; if (Math.abs(Z - G.z) < 2.4 && doorsSide(i, s)) continue; at('tomb', x, Z, s > 0 ? .06 : -.06, 1.05); solid(x, Z - .75, .82); solid(x, Z + .75, .82); }
    else if (G.kind === 'pillars') for (const s of [-1, 1]) for (const z of [-.5, .45]) { const x = G.x + s * G.w * .42, Z = G.z + z * G.h; at(z < 0 ? 'pillar' : 'snapped', x, Z, 0, z < 0 ? .95 : .85); solid(x, Z, .72); }
    if (rnd() < .75 || boss) shafts.push([G.x + (rnd() - .5) * G.r * .7, G.z + (rnd() - .3) * G.r * .5, boss ? 1.5 : .8 + rnd() * .5]);
  });
  for (const [i, j] of PATHS) { const A = GLADES[i], B = GLADES[j], dx = B.x - A.x, dz = B.z - A.z, l = Math.hypot(dx, dz), ux = dx / l, uz = dz / l, ry = Math.abs(dx) > 1 ? 0 : 1.5708; for (let t = 1.5; t < l; t += 3) for (const s of [-1, 1]) { const x = A.x + ux * t - uz * s * 2.65, z = A.z + uz * t + ux * s * 2.65; if (edge(x, z) > .2) { at('kerb', x, z, ry, [1, .7 + rnd() * .5, .9]); if (Math.round(t / 3) % 2 && Math.abs(edge(x, z)) < 1.4) post(x - uz * s * .2, z + ux * s * .2 + 0, s * (Math.abs(dx) > 1 ? ux : -uz) * 0 + (Math.abs(dx) > 1 ? z < A.z : rnd() < .5)); } } }
  for (let i = 0; i < 260; i++) { const x = (rnd() - .5) * 90, z = (rnd() - .5) * 110, e = edge(x, z); if (e > 2.4 && e < 16) at(i % 2 ? 'rock1' : 'rock2', x, z, rnd() * 6, .6 + rnd() * rnd() * 2.1); }
  for (const G of GLADES) if (G.stone) W.stoneAt(G, put, M);
  for (const k in L) if (L[k].length) put(k, L[k]); W.shafts(g, shafts); W.near = W.lamps.slice(0, 4); while (W.near.length < 4) W.near.push(W.lamps[0]);
}
const doorsSide = (i, s) => PATHS.some(p => p.includes(i) && Math.sign(GLADES[p[0] === i ? p[1] : p[0]].x - GLADES[i].x) === s);
