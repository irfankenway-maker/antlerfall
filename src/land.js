// The lie of the land: glades joined by old causeways, from the landing in the south to the gate in the north.
// The first road is laid by hand. Every road after it is laid anew from its own seed.
export const SIZE = 170, GATE = [0, -52];
const HAND = [
  { x: 0, z: 64, r: 8.5, name: 'The Landing' }, { x: -15, z: 42, r: 12, name: 'Lantern Shallows', mark: 'lanterntree' }, { x: 17, z: 27, r: 13, name: 'The Bent Wood', mark: 'skull' }, { x: 45, z: 11, r: 9.5, name: 'Widow\'s Islet', mark: 'statue' },
  { x: -15, z: 5, r: 14, name: 'The Sunken Market', mark: 'stalls' }, { x: -46, z: -6, r: 9.5, name: 'The Hollow Stair', mark: 'stair' }, { x: 13, z: -19, r: 13.5, name: 'Root Court', mark: 'bell' }, { x: GATE[0], z: GATE[1], r: 17, name: 'The Last Gate' },
], WAYS = [[0, 1], [1, 2], [2, 3], [2, 4], [4, 5], [4, 6], [6, 7]];
const NAMES = { lanterntree: ['Lantern Shallows', 'The Kept Lights', 'Ferryman\'s Rest'], skull: ['The Bent Wood', 'Oldhorn\'s Rest', 'The Listening Skull'], statue: ['Widow\'s Islet', 'The Kneeling King', 'Candle Water'], stalls: ['The Sunken Market', 'Saltfair', 'Penny Green'], stair: ['The Hollow Stair', 'Stair to Nothing', 'The Lost Tower'], bell: ['Root Court', 'The Drowned Bell', 'Evensong'] };
// Lanternrest stands on stilts in open water: round decks and the walks between them
export const HOME = -7, DECK = .55, WALK = 1.35;
const DECKS = [{ x: 0, z: 17.5, r: 3.6, name: 'The Landing Stage' }, { x: 0, z: 3, r: 7.2, name: 'Lanternrest' }, { x: -14.5, z: .5, r: 4.9, name: 'Hild\'s Forge' }, { x: 14.5, z: 1, r: 4.9, name: 'Nan\'s Stall' }, { x: -9.5, z: -13.5, r: 4.5, name: 'Ysolt\'s Hearth' }, { x: 6.5, z: -14.5, r: 5.3, name: 'The Bell' }], WALKS = [[0, 1], [1, 2], [1, 3], [1, 4], [1, 5], [4, 5]];
export let GLADES = HAND, PATHS = WAYS;
let seed = 11, wob = 0; export const rnd = () => (seed = seed * 16807 % 2147483647) / 2147483647;
const lat = new Float32Array(4096).map(() => rnd() * 2 - 1);
export const n2 = (x, y) => { const i = Math.floor(x), j = Math.floor(y); let f = x - i, g = y - j; f = f * f * (3 - 2 * f); g = g * g * (3 - 2 * g); const A = (p, q) => lat[((q & 63) << 6) + (p & 63)]; return (A(i, j) * (1 - f) + A(i + 1, j) * f) * (1 - g) + (A(i, j + 1) * (1 - f) + A(i + 1, j + 1) * f) * g; };
export const ss = (a, b, x) => { x = Math.min(1, Math.max(0, (x - a) / (b - a))); return x * x * (3 - 2 * x); };
const straight = (x, z) => { let b = 99; for (const [i, j] of WALKS) { const A = DECKS[i], B = DECKS[j], dx = B.x - A.x, dz = B.z - A.z, t = Math.min(1, Math.max(0, ((x - A.x) * dx + (z - A.z) * dz) / (dx * dx + dz * dz))); b = Math.min(b, Math.hypot(x - A.x - dx * t, z - A.z - dz * t)); } return b; };
const homeEdge = (x, z) => { let g = 99; for (const G of DECKS) g = Math.min(g, Math.hypot(x - G.x, z - G.z) - G.r); return Math.min(g, straight(x, z) - WALK); };
const onPath = (x, z) => { // distance to the nearest causeway, which bends a little on its way
  let b = 99; for (const [i, j] of PATHS) { const A = GLADES[i], B = GLADES[j], dx = B.x - A.x, dz = B.z - A.z, L = dx * dx + dz * dz, t = Math.min(1, Math.max(0, ((x - A.x) * dx + (z - A.z) * dz) / L)), l = Math.sqrt(L), k = Math.sin(t * Math.PI) * 2.6 * ((i + j) % 2 ? 1 : -1); b = Math.min(b, Math.hypot(x - A.x - dx * t + dz / l * k, z - A.z - dz * t - dx / l * k)); } return b; };
