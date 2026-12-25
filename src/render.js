import * as THREE from 'three';
import { U, noiseTexture, mats } from './shade.js';
// Renderer: own shadow pass, HDR picture, bloom, colour grade, and a resolution that adapts to the phone's speed.
const Q = { low: { px: .95, sh: 1024, msaa: 0, soft: 0, bloom: 4 }, medium: { px: 1.3, sh: 1536, msaa: 2, soft: 1, bloom: 5 }, high: { px: 1.9, sh: 2048, msaa: 4, soft: 1, bloom: 5 } };
const quad = new THREE.Mesh(new THREE.BufferGeometry().setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 3, -1, 0, -1, 3, 0]), 3))); quad.frustumCulled = false;
const qs = new THREE.Scene(); qs.add(quad); const qc = new THREE.Camera();
const pass = (fs, uni) => new THREE.ShaderMaterial({ vertexShader: 'varying vec2 v; void main(){ v=position.xy*.5+.5; gl_Position=vec4(position.xy,0.,1.); }', fragmentShader: 'varying vec2 v;' + fs, uniforms: uni, depthTest: false, depthWrite: false });
export class Renderer {
  constructor(canvas) {
    this.r = new THREE.WebGLRenderer({ canvas, antialias: false, powerPreference: 'high-performance', stencil: false, depth: false }); this.r.autoClear = false; this.r.info.autoReset = false;
    this.scene = new THREE.Scene(); this.scene.matrixWorldAutoUpdate = true; this.cam = new THREE.PerspectiveCamera(34, 1, .5, 160); this.scam = new THREE.OrthographicCamera(-22, 22, 22, -22, 1, 90);
    U.uNoise.value = noiseTexture(); this.scale = 1; this.casters = [];
    this.down = pass(`uniform sampler2D t; uniform vec2 px; uniform float first; vec3 s(vec2 o){ vec3 c=texture2D(t,v+o*px).rgb; if(first>.5){ float l=max(c.r,max(c.g,c.b)); c*=smoothstep(.8,1.8,l); c=min(c,vec3(7.)); } return c; } void main(){ gl_FragColor=vec4(s(vec2(0.))*.25+(s(vec2(-1.,-1.))+s(vec2(1.,-1.))+s(vec2(-1.,1.))+s(vec2(1.,1.)))*.1875,1.); }`, { t: { value: null }, px: { value: new THREE.Vector2() }, first: { value: 0 } });
    this.up = pass(`uniform sampler2D t; uniform vec2 px; uniform float k; void main(){ vec3 c=texture2D(t,v).rgb*4.; c+=(texture2D(t,v+px*vec2(1.,0.)).rgb+texture2D(t,v+px*vec2(-1.,0.)).rgb+texture2D(t,v+px*vec2(0.,1.)).rgb+texture2D(t,v+px*vec2(0.,-1.)).rgb)*2.; c+=texture2D(t,v+px).rgb+texture2D(t,v-px).rgb+texture2D(t,v+px*vec2(1.,-1.)).rgb+texture2D(t,v+px*vec2(-1.,1.)).rgb; gl_FragColor=vec4(c/16.*k,1.); }`, { t: { value: null }, px: { value: new THREE.Vector2() }, k: { value: 1 } }); this.up.blending = THREE.CustomBlending; this.up.blendSrc = THREE.OneFactor; this.up.blendDst = THREE.OneFactor; this.up.transparent = true;
    this.final = pass(`uniform sampler2D t,b; uniform float hurt,time,fade,wave,desat; uniform vec2 wc,asp; uniform vec3 tone; void main(){ vec2 uv=v; vec2 q=(v-wc)*asp; float d=length(q); if(wave>0.&&wave<1.){ float w=smoothstep(.12,0.,abs(d-wave*1.1))*(1.-wave); uv-=normalize(q+1e-5)/asp*w*.022; }
      vec3 c=texture2D(t,uv).rgb+texture2D(b,uv).rgb*.5; vec2 e=v-.5; float vg=1.-dot(e*vec2(1.05,1.25),e*vec2(1.05,1.25))*1.25; c*=mix(.32,1.,clamp(vg,0.,1.));
      float hk=hurt*smoothstep(.36,1.05,dot(e,e)*2.2); c*=mix(vec3(1.),vec3(.62,.12,.12),hk); c.r+=.035*hk; c*=1.28; c=(c*(2.51*c+.03))/(c*(2.43*c+.59)+.14); float l=dot(c,vec3(.25,.6,.15)); c=mix(vec3(l),c,1.14-desat); c=mix(c,c*tone+vec3(0.,.006,.012)*tone.b,1.-smoothstep(0.,.5,l));
      c=pow(clamp(c,0.,1.),vec3(1./2.2)); c+=(fract(sin(dot(v*913.+time,vec2(12.98,78.23)))*43758.5)-.5)*.018; gl_FragColor=vec4(c*fade,1.); }`, { t: { value: null }, b: { value: null }, hurt: { value: 0 }, time: { value: 0 }, fade: { value: 1 }, wave: { value: 0 }, wc: { value: new THREE.Vector2(.5, .5) }, asp: { value: new THREE.Vector2(1.7, 1) }, desat: { value: 0 }, tone: { value: new THREE.Color(.92, 1.02, 1.06) } });
    this.setQuality('medium');
  }
  setQuality(name) {
    this.q = Q[name] || Q.medium; this.qname = name; this.sh?.dispose();
    const dt = new THREE.DepthTexture(this.q.sh, this.q.sh); dt.compareFunction = THREE.LessEqualCompare; dt.minFilter = dt.magFilter = THREE.LinearFilter;
    this.sh = new THREE.WebGLRenderTarget(this.q.sh, this.q.sh, { depthTexture: dt, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter }); U.uShadow.value = dt;
    for (const m of mats) { if (this.q.soft) m.defines.SOFT = 1; else delete m.defines.SOFT; m.needsUpdate = true; } this.w = 0;
  }
  base() { return this.q.px * Math.min(1, 1100 / Math.max(innerWidth, innerHeight) + .25); } // canvas pixels for one CSS pixel at scale 1
  resize() {
    const W = innerWidth, H = innerHeight, p = Math.min(devicePixelRatio || 1, 3), k = Math.min(p, this.base() * this.scale), w = Math.max(320, Math.round(W * k)), h = Math.max(180, Math.round(H * k));
    if (w === this.w && h === this.h) return; this.w = w; this.h = h; this.r.setPixelRatio(1); this.r.setSize(w, h, false); this.cam.aspect = W / H; this.cam.updateProjectionMatrix();
    this.hdr?.dispose(); this.mips?.forEach(m => m.dispose()); const o = { type: THREE.HalfFloatType, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter };
    this.hdr = new THREE.WebGLRenderTarget(w, h, { ...o, samples: this.q.msaa, depthBuffer: true }); this.mips = []; let a = w, b = h; for (let i = 0; i < this.q.bloom; i++) { a = Math.max(2, a >> 1); b = Math.max(2, b >> 1); this.mips.push(new THREE.WebGLRenderTarget(a, b, { ...o, depthBuffer: false })); }
    this.final.uniforms.asp.value.set(W / H, 1);
  }
  full(mat, target) { quad.material = mat; this.r.setRenderTarget(target); this.r.render(qs, qc); }
  render(focus) {
    const { r, scene, cam, scam } = this; r.info.reset(); U.uEye.value.copy(cam.position); U.uFocus.value.copy(focus);
    // moon shadow, snapped to whole texels so it doesn't crawl
    const e = 19, tx = 2 * e / this.q.sh; scam.left = scam.bottom = -e; scam.right = scam.top = e; scam.updateProjectionMatrix(); scam.position.copy(U.uMoonDir.value).multiplyScalar(45); scam.lookAt(0, 0, 0); scam.updateMatrixWorld();
    const L = focus.clone().applyQuaternion(scam.quaternion.clone().invert()); L.x = Math.round(L.x / tx) * tx; L.y = Math.round(L.y / tx) * tx; L.applyQuaternion(scam.quaternion); scam.position.add(L); scam.updateMatrixWorld(); U.uShadowM.value.multiplyMatrices(scam.projectionMatrix, scam.matrixWorldInverse);
    const keep = []; scene.traverse(o => { if (o.isMesh || o.isPoints) { keep.push([o, o.visible, o.material]); if (o.visible && o.userData.cast) { o.material = o.material.userData.depth; const g = o.geometry, l = g.userData.low; if (l) { g.userData.full ||= g.index; g.index = l; } } else o.visible = false; } });
    r.setRenderTarget(this.sh); r.clear(true, true, false); r.render(scene, scam); for (const [o, v, m] of keep) { o.visible = v; o.material = m; const F = o.geometry.userData.full; if (F) o.geometry.index = F; }
    r.setRenderTarget(this.hdr); r.setClearColor(U.uFog.value, 1); r.clear(true, true, false); r.render(scene, cam);
    let src = this.hdr, D = this.down.uniforms; this.mips.forEach((m, i) => { D.t.value = src.texture; D.px.value.set(1 / src.width, 1 / src.height); D.first.value = i ? 0 : 1; this.full(this.down, m); src = m; });
    const P = this.up.uniforms; for (let i = this.mips.length - 1; i > 0; i--) { P.t.value = this.mips[i].texture; P.px.value.set(1 / this.mips[i].width, 1 / this.mips[i].height); P.k.value = .85; this.full(this.up, this.mips[i - 1]); }
    this.final.uniforms.t.value = this.hdr.texture; this.final.uniforms.b.value = this.mips[0].texture; this.final.uniforms.time.value = U.uTime.value % 10; this.full(this.final, null);
  }
}
