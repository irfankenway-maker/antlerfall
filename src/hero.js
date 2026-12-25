import * as THREE from 'three';
import { Rig } from './rig.js';
import { material, U } from './shade.js';
import { groundY, height } from './land.js';
// Wystan: poses are written as targets for hands, feet and blades, then blended. Cloak is a small cloth simulation.
const V = THREE.Vector3, Qt = THREE.Quaternion, S = Math.sin, C = Math.cos, TAU = Math.PI * 2, sm = (x, y, k) => { k = Math.min(1, Math.max(0, (k - x) / (y - x))); return k * k * (3 - 2 * k); };
const KEYS = { hip: 3, rh: 3, rs: 3, rc: 3, rn: 3, hL: 3, hR: 3, bL: 3, bR: 3, eL: 3, eR: 3, fL: 4, fR: 4 }, LEN = Object.values(KEYS).reduce((a, b) => a + b, 0), OFF = {}; { let o = 0; for (const k in KEYS) { OFF[k] = o; o += KEYS[k]; } }
// hands are measured from the chest: x left, y up, z forward. b = where the blade points, e = where its edge faces, f = feet (x, y, z, tip)
const REST = { hip: [0, -.09, 0], rh: [.06, .25, 0], rs: [.1, 0, 0], rc: [.1, -.1, 0], rn: [-.12, -.12, 0], hL: [.36, -.34, .24], hR: [-.34, -.36, .2], bL: [.35, -.25, .95], bR: [-.5, -.35, .75], eL: [0, -1, 0], eR: [0, -1, 0], fL: [.17, 0, .2, 0], fR: [-.17, 0, -.2, 0] };
const P = (o = {}, base = REST) => { const r = new Float32Array(LEN); for (const k in KEYS) { const s = o[k] || base[k]; for (let i = 0; i < KEYS[k]; i++) r[OFF[k] + i] = s[i] ?? 0; } return r; };
const lerp = (o, a, b, k) => { for (let i = 0; i < LEN; i++) o[i] = a[i] + (b[i] - a[i]) * k; return o; };
const T = new Float32Array(LEN), T2 = new Float32Array(LEN);
const keyed = (keys) => p => { let i = 0; while (i < keys.length - 2 && p > keys[i + 1][0]) i++; const [t0, a] = keys[i], [t1, b, ez] = keys[i + 1]; let k = Math.min(1, Math.max(0, (p - t0) / (t1 - t0))); k = ez === 'in' ? k * k * k : ez === 'out' ? 1 - (1 - k) ** 3 : k * k * (3 - 2 * k); return lerp(T, a, b, k); };
const F = REST;
const A1a = P({ hip: [0, -.13, -.04], rh: [.05, -.5, 0], rs: [.05, -.35, 0], rc: [.05, -.6, -.1], rn: [0, 1.0, 0], hR: [-.42, .12, -.18], bR: [-.7, .5, -.6], eR: [-.6, -.3, .6], hL: [.3, -.2, .3], fL: [.16, 0, .3, 0], fR: [-.2, 0, -.28, .3] });
const A1b = P({ hip: [0, -.2, .14], rh: [.15, .5, 0], rs: [.15, .4, 0], rc: [.1, .65, .1], rn: [-.1, -1.0, 0], hR: [.18, -.16, .46], bR: [.95, -.15, .35], eR: [.4, 0, -.9], hL: [.42, -.1, -.12], bL: [.6, .2, -.7], eL: [.7, 0, .6], fL: [.18, 0, .46, 0], fR: [-.2, 0, -.34, .7] });
const A2a = P({ hip: [0, -.16, .08], rh: [.1, .6, 0], rs: [.1, .45, 0], rc: [.05, .6, .1], rn: [0, -1.0, 0], hL: [.42, .1, -.2], bL: [.7, .45, -.65], eL: [.6, -.3, .6], hR: [-.12, -.2, .4], bR: [.6, .1, .8], fL: [.2, 0, .2, 0], fR: [-.2, 0, .1, 0] });
const A2b = P({ hip: [0, -.2, .18], rh: [.15, -.5, 0], rs: [.15, -.4, 0], rc: [.1, -.65, -.1], rn: [-.1, 1.0, 0], hL: [-.18, -.16, .46], bL: [-.95, -.15, .35], eL: [-.4, 0, -.9], hR: [-.44, -.1, -.1], bR: [-.6, .2, -.7], eR: [-.7, 0, .6], fL: [.2, 0, -.32, .7], fR: [-.18, 0, .48, 0] });
const A3a = P({ hip: [0, .16, 0], rh: [-.18, 0, 0], rs: [-.25, 0, 0], rc: [-.25, 0, 0], rn: [.3, 0, 0], hL: [.24, .52, .0], bL: [.35, .6, -.75], eL: [0, .8, .6], hR: [-.24, .52, .0], bR: [-.35, .6, -.75], eR: [0, .8, .6], fL: [.14, .3, .02, .7], fR: [-.14, .34, -.16, .9] });
const A3b = P({ hip: [0, -.42, .2], rh: [.35, 0, 0], rs: [.35, 0, 0], rc: [.3, 0, 0], rn: [-.6, 0, 0], hL: [.2, -.36, .42], bL: [-.25, -.35, .95], eL: [0, -1, -.3], hR: [-.2, -.36, .42], bR: [.25, -.35, .95], eR: [0, -1, -.3], fL: [.2, 0, .46, 0], fR: [-.24, 0, -.42, .9] });
const DA = P({ hip: [0, -.4, .1], rh: [.7, 0, 0], rs: [.2, 0, 0], rc: [.1, 0, 0], rn: [-.7, 0, 0], hL: [.42, -.1, -.3], bL: [.4, -.95, -.55], eL: [0, -1, 0], hR: [-.42, -.1, -.3], bR: [-.4, -.95, -.55], eR: [0, -1, 0], fL: [.12, .1, .5, .1], fR: [-.12, .22, -.75, 1.1] });
const SPa = P({ hip: [0, -.24, 0], rh: [.12, 0, 0], rc: [.1, 0, 0], hL: [.5, .02, .06], bL: [1, 0, -.15], eL: [0, 0, 1], hR: [-.5, .02, .06], bR: [-1, 0, -.15], eR: [0, 0, -1], fL: [.24, 0, .06, 0], fR: [-.2, .06, -.1, .5] });
const SNa = P({ hip: [0, .02, -.05], rh: [-.12, .3, 0], rc: [-.2, .2, 0], rn: [.1, -.4, 0], hL: [.26, .5, .12], bL: [0, -1, .1], eL: [0, 0, 1], hR: [-.4, -.2, -.1], fR: [-.2, 0, -.3, .5] });
const SNb = P({ hip: [0, -.5, .1], rh: [.5, .1, 0], rs: [.3, 0, 0], rc: [.2, .1, 0], rn: [-.7, -.2, 0], hL: [.16, -.42, .38], bL: [0, -1, .15], eL: [0, 0, 1], hR: [-.46, -.02, -.16], bR: [-.7, .3, -.6], fL: [.2, 0, .4, 0], fR: [-.2, .02, -.42, 1.2] });
const BLa = P({ hip: [0, -.3, 0], rh: [.3, 0, 0], rs: [.3, 0, 0], rc: [.35, 0, 0], rn: [.3, 0, 0], hL: [-.12, -.1, .4], bL: [-.8, .5, .1], hR: [.12, -.16, .36], bR: [.8, .5, .1], fL: [.18, 0, .14, 0], fR: [-.18, 0, -.14, 0] });
const BLb = P({ hip: [0, .0, 0], rh: [-.1, 0, 0], rs: [-.2, 0, 0], rc: [-.35, 0, 0], rn: [-.35, 0, 0], hL: [.5, .3, .02], bL: [.75, .65, 0], eL: [0, 0, 1], hR: [-.5, .3, .02], bR: [-.75, .65, 0], eR: [0, 0, 1], fL: [.25, 0, .12, 0], fR: [-.25, 0, -.12, 0] });
const HI = P({ hip: [0, -.16, -.12], rh: [-.2, .3, 0], rs: [-.15, .2, 0], rc: [-.1, .3, .1], rn: [.2, .2, 0], hL: [.35, -.1, .3], hR: [-.45, -.1, .1] });
const DEa = P({ hip: [0, -.5, 0], rh: [.1, 0, 0], rs: [.2, 0, 0], rc: [.3, 0, 0], rn: [.5, 0, 0], hL: [.3, -.5, .1], bL: [.3, -.8, .5], hR: [-.3, -.5, .1], bR: [-.3, -.8, .5], fL: [.16, 0, .15, 0], fR: [-.16, .0, -.4, 1.4] });
const DEb = P({ hip: [0, -.78, .3], rh: [1.35, 0, .15], rs: [.1, 0, 0], rc: [.05, .1, 0], rn: [-.1, .5, 0], hL: [.5, -.05, .25], bL: [.8, .1, .6], hR: [-.45, .1, .3], bR: [-.8, .1, .6], fL: [.16, .08, -.55, 1.5], fR: [-.16, .06, -.66, 1.5] });
const LY = P({ hip: [0, -.86, .1], rh: [1.5, 0, .04], rs: [.04, 0, 0], rc: [.02, .06, 0], rn: [-.06, .95, 0], hL: [.4, .16, .03], bL: [.55, .8, .02], eL: [0, 0, 1], hR: [-.46, -.22, .05], bR: [-.95, .1, .02], eR: [0, 0, -1], fL: [.2, -.04, -.78, 1.5], fR: [-.17, -.04, -.84, 1.5] });
const LYb = P({ rn: [-.4, .7, 0], rc: [-.08, .1, 0], hL: [.36, .1, .1], hR: [-.42, -.1, .1] }, { ...Object.fromEntries(Object.keys(KEYS).map(k => [k, [...LY.subarray(OFF[k], OFF[k] + KEYS[k])]])) });
const PU = P({ hip: [0, -.66, .12], rh: [1.12, 0, .03], rs: [.1, 0, 0], rc: [.0, .06, 0], rn: [-.5, .35, 0], hL: [.3, -.04, .4], bL: [.6, .6, .1], hR: [-.32, -.06, .4], bR: [-.7, .5, .1], fL: [.18, -.02, -.5, 1.4], fR: [-.16, -.02, -.62, 1.5] });
const past = (a, b, k) => { const r = new Float32Array(LEN); for (let i = 0; i < LEN; i++) r[i] = b[i] + (b[i] - a[i]) * k; return r; }, A1o = past(A1a, A1b, .1), A2o = past(A2a, A2b, .1), A3o = past(A3a, A3b, .05);
export const CLIP = { // the blades touch exactly when the blow counts, hold, overshoot, settle
  a1: { d: .34, f: keyed([[0, P(F)], [.27, A1a, 'out'], [.425, A1b, 'in'], [.5, A1b], [.68, A1o, 'out'], [1, A1b]]) }, a2: { d: .32, f: keyed([[0, A1b], [.27, A2a, 'out'], [.425, A2b, 'in'], [.5, A2b], [.68, A2o, 'out'], [1, A2b]]) }, a3: { d: .52, f: keyed([[0, A2b], [.26, A3a, 'out'], [.42, A3a], [.518, A3b, 'in'], [.6, A3b], [.74, A3o, 'out'], [1, A3b]]) },
  dash: { d: .24, f: keyed([[0, DA], [1, DA]]) }, spin: { d: .8, f: keyed([[0, SPa], [1, SPa]]) }, snare: { d: .5, f: keyed([[0, P(F)], [.36, SNa, 'out'], [.56, SNb, 'in'], [1, SNb]]) }, bloom: { d: .62, f: keyed([[0, P(F)], [.36, BLa, 'out'], [.54, BLb, 'in'], [1, BLb]]) },
  swing: { d: .95, f: keyed([[0, P(F)], [.2, SPa, 'out'], [.82, SPa], [1, P(F)]]) }, slam: { d: 1.15, f: keyed([[0, P(F)], [.36, A3a, 'out'], [.44, A3a], [.56, A3b, 'in'], [.8, A3b], [1, P(F)]]) }, leap: { d: .95, f: keyed([[0, A3a], [.6, A3a], [.74, A3b, 'in'], [1, A3b]]) }, kneel: { d: 1, f: keyed([[0, P(F)], [.45, DEa, 'in'], [.6, DEa], [1, P(F)]]) },
  wake: { d: 4, f: keyed([[0, LY], [.04, LYb], [.3, PU], [.4, PU], [.62, DEa], [.74, DEa], [1, P(F)]]) }, hit: { d: .3, f: keyed([[0, HI], [1, P(F)]]) }, dead: { d: 1.3, f: keyed([[0, HI], [.4, DEa], [.55, DEa], [.9, DEb, 'in'], [1, DEb]]) },
};
function idle(t, base = ID) { const s = S(t * 2.2); lerp(T, base, base, 0); T[OFF.hip + 1] += .012 * s; T[OFF.rc] += .025 * s; T[OFF.hL + 1] += .012 * s; T[OFF.hR + 1] += .014 * S(t * 2.2 + .5); T[OFF.rn + 1] += .12 * S(t * .7); return T; }
const ID = P(F);
const RU = P({ hip: [0, -.1, .05], rh: [.3, 0, 0], rs: [.08, 0, 0], rc: [.06, 0, 0], rn: [-.34, 0, 0], hL: [.4, -.24, -.08], bL: [.5, -.12, -.9], eL: [0, -1, 0], hR: [-.4, -.24, -.08], bR: [-.5, -.12, -.9], eR: [0, -1, 0] });
function run(ph, v, dir, base = RU) { // feet travel along the real direction of movement, also sideways
  lerp(T, base, base, 0); const s = S(ph * TAU), st = .56 * v; const foot = p => { p = ((p % 1) + 1) % 1; const du = .38; if (p < du) return [0, st * (1 - 2 * p / du), .05]; const w = (p - du) / (1 - du), e = w * w * (3 - 2 * w); return [.32 * S(w * Math.PI) * (1.15 - w * .5) * v, st * (-1 + 2 * e), 1.25 * S(w * Math.PI) * (1 - w)]; };
  const dx = S(dir), dz = C(dir), L = foot(ph), R = foot(ph + .5); T.set([.1 + L[1] * dx, L[0], .04 + L[1] * dz, L[2]], OFF.fL); T.set([-.1 + R[1] * dx, R[0], .04 + R[1] * dz, R[2]], OFF.fR);
  T[OFF.hip + 1] += .045 * C(ph * TAU * 2 + .4) * v; T[OFF.rh + 1] += -.16 * s * dz * v; T[OFF.rc + 1] += .3 * s * v; T[OFF.rn + 1] -= .14 * s * v; T[OFF.rh] = .3 * dz * v; T[OFF.rh + 2] = -.22 * dx * v; T[OFF.hL + 2] += -.16 * s * v; T[OFF.hR + 2] += .16 * s * v; T[OFF.hL + 1] += .05 * s; T[OFF.hR + 1] -= .05 * s; return T;
}
export const clips = { P, keyed };
export class Body { // a skeleton, its poses and its feet on the ground
  constructor(scene, model, { ghost = false, rim = 3, idle: i = ID, run: r = RU, clips: c = CLIP, scale = 1.08 } = {}) {
    this.rig = new Rig(model.bones); this.data = new Float32Array(this.rig.n * 12); this.tex = new THREE.DataTexture(this.data, this.rig.n * 3, 1, THREE.RGBAFormat, THREE.FloatType); this.ghost = ghost;
    this.idle_ = i; this.run_ = r; this.clips = c; this.mat = material('bones', { detail: .55, dscale: 1.7, rim, ghost }); this.mat.uniforms.uBones.value = this.tex; this.mesh = new THREE.Mesh(model.geo, this.mat); this.mesh.frustumCulled = false; this.mesh.userData.cast = !ghost; if (ghost) this.mesh.renderOrder = 5; this.root = new THREE.Group(); this.root.scale.setScalar(scale); this.root.add(this.mesh); scene.add(this.root);
    this.cur = Float32Array.from(i); this.from = Float32Array.from(i); this.blend = 1; this.yaw = 0; this.ph = 0; this.tip = [new V(), new V()]; this.base = [new V(), new V()]; this.clip = null; this.ct = 0; this.sp = 0; this.bl = [];
  }
  play(name, dur, rate) { this.from.set(this.cur); this.blend = 0; this.br = rate || 16; this.clip = name; this.ct = 0; this.cd = dur || this.clips[name]?.d; }
  stop() { if (this.clip) { this.from.set(this.cur); this.blend = 0; this.br = 9; this.clip = null; } }
  set(pos, yaw) { this.root.position.copy(pos); this.root.rotation.y = yaw; this.yaw = yaw; }
  update(dt, t, speed, dir, spinYaw = 0) { // speed 0..1
    this.sp += (speed - this.sp) * Math.min(1, dt * 14); this.ph += dt * 2.15 * (.55 + .45 * this.sp) * (this.sp > .05 ? 1 : 0); this.dir ??= 0; let dd = ((dir - this.dir + Math.PI * 3) % TAU) - Math.PI; this.dir += dd * Math.min(1, dt * 12);
    let p; if (this.clip) { this.ct += dt; p = this.clips[this.clip].f(Math.min(1, this.ct / this.cd)); if (this.sp > .1 && (this.clip === 'spin' || this.clip === 'ram')) { T2.set(p); const r = run(this.ph, this.sp, this.dir - spinYaw); T2.set(r.subarray(OFF.fL), OFF.fL); p = T2; } if (this.clip !== 'dead' && this.ct > this.cd) this.stop(); }
    if (!this.clip) { T2.set(idle(t, this.idle_)); p = this.sp > .02 ? lerp(T, T2, run(this.ph, this.sp, this.dir, this.run_), Math.min(1, this.sp * 1.4)) : T2; }
    this.blend = Math.min(1, this.blend + dt * (this.br || 10)); const k = this.blend * this.blend * (3 - 2 * this.blend); lerp(this.cur, this.from, p, k); if (this.blend < 1 && !this.clip) { /* keep easing out of the last action */ }
    this.apply(spinYaw);
  }
  apply(spinYaw) {
    const c = this.cur, g = (k, i) => c[OFF[k] + i], R = this.rig, y0 = this.root.position.y; this.mesh.updateMatrix;
    R.fk([g('hip', 0), g('hip', 1), g('hip', 2)], { hips: [g('rh', 0), g('rh', 1), g('rh', 2)], spine: [g('rs', 0), g('rs', 1), g('rs', 2)], chest: [g('rc', 0), g('rc', 1), g('rc', 2)], neck: [g('rn', 0) * .5, g('rn', 1) * .5, 0], head: [g('rn', 0) * .5, g('rn', 1) * .5, g('rn', 2)] });
    const ci = R.i.chest, cq = R.Q[ci], cp = R.P[ci], v = new V(), pole = new V(), q = new Qt(), m = new THREE.Matrix4(), X = new V(), Y = new V(), Z = new V();
    ['L', 'R'].forEach((s, i) => { const x = i ? -1 : 1; v.set(g('h' + s, 0), g('h' + s, 1) + .16, g('h' + s, 2)).applyQuaternion(cq).add(cp); pole.set(x * .75, -.55, -.55).applyQuaternion(cq); R.ik('ua' + s, 'fa' + s, 'ha' + s, v, pole);
      Y.set(g('b' + s, 0), g('b' + s, 1), g('b' + s, 2)).normalize().applyQuaternion(cq); Z.set(g('e' + s, 0), g('e' + s, 1), g('e' + s, 2)).applyQuaternion(cq); Z.addScaledVector(Y, -Z.dot(Y)); if (Z.lengthSq() < .01) Z.set(0, 0, 1).addScaledVector(Y, -Y.z); Z.normalize(); X.crossVectors(Y, Z); m.makeBasis(X, Y, Z); const h = R.P[R.i['ha' + s]], fd = v.copy(h).sub(R.P[R.i['fa' + s]]).normalize(); m.setPosition(h.x + fd.x * .05, h.y + fd.y * .05, h.z + fd.z * .05); this.bl[i].matrix.copy(m); this.bl[i].matrixWorldNeedsUpdate = true; });
    const wy = this.root.position; const cs = C(this.yaw), sn = S(this.yaw); // feet stand on the real ground
    ['L', 'R'].forEach((s, i) => { const fx = g('f' + s, 0), fz = g('f' + s, 2), gx = wy.x + fx * cs + fz * sn, gz = wy.z - fx * sn + fz * cs, gy = this.clip === 'dead' ? 0 : Math.max(-.2, Math.min(.2, groundY(gx, gz) - y0)); v.set(fx, .1 + g('f' + s, 1) + gy + .05 * Math.min(1, Math.max(0, g('f' + s, 3))), fz - .03); pole.set((i ? -1 : 1) * .15, .1, 1); R.ik('th' + s, 'sn' + s, 'ft' + s, v, pole); R.Q[R.i['ft' + s]].setFromEuler(new THREE.Euler(g('f' + s, 3), (i ? -1 : 1) * .15, 0)); });
    R.write(this.data); this.tex.needsUpdate = true; this.root.updateMatrixWorld(true); this.bl.forEach((b, i) => { this.tip[i].set(0, .95, .19).applyMatrix4(b.matrixWorld); this.base[i].set(0, .25, .02).applyMatrix4(b.matrixWorld); });
  }
}
// where a great beast stands over the one who leads, they show through it as a glowing shape. Drawn after the beasts and before the body itself
export function through(B) {
  const P = {}, mk = m => { const o = new THREE.Mesh(m.geometry, P[m.material.uuid] ||= new THREE.ShaderMaterial({ uniforms: m.material.uniforms, defines: m.material.defines, vertexShader: m.material.vertexShader, fragmentShader: `void main(){ gl_FragColor=vec4(${B.who === 'maud' ? '1.7,1.05,.32' : '.7,1.75,1.75'},.55); }`, depthFunc: THREE.GreaterDepth, depthWrite: false, blending: THREE.CustomBlending, blendSrc: THREE.SrcAlphaFactor, blendDst: THREE.OneMinusSrcAlphaFactor, blendSrcAlpha: THREE.ZeroFactor, blendDstAlpha: THREE.OneFactor })); o.frustumCulled = false; o.renderOrder = .4; o.visible = false; o.userData.cast = false; m.parent.add(o); m.renderOrder = .5; return [m, o]; };
  B.thru = [B.mesh, ...B.parts].map(mk); for (const m of [B.cloak, B.bell, B.links, ...B.bl]) if (m?.isMesh) m.renderOrder = .5; B.see = on => { for (const [m, o] of B.thru) { o.visible = on; o.geometry = m.geometry; } };
}
export class HeroBody extends Body {
  constructor(scene, pack, ghost = false) {
    super(scene, pack.hero, { ghost }); this.mat.uniforms.uEdge.value.setRGB(.36, .46, .46); this.bm = material('plain', { detail: .3, dscale: 1.4, rim: 1.2, ghost });
    this.who = 'wystan'; this.edge = [.36, .46, .46]; this.bright = 1.5; this.bell = { visible: true }; this.bp = new V(); this.pack = pack; this.parts = ['hood0', 'coat0'].map(n => new THREE.Mesh(pack[n].geo, this.mat)); this.bm.uniforms.uEdge.value.setRGB(1.5, .5, .42); this.root.add(...this.parts); this.bl = ['L', 'R'].map(() => { const b = new THREE.Mesh(pack.blade0.geo, this.bm); b.matrixAutoUpdate = false; b.scale.setScalar(1); this.root.add(b); return b; }); for (const o of [...this.parts, ...this.bl]) { o.frustumCulled = false; o.userData.cast = !ghost; if (ghost) o.renderOrder = 5; }
    if (!ghost) this.makeCloak(scene);
  }
  show(on) { this.root.visible = this.bell.visible = on; if (this.cloak) this.cloak.visible = on; }
  chain(dt) { if (dt > 0) this.cloth(dt); } // as a companion he has no bell, only a cloak
  wear(g) { const k = g.blades?.rar || 0; this.look = [g.hood?.rar || 0, g.coat?.rar || 0, k]; this.same(this); const c = [[1.5, .5, .42], [.5, 1.7, 1.5], [2.4, 1.5, .4], [3.2, .35, .5]][k], q = g.coat?.rar || 0; this.bm.uniforms.uEdge.value.setRGB(...c); this.cmat?.uniforms.uTint.value.setRGB(...[[1, 1, 1], [.42, 1.5, 1.35], [1.55, 1.75, .6], [1.45, .45, .5]][q]); }
  same(o) { const [h, c, b] = o.look || [0, 0, 0], P = this.pack; this.parts[0].geometry = P['hood' + h].geo; this.parts[1].geometry = P['coat' + c].geo; for (const m of this.bl) m.geometry = P['blade' + b].geo; } // what he wears is what you see
  makeCloak(scene) {
    const W = this.cw = 11, H = this.ch = 12, n = W * H; this.cp = Array.from({ length: n }, () => new V()); this.co = Array.from({ length: n }, () => new V()); const g = this.cg = new THREE.BufferGeometry(), idx = [], uv = [], col = new Float32Array(n * 4), ax = new Float32Array(n * 4); for (let j = 0; j < H; j++) for (let i = 0; i < W; i++) { uv.push(i / (W - 1), j / (H - 1)); const s = j / (H - 1), f = .82 + .18 * C(i * 2.1); col.set([.42 * f + .06 * s, .085 * f, .06 * f, 1 - .25 * (i % 2)], (j * W + i) * 4); ax.set([0, .12, 0, 0], (j * W + i) * 4); if (i < W - 1 && j < H - 1) { const a = j * W + i; idx.push(a, a + W, a + 1, a + 1, a + W, a + W + 1); } }
    g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(n * 3), 3)); g.setAttribute('normal', new THREE.BufferAttribute(new Float32Array(n * 3), 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setAttribute('aCol', new THREE.BufferAttribute(col.map(v => Math.pow(v, .72)), 4)); g.setAttribute('aX', new THREE.BufferAttribute(ax, 4)); g.setIndex(idx);
    const m = material('plain', { detail: .5, dscale: 1.1, rim: 1.5, side: THREE.DoubleSide }); const tear = s => s.replace('void main(){', 'varying vec2 vU; void main(){ vU=uv;').replace(/^/, ''); m.vertexShader = tear(m.vertexShader); m.fragmentShader = m.fragmentShader.replace(/void main\(\)\{\s*#ifdef CUT[\s\S]*?#endif\s*vec3 n=normalize\(vN\);/, 'varying vec2 vU; void main(){ float tr=texture2D(uNoise,vec2(vU.x*.55,.2)).a*.42+texture2D(uNoise,vec2(vU.x*1.9,.6)).g*.2; if(vU.y>1.12-tr) discard; vec3 n=normalize(vN); if(!gl_FrontFacing) n=-n;').replace('texture2D(uNoise,uv*uDS)', 'texture2D(uNoise,vU*vec2(1.6,.7))');
    this.cloak = new THREE.Mesh(g, m); this.cloak.frustumCulled = false; this.cloak.userData.cast = true; scene.add(this.cloak); m.uniforms.uEdge.value.setRGB(.5, .22, .16); this.cmat = m; this.cinit = false;
  }
  cloth(dt, vel) {
    const { cw: W, ch: H, cp: p, co: o, rig: R } = this, L = 1.16, dy = L / (H - 1), mw = this.root.matrixWorld, ch = R.i.chest, v = new V(), t = U.uTime.value, anchor = i => { const u = i / (W - 1) * 2 - 1, an = u * 1.95; v.set(S(an) * .185, .185 - .035 * Math.abs(u) - (Math.abs(u) > .8 ? .03 : 0), -C(an) * .125 - .02).applyQuaternion(R.Q[ch]).add(R.P[ch]).applyMatrix4(mw); return v; };
    if (!this.cinit || p[0].distanceTo(anchor(0)) > 6) { const dn = R.P[R.i.hips].clone().sub(R.P[ch]).applyQuaternion(this.root.quaternion).normalize(); for (let j = 0; j < H; j++) for (let i = 0; i < W; i++) { anchor(i); const k = j * W + i; p[k].copy(v); p[k].addScaledVector(dn, j * dy); o[k].copy(p[k]); } this.cinit = true; }
    const steps = Math.min(3, Math.max(1, Math.ceil(dt * 60 - .2))), h = Math.min(dt, .05) / steps; const caps = [['hips', 'chest', .17], ['thL', 'snL', .115], ['thR', 'snR', .115], ['snL', 'ftL', .085], ['snR', 'ftR', .085], ['uaL', 'faL', .075], ['uaR', 'faR', .075]].map(([a, b, r]) => [R.P[R.i[a]].clone().applyMatrix4(mw), R.P[R.i[b]].clone().applyMatrix4(mw), r]); const g0 = this.root.position.y; const d = new V(), ab = new V();
    const bk = new V(0, .2, -1).applyQuaternion(R.Q[ch]).applyQuaternion(this.root.quaternion).multiplyScalar((this.lift || 0) * h * h);
    for (let s = 0; s < steps; s++) {
      const keep = h / (this.ch_ || h) * .965 ** (h * 60); this.ch_ = h; // the same cloak at every frame rate
      for (let k = W; k < p.length; k++) { const j = (k / W) | 0, i = k % W; v.copy(p[k]); const gust = S(t * 1.9 + i * .5 + p[k].x) * .8 + S(t * 4.3 + j * .6) * .5; p[k].x += (p[k].x - o[k].x) * keep + (gust * 1.3 + .7) * h * h * 1.5; p[k].y += (p[k].y - o[k].y) * keep - 11 * h * h; p[k].z += (p[k].z - o[k].z) * keep + gust * .9 * h * h; if (this.lift) p[k].add(bk); o[k].copy(v); }
      for (let i = 0; i < W; i++) { anchor(i); p[i].copy(v); o[i].copy(v); }
      for (let it = 0; it < 5; it++) {
        for (let j = 0; j < H; j++) for (let i = 0; i < W; i++) { const k = j * W + i; if (j) { const q = p[k - W]; d.copy(p[k]).sub(q); const l = d.length() || 1e-5, e = (l - dy) / l; if (j === 1) p[k].addScaledVector(d, -e); else { p[k].addScaledVector(d, -e * .5); q.addScaledVector(d, e * .5); } } if (i && j) { const q = p[k - 1], w = .062 + .034 * j / H * 1.2; d.copy(p[k]).sub(q); const l = d.length() || 1e-5; let e = (l - w) / l; if (l < w) e *= .25; p[k].addScaledVector(d, -e * .5); q.addScaledVector(d, e * .5); } }
        for (let k = W; k < p.length; k++) { const q = p[k]; for (const [a, b, r] of caps) { ab.copy(b).sub(a); const u = Math.min(1, Math.max(0, d.copy(q).sub(a).dot(ab) / ab.lengthSq())); d.copy(q).sub(a).addScaledVector(ab, -u); const l = d.length(), rr = r + .02; if (l < rr) q.addScaledVector(d, (rr - l) / (l + 1e-5)); } if (q.y < g0 + .04) { q.y = g0 + .04; o[k].x += (q.x - o[k].x) * .3; o[k].z += (q.z - o[k].z) * .3; } }
      }
    }
    const a = this.cg.attributes.position; for (let k = 0; k < p.length; k++) a.setXYZ(k, p[k].x, p[k].y, p[k].z); a.needsUpdate = true; this.cg.computeVertexNormals(); this.cg.attributes.normal.needsUpdate = true;
  }
}
