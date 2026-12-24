import * as THREE from 'three';
import { U, LIGHT, material, instanceMatrices, mats } from './shade.js';
// The flooded clearing: ground, water with live ripples, ruins, trees, reeds, lantern boats.
export const ARENA = 17, SIZE = 110;
let seed = 11; const rnd = () => (seed = seed * 16807 % 2147483647) / 2147483647;
const lat = new Float32Array(4096).map(() => rnd() * 2 - 1), n2 = (x, y) => { const i = Math.floor(x), j = Math.floor(y); let f = x - i, g = y - j; f = f * f * (3 - 2 * f); g = g * g * (3 - 2 * g); const A = (p, q) => lat[((q & 63) << 6) + (p & 63)]; return (A(i, j) * (1 - f) + A(i + 1, j) * f) * (1 - g) + (A(i, j + 1) * (1 - f) + A(i + 1, j + 1) * f) * g; };
const ss = (a, b, x) => { x = Math.min(1, Math.max(0, (x - a) / (b - a))); return x * x * (3 - 2 * x); };
export function height(x, z) {
  const r = Math.hypot(x, z), a = Math.atan2(z, x); let h = .06 + n2(x * .16 + 9, z * .16 + 4) * .42 + n2(x * .5, z * .5 + 30) * .1 + n2(x * 1.6 + 7, z * 1.6) * .025;
  h -= .3 * ss(.0, 1.1, 1 - Math.abs(z * .55 + x * .3 + 3.4 + 2.4 * n2(x * .12, 3)) * .32); h = Math.max(h, -.34 - .1 * n2(x * .4, z * .4));
  const back = ss(-.2, -.75, z / (r + .01)); h = h * (1 - ss(18, 24, r)) + ss(18, 24, r) * (back * (.75 + n2(x * .2, z * .2) * .7) - (1 - back) * (1.15 + n2(x * .15, z * .15) * .5)); return h + (1 - back) * -.0 + 0 * a;
}
export const groundY = (x, z) => Math.max(height(x, z), -.24);
export const solids = [[-7.6, -6.2, 1.05], [9.2, 3.4, .95], [-10.6, 7.6, 1.2], [4.2, -10.8, .9]]; // things you can't walk through
export class World {
  constructor(scene, props, renderer) {
    this.r = renderer; const g = new THREE.Group(); scene.add(g); this.group = g;
    // height map shared with water and ground marks
    const S = 256, hd = new Float32Array(S * S * 4); for (let j = 0; j < S; j++) for (let i = 0; i < S; i++) hd[(j * S + i) * 4] = height(((i + .5) / S - .5) * SIZE, ((j + .5) / S - .5) * SIZE);
    const hh = new Uint16Array(hd.length); for (let i = 0; i < hd.length; i++) hh[i] = THREE.DataUtils.toHalfFloat(hd[i]);
    const ht = new THREE.DataTexture(hh, S, S, THREE.RGBAFormat, THREE.HalfFloatType); ht.magFilter = ht.minFilter = THREE.LinearFilter; ht.needsUpdate = true; this.uH = { value: ht };
    const N = 190, geo = new THREE.PlaneGeometry(SIZE, SIZE, N, N).rotateX(-Math.PI / 2), p = geo.attributes.position; for (let i = 0; i < p.count; i++) { const f = v => Math.sign(v) * Math.pow(Math.abs(v) / (SIZE / 2), 1.45) * SIZE / 2, x = f(p.getX(i)), z = f(p.getZ(i)); p.setXYZ(i, x, height(x, z), z); } geo.computeVertexNormals();
    const gm = new THREE.ShaderMaterial({ uniforms: { ...U }, vertexShader: 'varying vec3 vP,vN; void main(){ vP=position; vN=normal; gl_Position=projectionMatrix*viewMatrix*vec4(position,1.); }', fragmentShader: `varying vec3 vP,vN; ${LIGHT} void main(){ vec3 n=normalize(vN); vec4 a=texture2D(uNoise,vP.xz*.055), b=texture2D(uNoise,vP.xz*.31), c=texture2D(uNoise,vP.xz*1.1+.3);
      float mo=smoothstep(.38,.62,a.r*.62+b.g*.38+clamp(vP.y,-.3,.5)*.5); float peb=smoothstep(.12,.34,b.b); vec3 mud=mix(vec3(.030,.024,.017),vec3(.062,.05,.036),b.r), moss=mix(vec3(.016,.026,.015),vec3(.058,.072,.030),b.g*.65+c.g*.4), st=mix(vec3(.05,.056,.056),vec3(.11,.118,.114),c.r);
      float road=smoothstep(.42,.6,texture2D(uNoise,vP.xz*.023+.21).r+.22*(b.r-.5))*smoothstep(-.3,.05,vP.y)*smoothstep(17.,11.,length(vP.xz)); vec3 al=mix(mud,moss,mo); al=mix(al,st*mix(.35,1.,peb),road*.85*(1.-mo*.6)); float wet=1.-smoothstep(-.02,.12,vP.y+(b.r-.5)*.12); al*=1.-.5*wet;
      n=normalize(n+vec3(b.r-.5+(c.r-.5)*.7,0.,b.a-.5+(c.a-.5)*.7)*mix(.55,.95,mo)); float gl=mix(.2,.55,wet)*mix(1.,.5,mo*(1.-wet)); float ao=mix(.62,1.,c.g*.5+b.g*.5)*mix(1.,mix(.4,1.,peb),road);
      vec3 k=light(vP,n,al*1.5,ao,gl,.12,shadowAt(vP,normalize(vN))); if(vP.y<0.) k*=exp(vP.y*3.2*vec3(1.5,.75,.8)); gl_FragColor=vec4(applyFog(k,vP),1.); }` });
    mats.push(gm); this.ground = new THREE.Mesh(geo, gm); this.ground.frustumCulled = false; g.add(this.ground);
    // ripples: a small wave simulation around the fight
    const R = 256, o = { type: THREE.HalfFloatType, format: THREE.RGBAFormat, depthBuffer: false, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter }; this.rip = [0, 1].map(() => new THREE.WebGLRenderTarget(R, R, o)); this.drops = Array.from({ length: 16 }, () => new THREE.Vector4(9, 9, 1, 0)); this.dn = 0;
    this.sim = new THREE.ShaderMaterial({ uniforms: { t: { value: null }, d: { value: this.drops } }, vertexShader: 'varying vec2 v; void main(){ v=position.xy*.5+.5; gl_Position=vec4(position.xy,0.,1.); }', fragmentShader: `varying vec2 v; uniform sampler2D t; uniform vec4 d[16]; void main(){ vec2 e=vec2(1./${R}.,0.); vec4 c=texture2D(t,v); float a=(texture2D(t,v+e).r+texture2D(t,v-e).r+texture2D(t,v+e.yx).r+texture2D(t,v-e.yx).r)*.5-c.g; a*=.972; for(int i=0;i<16;i++){ float l=length(v-d[i].xy)/d[i].z; if(l<1.) a+=d[i].w*(cos(l*3.1416)*.5+.5); } vec2 q=abs(v-.5); a*=1.-smoothstep(.44,.5,max(q.x,q.y)); gl_FragColor=vec4(clamp(a,-1.5,1.5),c.r,0.,1.); }`, depthTest: false, depthWrite: false });
    this.uR = { value: this.rip[0].texture };
    const wm = new THREE.ShaderMaterial({ uniforms: { ...U, uH: this.uH, uR: this.uR }, transparent: true, depthWrite: false, vertexShader: 'varying vec3 vP; void main(){ vP=(modelMatrix*vec4(position,1.)).xyz; gl_Position=projectionMatrix*viewMatrix*vec4(vP,1.); }', fragmentShader: `varying vec3 vP; uniform sampler2D uH,uR; ${LIGHT} void main(){ float h=texture2D(uH,vP.xz/${SIZE}.+.5).r; float d=-h; if(d<-.05) discard; vec2 q=vP.xz; float T=uTime;
      vec4 a=texture2D(uNoise,q*.11+vec2(T*.012,T*.009)), b=texture2D(uNoise,q*.27-vec2(T*.018,-T*.013)); vec2 w=(a.rg-.5)*.16+(b.ra-.5)*.13; vec2 u=q/40.+.5; float rp=0.; if(max(abs(q.x),abs(q.y))<20.){ vec2 e=vec2(1./${R}.,0.); float x1=texture2D(uR,u+e).r,x0=texture2D(uR,u-e).r,y1=texture2D(uR,u+e.yx).r,y0=texture2D(uR,u-e.yx).r; vec2 gr=vec2(x1-x0,y1-y0); w+=gr*1.15; rp=length(gr); }
      vec3 n=normalize(vec3(-w.x,1.,-w.y)), v=normalize(uEye-vP); float fr=.035+.965*pow(1.-max(dot(n,v),0.),4.2); vec3 r=reflect(-v,n);
      vec3 sky=mix(vec3(.05,.13,.15),vec3(.12,.27,.31),pow(clamp(r.y,0.,1.),.7)); float cloud=texture2D(uNoise,r.xz/max(r.y,.2)*.16+T*.002).r; sky*=.55+.55*smoothstep(.3,.8,cloud); float tr=texture2D(uNoise,vec2(atan(r.x,r.z)*1.4,.3)).a; sky*=mix(.35,1.,smoothstep(.15,.55,r.y-tr*.25));
      float sh=shadowAt(vP,vec3(0.,1.,0.)); vec3 c=sky*fr*2.1+vec3(.006,.028,.028)*(1.+sh); c+=uMoon*(pow(max(dot(r,uMoonDir),0.),320.)*1.6+pow(max(dot(r,uMoonDir),0.),30.)*.03)*sh;
      for(int i=0;i<${MAXLS()};i++){ vec3 l=uLP[i].xyz-vP; float L=length(l); if(L>uLP[i].w*1.6) continue; l/=L; float s=max(dot(r,l),0.); float at=1.-L/(uLP[i].w*1.6); c+=uLC[i]*(pow(s,130.)*.75+pow(s,14.)*.04+.012)*at*at; }
      float shore=smoothstep(.07,.0,d+(b.g-.5)*.07); c+=vec3(.10,.15,.14)*shore*(.35+.65*sh)*b.g; c+=vec3(.35,.5,.5)*smoothstep(.10,.5,rp)*(.25+.6*sh);
      float al=clamp(.30+fr*1.2+smoothstep(0.,1.1,d)*.62,0.,.97)*smoothstep(-.05,.02,d); gl_FragColor=vec4(applyFog(c,vP),al); }` });
    mats.push(wm); this.water = new THREE.Mesh(new THREE.PlaneGeometry(SIZE, SIZE).rotateX(-Math.PI / 2), wm); this.water.renderOrder = 1; g.add(this.water);
    // ruins and trees. High things stand at the back and sides, so nothing hides the fight.
    const M = (x, z, ry = 0, s = 1, dy = 0, rx = 0, rz = 0) => new THREE.Matrix4().compose(new THREE.Vector3(x, height(x, z) + dy, z), new THREE.Quaternion().setFromEuler(new THREE.Euler(rx, ry, rz)), typeof s === 'number' ? new THREE.Vector3(s, s, s) : new THREE.Vector3(...s));
    const put = (name, list, o = {}) => { const m = new THREE.Mesh(instanceMatrices(props[name].geo, list), this.pm ||= material('inst', { detail: .75, dscale: .42, rim: .9 })); m.frustumCulled = false; m.userData.cast = o.cast ?? true; g.add(m); };
    const T1 = [], T2 = []; for (const [x, z, s] of [[-11, -20, 1.1], [-20, -13.5, 1.2], [12.5, -20.5, 1], [21, -12, 1.15], [-24.5, -3, 1.05], [25.5, -2, 1.1], [-3.5, -28, 1.2], [6, -30, 1.3], [-17, -28, 1.4], [18, -29, 1.35], [-31, -16, 1.4], [32, -15, 1.4], [-29, 8, 1.1], [30, 9, 1.1], [-10, -37, 1.5], [12, -39, 1.6], [27, -26, 1.4], [-27, -27, 1.4]]) (T1.length <= T2.length ? T1 : T2).push(M(x, z, rnd() * 6.28, s, -.1, (rnd() - .5) * .12, (rnd() - .5) * .12));
    put('tree1', T1); put('tree2', T2); put('gate', [M(0, -19.5, .06, 1.15, -.1)]); put('tower', [M(-15.5, -24, .8, 1.15, -.2, .04, -.05), M(24, -20, 2.2, 1.2, -.3, 0, .1)]);
    put('wall', [M(-7.2, -19.4, .12, 1, -.1), M(7.4, -19.8, -.1, 1.05, -.1), M(16.6, -14.5, -.95, 1, -.2), M(-19.4, -8.6, 1.25, .95, -.35, 0, .06)]); put('rootarch', [M(17.8, -7.6, 1.15, 1.25, -.2), M(-14.5, -14.2, .75, 1.3, -.1), M(-19, 6, 1.5, 1.1, -.1), M(20.5, 6.5, 1.8, 1.2, 0)]);
    put('stump', [M(-7.6, -6.2, .3, 1.15), M(-20.5, 13, 1, 1.2, .5), M(9.2, 3.4, 2, .95)]); this.boats = [[-20.8, 1.2, .5, 1], [20.8, 1.4, -.6, 1], [13.5, 18.2, 2.2, 1], [-12, 19.5, 4.1, 1]]; this.boatMeshes = this.boats.map(b => { const m = new THREE.Mesh(props.boat.geo, this.bm ||= material('plain', { detail: .6, dscale: .9 })); m.position.set(b[0], .02, b[1]); m.rotation.y = b[2]; m.scale.setScalar(1.15); m.userData.cast = true; g.add(m); return m; });
    const posts = [[-6, -16.6, .3], [6.2, -16.8, 2.8], [-16.2, -4.2, .2], [16.4, -3.2, 3.2]]; put('post', posts.map(([x, z, r]) => M(x, z, r, 1.05)));
    const R1 = [], R2 = []; for (let i = 0; i < 46; i++) { const a = rnd() * 6.283, r = 17.6 + rnd() * 9, x = Math.cos(a) * r, z = Math.sin(a) * r, s = .5 + rnd() * 1.1 * (z > 8 ? .6 : 1); (i % 2 ? R1 : R2).push(M(x, z, rnd() * 6, s, z > 0 ? .35 : -.1)); } R1.push(M(-10.6, 7.6, 1, 1.35, -.1), M(4.2, -10.8, 4, 1, -.1)); for (let i = 0; i < 22; i++) { const a = rnd() * 6.28, r = 3 + rnd() * 13; R2.push(M(Math.cos(a) * r, Math.sin(a) * r, rnd() * 6, .1 + rnd() * .17, -.03)); }
    put('rock1', R1); put('rock2', R2);
    // lights: lanterns with a warm flicker (0..3), then hero, flash, spare
    this.lamps = []; for (const b of this.boatMeshes.slice(0, 2)) { b.updateMatrixWorld(); const v = new THREE.Vector3(0, 1.57, 1.78).applyMatrix4(b.matrixWorld); this.lamps.push(v); } for (const i of [0, 1]) { const m = M(posts[i][0], posts[i][1], posts[i][2], 1.05); this.lamps.push(new THREE.Vector3(.55, 2.17, 0).applyMatrix4(m)); }
    this.grass(g, props);
  }
  grass(g) { // tufts of grass and reeds that bend away from feet
    const tri = [], nor = [], tip = []; for (let b = 0; b < 5; b++) { const a = b * 1.256 + .4, c = Math.cos(a), s = Math.sin(a), w = .028, l = .16 + .07 * (b % 3), hh = .5 + .5 * ((b * 7 % 5) / 5); const P = (u, t) => [c * l * t * t + -s * w * u * (1 - t) + c * .05, hh * t, s * l * t * t + c * w * u * (1 - t) + s * .05]; for (const [u, t] of [[-1, 0], [1, 0], [-1, .5], [1, 0], [1, .5], [-1, .5], [-1, .5], [1, .5], [0, 1]]) { tri.push(...P(u, t)); tip.push(t); nor.push(-s * u * .5 + c * .3, .8, c * u * .5 + s * .3); } }
    const geo = new THREE.InstancedBufferGeometry(); geo.setAttribute('position', new THREE.Float32BufferAttribute(tri, 3)); geo.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3)); geo.setAttribute('t', new THREE.Float32BufferAttribute(tip, 1));
    const d = [], e = []; let n = 0; for (let i = 0; i < 26000 && n < 5200; i++) { const r = Math.sqrt(rnd()) * 27, a = rnd() * 6.283, x = Math.cos(a) * r, z = Math.sin(a) * r, h = height(x, z); const clump = n2(x * .45 + 3, z * .45) + .25 * n2(x * 2, z * 2), reed = h < 0 && h > -.55 && r > 15.5; if (!(h > .03 && clump > -.02) && !(reed && clump > .15)) continue; if (z > 19) continue; const s = reed ? 1.6 + rnd() * 1.3 : (.32 + rnd() * .5) * (r < 16 ? 1 : 1.5); d.push(x, h - .03, z, s); e.push(rnd() * 6.28, reed ? 1 : 0, rnd()); n++; }
    geo.setAttribute('iG', new THREE.InstancedBufferAttribute(new Float32Array(d), 4)); geo.setAttribute('iH', new THREE.InstancedBufferAttribute(new Float32Array(e), 3)); geo.instanceCount = n; this.grassN = n; this.grassGeo = geo; this.feet = Array.from({ length: 8 }, () => new THREE.Vector4(99, 99, 1, 0));
    const m = new THREE.ShaderMaterial({ uniforms: { ...U, uFeet: { value: this.feet } }, side: THREE.DoubleSide, vertexShader: `attribute vec4 iG; attribute vec3 iH; attribute float t; uniform float uTime; uniform vec4 uFeet[8]; varying vec3 vP,vN; varying vec3 vK; void main(){ float c=cos(iH.x),s=sin(iH.x); vec3 p=position*vec3(1.+iH.y*.2,1.,1.+iH.y*.2)*iG.w; p=vec3(c*p.x+s*p.z,p.y,-s*p.x+c*p.z); vN=normalize(vec3(c*normal.x+s*normal.z,normal.y,-s*normal.x+c*normal.z)); vec3 w=p+iG.xyz; float g=sin(uTime*1.3+w.x*.35+w.z*.2)*.5+sin(uTime*2.7+w.x*.9)*.25; w.xz+=t*t*iG.w*.16*g*vec2(1.,.4); for(int i=0;i<8;i++){ vec2 q=w.xz-uFeet[i].xy; float l=length(q); float k=max(0.,1.-l/uFeet[i].z)*uFeet[i].w*t; w.xz+=q/(l+.05)*k*.55; w.y-=k*.3*iG.w; } vP=w; vK=vec3(t,iH.yz); gl_Position=projectionMatrix*viewMatrix*vec4(w,1.); }`,
      fragmentShader: `varying vec3 vP,vN; varying vec3 vK; ${LIGHT} void main(){ vec3 a=mix(vec3(.018,.036,.014),mix(vec3(.075,.095,.04),vec3(.12,.10,.045),vK.z),vK.x); a=mix(a,mix(vec3(.02,.035,.03),vec3(.11,.13,.075),vK.x),vK.y); vec3 n=normalize(vN); n.y=abs(n.y); vec3 c=light(vP,normalize(mix(n,vec3(0.,1.,0.),.45)),a*1.35,.35+.65*vK.x,.3,.25,shadowAt(vP,vec3(0.,1.,0.))); gl_FragColor=vec4(applyFog(c,vP),1.); }` });
    mats.push(m); this.grassMesh = new THREE.Mesh(geo, m); this.grassMesh.frustumCulled = false; g.add(this.grassMesh);
  }
  setQuality(q) { this.grassGeo.instanceCount = Math.floor(this.grassN * (q === 'low' ? .45 : q === 'medium' ? .8 : 1)); }
  drop(x, z, size = .5, power = .5) { if (this.dn > 15) return; this.drops[this.dn++].set(x / 40 + .5, .5 + z / 40, size / 40, power); }
  update(dt, full) {
    const t = U.uTime.value; this.boatMeshes.forEach((b, i) => { b.position.y = .0 + Math.sin(t * .9 + i * 2) * .035; b.rotation.z = Math.sin(t * .7 + i) * .035; b.rotation.x = Math.sin(t * .55 + i * 3) * .02; });
    this.lamps.forEach((v, i) => { U.uLP.value[i].set(v.x, v.y, v.z, 11); const f = 1 + .12 * Math.sin(t * 9 + i * 5) + .1 * Math.sin(t * 23 + i * 9) * Math.sin(t * 3.1 + i); U.uLC.value[i].set(5.2 * f, 2.35 * f, .72 * f); });
    this.acc = Math.min((this.acc || 0) + dt, .05); while (this.acc > 1 / 60) { this.acc -= 1 / 60; for (let i = this.dn; i < 16; i++) this.drops[i].set(9, 9, 1, 0); this.sim.uniforms.t.value = this.rip[0].texture; full(this.sim, this.rip[1]); this.rip.reverse(); this.dn = 0; } this.uR.value = this.rip[0].texture;
  }
}
function MAXLS() { return 7; }