const rawEdge = (x, z) => { let g = 99; for (const G of GLADES) g = Math.min(g, Math.hypot(x - G.x, z - G.z) - G.r); g += n2(x * .22 + 5 + wob, z * .22) * 1.5 * (Math.hypot(x - GATE[0], z - GATE[1]) < 22 ? .25 : 1); const p = onPath(x, z) - 3 - .5 * n2(x * .4, z * .4 + 9), k = 2.2, h = Math.max(0, k - Math.abs(g - p)) / k; return Math.min(g, p) - h * h * k * .25; };
const rawHeight = (x, z, s, p) => {
  let h = .06 + n2(x * .16 + 9 + wob, z * .16 + 4) * .42 + n2(x * .5, z * .5 + 30) * .1 + n2(x * 1.6 + 7, z * 1.6) * .025; h -= .34 * ss(.08, .42, n2(x * .075 + 21 + wob, z * .075 + 3)); h = Math.max(h, -.34 - .1 * n2(x * .4, z * .4)); const road = ss(3.2, 1.6, p); h += (Math.max(h, .07 + .03 * n2(x * .9, z * .9)) - h) * road;
  const o = ss(.7, 6.5, s), n = n2(x * .055 + 3, z * .055 + 8) + (z < -66 ? .7 : 0), out = -1.15 + n2(x * .15, z * .15) * .4 + (2.05 + n2(x * .2, z * .2) * .7) * ss(-.12, .22, n); return h * (1 - o) + out * o; };
