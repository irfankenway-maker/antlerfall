// The lie of the land: glades joined by old causeways, from the landing in the south to the Herald's gate in the north.
export const SIZE = 170, GATE = [0, -52];
export const GLADES = [
  { x: 0, z: 64, r: 8.5, name: 'The Landing' }, { x: -15, z: 42, r: 12, name: 'Lantern Shallows' }, { x: 17, z: 27, r: 13, name: 'The Bent Wood' }, { x: 45, z: 11, r: 9.5, name: 'Widow\'s Islet' },
  { x: -15, z: 5, r: 14, name: 'The Sunken Market' }, { x: -46, z: -6, r: 9.5, name: 'The Hollow Stair' }, { x: 13, z: -19, r: 13.5, name: 'Root Court' }, { x: GATE[0], z: GATE[1], r: 17, name: 'The Herald\'s Gate' },
];
export const PATHS = [[0, 1], [1, 2], [2, 3], [2, 4], [4, 5], [4, 6], [6, 7]];
let seed = 11; export const rnd = () => (seed = seed * 16807 % 2147483647) / 2147483647;
const lat = new Float32Array(4096).map(() => rnd() * 2 - 1);
export const n2 = (x, y) => { const i = Math.floor(x), j = Math.floor(y); let f = x - i, g = y - j; f = f * f * (3 - 2 * f); g = g * g * (3 - 2 * g); const A = (p, q) => lat[((q & 63) << 6) + (p & 63)]; return (A(i, j) * (1 - f) + A(i + 1, j) * f) * (1 - g) + (A(i, j + 1) * (1 - f) + A(i + 1, j + 1) * f) * g; };
export const ss = (a, b, x) => { x = Math.min(1, Math.max(0, (x - a) / (b - a))); return x * x * (3 - 2 * x); };
const onPath = (x, z) => { // distance to the nearest causeway, which bends a little on its way
  let b = 99; for (const [i, j] of PATHS) { const A = GLADES[i], B = GLADES[j], dx = B.x - A.x, dz = B.z - A.z, L = dx * dx + dz * dz, t = Math.min(1, Math.max(0, ((x - A.x) * dx + (z - A.z) * dz) / L)), l = Math.sqrt(L), k = Math.sin(t * Math.PI) * 2.6 * ((i + j) % 2 ? 1 : -1); b = Math.min(b, Math.hypot(x - A.x - dx * t + dz / l * k, z - A.z - dz * t - dx / l * k)); } return b; };
const rawEdge = (x, z) => { let g = 99; for (const G of GLADES) g = Math.min(g, Math.hypot(x - G.x, z - G.z) - G.r); g += n2(x * .22 + 5, z * .22) * 1.5 * (Math.hypot(x - GATE[0], z - GATE[1]) < 22 ? .25 : 1); const p = onPath(x, z) - 3 - .5 * n2(x * .4, z * .4 + 9), k = 2.2, h = Math.max(0, k - Math.abs(g - p)) / k; return Math.min(g, p) - h * h * k * .25; };
const rawHeight = (x, z, s, p) => {
  let h = .06 + n2(x * .16 + 9, z * .16 + 4) * .42 + n2(x * .5, z * .5 + 30) * .1 + n2(x * 1.6 + 7, z * 1.6) * .025; h -= .34 * ss(.08, .42, n2(x * .075 + 21, z * .075 + 3)); h = Math.max(h, -.34 - .1 * n2(x * .4, z * .4)); const road = ss(3.2, 1.6, p); h += (Math.max(h, .07 + .03 * n2(x * .9, z * .9)) - h) * road;
  const o = ss(.7, 6.5, s), n = n2(x * .055 + 3, z * .055 + 8) + (z < -66 ? .7 : 0), out = -1.15 + n2(x * .15, z * .15) * .4 + (2.05 + n2(x * .2, z * .2) * .7) * ss(-.12, .22, n); return h * (1 - o) + out * o; };
const N = 341, D = SIZE / (N - 1), H = new Float32Array(N * N), E = new Float32Array(N * N), R = new Float32Array(N * N);
for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) { const x = i * D - SIZE / 2, z = j * D - SIZE / 2, k = j * N + i; E[k] = rawEdge(x, z); R[k] = E[k] < 6 ? onPath(x, z) : 9; H[k] = rawHeight(x, z, E[k], R[k]); }
const look = (A, x, z) => { let u = (x + SIZE / 2) / D, v = (z + SIZE / 2) / D; u = Math.min(N - 1.001, Math.max(0, u)); v = Math.min(N - 1.001, Math.max(0, v)); const i = u | 0, j = v | 0, f = u - i, g = v - j, k = j * N + i; return (A[k] * (1 - f) + A[k + 1] * f) * (1 - g) + (A[k + N] * (1 - f) + A[k + N + 1] * f) * g; };
export const height = (x, z) => look(H, x, z), edge = (x, z) => look(E, x, z), road = (x, z) => look(R, x, z), groundY = (x, z) => Math.max(look(H, x, z), -.24); // edge: below 0 you can stand there
export const field = { N, H, E, R };
// things you can't walk through
export const solids = [[-7.6, -58.2, 1.05], [9.2, -48.6, .95], [-10.6, -44.4, 1.2], [4.2, -62.8, .9], [-19.5, 38, 1.05], [-9, 46.5, 1.1], [22, 31.5, 1.05], [12, 21.5, 1.15], [-21.5, 9.5, 1.05], [-8.5, -1.5, 1.15], [-22, -2.5, 1], [19.5, -24, 1.1], [7.5, -14, 1.05], [48.5, 15, .95], [-49, -2, .95]];
export function inside(o, r, soft) { // push back onto dry ground, and out of stumps and stones
  const s = edge(o.x, o.z) + r * .6 - (soft ? 1 : 0); let hit = false; if (s > 0) { const e = .6; let gx = edge(o.x + e, o.z) - edge(o.x - e, o.z), gz = edge(o.x, o.z + e) - edge(o.x, o.z - e); const l = Math.hypot(gx, gz) || 1; o.x -= gx / l * s; o.z -= gz / l * s; hit = true; }
  if (!soft) for (const q of solids) { const dx = o.x - q[0], dz = o.z - q[1]; if (dx > 3 || dx < -3 || dz > 3 || dz < -3) continue; const d = Math.hypot(dx, dz) || 1, m = q[2] + r; if (d < m) { o.x = q[0] + dx / d * m; o.z = q[1] + dz / d * m; } } return hit;
}
export const gladeAt = (x, z) => { let b = -1, s = 3; GLADES.forEach((G, i) => { const d = Math.hypot(x - G.x, z - G.z) - G.r; if (d < s) { s = d; b = i; } }); return b; };