const N = 341, D = SIZE / (N - 1), H = new Float32Array(N * N), E = new Float32Array(N * N), R = new Float32Array(N * N), B = new Float32Array(N * N);
export const land = { seed: null, home: false };
const solve = () => { for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) { const x = i * D - SIZE / 2, z = j * D - SIZE / 2, k = j * N + i; if (land.home) { const e = E[k] = homeEdge(x, z), d = Math.hypot(x * .8, z + 3), n = n2(x * .055 + 3, z * .055 + 8); R[k] = e < 6 ? straight(x, z) : 9; B[k] = -1.25 + n2(x * .15, z * .15) * .3 + (2 + n2(x * .2, z * .2) * .7) * ss(-.12, .25, n) * ss(25, 34, d); H[k] = e < -.3 ? DECK : B[k]; continue; } E[k] = rawEdge(x, z); R[k] = E[k] < 6 ? onPath(x, z) : 9; H[k] = B[k] = rawHeight(x, z, E[k], R[k]); } };
const look = (A, x, z) => { let u = (x + SIZE / 2) / D, v = (z + SIZE / 2) / D; u = Math.min(N - 1.001, Math.max(0, u)); v = Math.min(N - 1.001, Math.max(0, v)); const i = u | 0, j = v | 0, f = u - i, g = v - j, k = j * N + i; return (A[k] * (1 - f) + A[k + 1] * f) * (1 - g) + (A[k + N] * (1 - f) + A[k + N + 1] * f) * g; };
export const height = (x, z) => look(H, x, z), edge = (x, z) => look(E, x, z), road = (x, z) => look(R, x, z), bed = (x, z) => look(B, x, z), groundY = (x, z) => land.home && look(E, x, z) < .25 ? DECK : Math.max(look(H, x, z), -.24); // edge: below 0 you can stand there
export const field = { N, H, E, R };
// things you can't walk through
export const solids = []; // things you can't walk through: [x, z, radius]
const NEAR_GATE = [[-7.6, -58.2, 1.05], [9.2, -48.6, .95], [-10.6, -44.4, 1.2], [4.2, -62.8, .9]], BYHAND = [...NEAR_GATE, [-19.5, 38, 1.05], [-9, 46.5, 1.1], [22, 31.5, 1.05], [12, 21.5, 1.15], [-21.5, 9.5, 1.05], [-8.5, -1.5, 1.15], [-22, -2.5, 1], [19.5, -24, 1.1], [7.5, -14, 1.05], [48.5, 15, .95], [-49, -2, .95]];
export function lay(s) { // 0: the road made by hand
  s ||= 0; if (land.seed === s) return false; land.seed = s; land.home = s === HOME; seed = s ? s % 2147483000 + 7 : 9241; for (let i = 0; i < 9; i++) rnd(); wob = s ? rnd() * 40 : 0; GLADES = HAND; PATHS = WAYS; solids.length = 0;
  if (land.home) { GLADES = DECKS; PATHS = WALKS; seed = 77; solve(); return true; }
  if (s) { const A = (i, d, a) => [GLADES[i].x + Math.sin(a) * d, GLADES[i].z - Math.cos(a) * d], M = Object.keys(NAMES), ok = L => L.every((p, i) => Math.abs(p.x) < 62 && p.z < 70 && (i === 7 || p.z > -34) && L.every((q, j) => j <= i || Math.hypot(p.x - q.x, p.z - q.z) > p.r + q.r + (PATHS.some(w => w.includes(i) && w.includes(j)) ? 3.5 : 10)));
    for (let t = 0; t < 4000; t++) { const side = rnd() < .5 ? 1 : -1, G = [{ x: (rnd() - .5) * 44, z: 62 + rnd() * 4, r: 8.5 }]; GLADES = G; const go = (i, r, lo, hi, a) => { const d = G[i].r + r + lo + rnd() * hi, [x, z] = A(i, d, a); G.push({ x, z, r }); };
      go(0, 11 + rnd() * 2, 4, 5, (rnd() - .5) * 2.2); go(1, 12 + rnd() * 2, 5, 6, side * (.5 + rnd() * 1.0)); go(2, 8.5 + rnd() * 2, 5, 7, side * (1.0 + rnd() * .9)); go(2, 13 + rnd() * 2, 5, 6, -side * (.5 + rnd() * 1.0)); go(4, 8.5 + rnd() * 2, 5, 7, -side * (.9 + rnd() * .9)); go(4, 12.5 + rnd() * 2, 5, 6, side * (.5 + rnd() * 1.0)); G.push({ ...HAND[7] });
      const g = Math.hypot(G[6].x - GATE[0], G[6].z - GATE[1]) - G[6].r - 17; if (g > 4 && g < 20 && ok(G)) { G[0].name = 'The Landing'; G.forEach((q, i) => { if (i && i < 7) { q.mark = M.splice(Math.floor(rnd() * M.length), 1)[0]; q.name = NAMES[q.mark][Math.floor(rnd() * 3)]; } }); break; } GLADES = HAND; } }
  seed = s ? s % 2147483000 + 7 : 11; if (!s) wob = 0; solve(); solids.push(...(s ? NEAR_GATE : BYHAND).map(q => [...q]));
  if (s && GLADES !== HAND) GLADES.forEach((G, i) => { if (i && i < 7) for (let k = 0, n = G.r > 11 ? 3 : 1, t = 0; k < n && t < 30; t++) { const a = rnd() * 6.28, q = [G.x + Math.cos(a) * G.r * .62, G.z + Math.sin(a) * G.r * .62, .95 + rnd() * .2]; if (road(q[0], q[1]) > 2.6 && edge(q[0], q[1]) < -1.8 && solids.every(o => Math.hypot(o[0] - q[0], o[1] - q[1]) > 6)) { solids.push(q); k++; } } });
  GLADES.forEach(G => { if (!G.mark) return; const w = { stair: 2.5, stalls: 2.6, bell: 2.0, skull: 2.1, statue: 1.7, lanterntree: 1.2 }[G.mark]; let b = null, v = -1e9; for (let i = 0; i < 60; i++) { const a = -1.57 + (i / 59 - .5) * 3.4, r = G.r * (.45 + .4 * ((i * 7) % 10) / 10), x = G.x + Math.cos(a) * r, z = G.z + Math.sin(a) * r, q = Math.min(3, road(x, z) - w - 1.7) * 3 + Math.min(1.6, -edge(x, z) - w * .5) * 2 - Math.abs(a + 1.57) - (solids.some(o => Math.hypot(o[0] - x, o[1] - z) < w + 2.4) ? 9 : 0); if (q > v) { v = q; b = [x, z, w]; } } G.at = b; b.mark = G.mark; solids.push(b); });
  return true;
}
export function inside(o, r, soft) { // push back onto dry ground, and out of stumps and stones
  const s = edge(o.x, o.z) + r * .6 - (soft ? 1 : 0); let hit = false; if (s > 0) { const e = .6; let gx = edge(o.x + e, o.z) - edge(o.x - e, o.z), gz = edge(o.x, o.z + e) - edge(o.x, o.z - e); const l = Math.hypot(gx, gz) || 1; o.x -= gx / l * s; o.z -= gz / l * s; hit = true; }
  if (!soft) for (const q of solids) { const dx = o.x - q[0], dz = o.z - q[1]; if (dx > 3 || dx < -3 || dz > 3 || dz < -3) continue; const d = Math.hypot(dx, dz) || 1, m = q[2] + r; if (d < m) { o.x = q[0] + dx / d * m; o.z = q[1] + dz / d * m; } } return hit;
}
export const gladeAt = (x, z) => { let b = -1, s = 3; GLADES.forEach((G, i) => { const d = Math.hypot(x - G.x, z - G.z) - G.r; if (d < s) { s = d; b = i; } }); return b; };
lay(0);
