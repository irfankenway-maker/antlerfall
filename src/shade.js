import * as THREE from 'three';
// One lighting model for everything: moon with soft shadow, sky light, a few point lights, rim light, wet shine, layered fog.
export const MAXL = 7;
export const U = {
  uTime: { value: 0 }, uMoonDir: { value: new THREE.Vector3(-.52, .74, -.42).normalize() }, uMoon: { value: new THREE.Color(.62, .86, 1.12).multiplyScalar(1.25) },
  uSky: { value: new THREE.Color(.105, .165, .19) }, uGnd: { value: new THREE.Color(.065, .075, .06) }, uRim: { value: new THREE.Color(.22, .5, .56) },
  uFog: { value: new THREE.Color(.05, .115, .13) }, uFogHi: { value: new THREE.Color(.16, .3, .32) }, uEye: { value: new THREE.Vector3() }, uFocus: { value: new THREE.Vector3() },
  uLP: { value: Array.from({ length: MAXL }, () => new THREE.Vector4(0, -99, 0, 1)) }, uLC: { value: Array.from({ length: MAXL }, () => new THREE.Vector3()) },
  uShadow: { value: null }, uShadowM: { value: new THREE.Matrix4() }, uNoise: { value: null }, uFogK: { value: 1 },
  uWT: { value: new THREE.Color(1, 1, 1) }, uSnow: { value: 0 }, uWet: { value: 0 }, uLv: { value: 0 }, uFlashL: { value: 0 }, uCalm: { value: 0 }, uIce: { value: 0 }, uAur: { value: 0 }, // water tint, snow, rain, water level, lightning
};
export function noiseTexture(S = 256) { // tiling: r = soft noise, g = fine noise, b = cells, a = streaks
  const lat = (n, s) => { let x = s; const a = new Float32Array(n * n); for (let i = 0; i < a.length; i++) { x = (x * 16807) % 2147483647; a[i] = x / 2147483647; } return a; };
  const layer = (n, s, u, v) => { const a = lat.c[s + ':' + n] ||= lat(n, s * 7919 + 13), x = u * n, y = v * n, i = Math.floor(x), j = Math.floor(y); let f = x - i, g = y - j; f = f * f * (3 - 2 * f); g = g * g * (3 - 2 * g); const A = (p, q) => a[((q % n + n) % n) * n + (p % n + n) % n]; return (A(i, j) * (1 - f) + A(i + 1, j) * f) * (1 - g) + (A(i, j + 1) * (1 - f) + A(i + 1, j + 1) * f) * g; };
  lat.c = {};
  const fb = (s, n, u, v, o = 4) => { let r = 0, a = .5, t = 0; for (let i = 0; i < o; i++) { r += a * layer(n << i, s + i, u, v); t += a; a *= .5; } return r / t; };
  const pts = []; let sd = 5; const rnd = () => (sd = sd * 16807 % 2147483647) / 2147483647; const C = 9; for (let i = 0; i < C * C; i++) pts.push([.12 + .76 * rnd(), .12 + .76 * rnd()]);
  const d = new Uint8Array(S * S * 4);
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
    const u = x / S, v = y / S, k = (y * S + x) * 4; let m1 = 9, m2 = 9; const ci = Math.floor(u * C), cj = Math.floor(v * C);
    for (let j = -1; j < 2; j++) for (let i = -1; i < 2; i++) { const p = pts[((cj + j + C) % C) * C + (ci + i + C) % C], e = Math.hypot(ci + i + p[0] - u * C, cj + j + p[1] - v * C); if (e < m1) { m2 = m1; m1 = e; } else if (e < m2) m2 = e; }
    d[k] = 255 * fb(1, 4, u, v); d[k + 1] = 255 * fb(9, 24, u, v, 3); d[k + 2] = 255 * Math.min(1, (m2 - m1) * 1.6); d[k + 3] = 255 * fb(17, 8, u, v, 4);
  }
  const t = new THREE.DataTexture(d, S, S); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = true; t.anisotropy = 4; t.needsUpdate = true; return t;
}
export const LIGHT = /* glsl */`
uniform vec3 uMoonDir,uMoon,uSky,uGnd,uRim,uFog,uFogHi,uEye,uFocus; uniform float uTime,uFogK,uCalm; uniform vec4 uLP[${MAXL}]; uniform vec3 uLC[${MAXL}];
uniform highp sampler2DShadow uShadow; uniform vec3 uWT; uniform float uSnow,uWet,uLv,uFlashL,uIce,uAur; uniform mat4 uShadowM; uniform sampler2D uNoise;
float shadowAt(vec3 w, vec3 n){
  vec4 s = uShadowM*vec4(w+n*.05,1.); vec3 c=s.xyz*.5+.5; if(c.x<.01||c.y<.01||c.x>.99||c.y>.99||c.z>1.) return 1.;
  c.z-=.0012; float can=mix(.3,1.12,smoothstep(.36,.62,texture2D(uNoise,(w.xz-uMoonDir.xz/uMoonDir.y*w.y)*.027+vec2(uTime*.0006,.13)).r)); vec2 t=1./vec2(textureSize(uShadow,0));
  #ifdef SOFT
  return (texture(uShadow,c+vec3(t*vec2(-.9,-.4),0.))+texture(uShadow,c+vec3(t*vec2(.4,-.9),0.))+texture(uShadow,c+vec3(t*vec2(.9,.4),0.))+texture(uShadow,c+vec3(t*vec2(-.4,.9),0.)))*.25*can;
  #else
  return texture(uShadow,c)*can;
  #endif
}
vec3 applyFog(vec3 c, vec3 w){
  float d=length(w-uFocus), h=clamp(w.y,0.,14.); float drift=texture2D(uNoise,w.xz*.013+vec2(uTime*.006,uTime*.004)).r;
  float f=1.-exp(-pow(max(d-9.,0.)*.036,1.55)*uFogK); f=max(f,(1.-smoothstep(0.,2.2,w.y))*smoothstep(12.,30.,d)*.75*drift*1.4);
  float up=smoothstep(0.,13.,h); vec3 v=normalize(w-uEye); float m=pow(max(dot(v,uMoonDir),0.),5.);
  vec3 fc=mix(uFogHi,uFog,smoothstep(.0,.75,drift*.6+up*.5)); fc+=uMoon*m*.12;
  return mix(c,fc,clamp(f,0.,1.));
}
vec3 light(vec3 w, vec3 n, vec3 alb, float ao, float gloss, float rimK, float sh){ sh=max(sh,uFlashL*.6);
  vec3 v=normalize(uEye-w); float nl=dot(n,uMoonDir); float wrap=clamp((nl+.18)/1.18,0.,1.);
  vec3 c=alb*((mix(uGnd,uSky,n.y*.5+.5)+uFlashL*vec3(.22,.28,.36))*ao*2.1+uMoon*wrap*sh*mix(ao,1.,.55));
  if(uAur>0.){ vec2 ap=w.xz*.016; float s=texture2D(uNoise,vec2(ap.x*.55+ap.y*1.1+uTime*.004,ap.x*.12-uTime*.003)).r; float hu=smoothstep(.4,.62,texture2D(uNoise,ap*.45+vec2(.3,uTime*.002)).a); c+=alb*mix(vec3(.12,1.,.62),vec3(.62,.28,1.15),hu)*smoothstep(.45,.60,s)*1.7*uAur*ao*(.45+.55*n.y); }
  float pw=mix(9.,90.,gloss); vec3 h=normalize(uMoonDir+v); c+=uMoon*pow(max(dot(n,h),0.),pw)*gloss*gloss*sh*.9*step(0.,nl);
  vec3 lc=vec3(0.); for(int i=0;i<${MAXL};i++){ vec3 l=uLP[i].xyz-w; float d2=dot(l,l), r=uLP[i].w; if(d2>r*r) continue; float d=sqrt(d2); l/=d; float a=1.-d/r; a*=a; a/=(1.+d2*.09);
    float k=clamp(dot(n,l)*.75+.25,0.,1.); vec3 hh=normalize(l+v); lc+=uLC[i]*a*(alb*k*mix(ao,1.,.4)+pow(max(dot(n,hh),0.),pw)*gloss*gloss*(i==4?.12:.6)); } c+=lc/(1.+uCalm*dot(lc,vec3(.45)));
  float fr=pow(1.-max(dot(n,v),0.),3.2); c+=uRim*fr*rimK*(.35+.65*clamp(n.y*.5+.6,0.,1.))*ao*(.35+.65*sh); return c;
}`;
// vertex position code per kind of object: must set P (world position) and N (world normal)
const VERT = {
  plain: `vec4 q=modelMatrix*vec4(position,1.); P=q.xyz; N=normalize(mat3(modelMatrix)*normal.xyz);`,
  inst: `mat4 M=modelMatrix*mat4(iA,iB,iC,iD); P=(M*vec4(position,1.)).xyz; N=normalize(mat3(M)*normal.xyz);`,
  bones: `mat4 S=boneM(int(aBone.x))*aWgt.x+boneM(int(aBone.y))*aWgt.y+boneM(int(aBone.z))*aWgt.z+boneM(int(aBone.w))*aWgt.w; P=(modelMatrix*(S*vec4(position,1.))).xyz; N=normalize(mat3(modelMatrix)*(mat3(S)*normal.xyz));`,
  crowd: `mat4 S=crowdM(aBone.x)*aWgt.x+crowdM(aBone.y)*aWgt.y; if(aWgt.z>.02) S+=crowdM(aBone.z)*aWgt.z+crowdM(aBone.w)*aWgt.w;
    vec3 p=(S*vec4(position,1.)).xyz, nn=mat3(S)*normal.xyz; p.y-=iTilt.w; float c1=cos(iTilt.x),s1=sin(iTilt.x),c2=cos(iTilt.y),s2=sin(iTilt.y); mat3 T=mat3(1.,0.,0.,0.,c1,s1,0.,-s1,c1)*mat3(c2,s2,0.,-s2,c2,0.,0.,0.,1.); p=T*p; nn=T*nn; p.y+=iTilt.w; p*=iAnim.w;
    float c=cos(iPos.w), s=sin(iPos.w); mat3 Y=mat3(c,0.,-s,0.,1.,0.,s,0.,c); P=Y*p+iPos.xyz; N=normalize(Y*nn); vI=iTint;`,
};
const VHEAD = {
  plain: '', inst: 'attribute vec4 iA,iB,iC,iD;',
  bones: `attribute vec4 aBone,aWgt; uniform sampler2D uBones; mat4 boneM(int i){ vec4 a=texelFetch(uBones,ivec2(i*3,0),0),b=texelFetch(uBones,ivec2(i*3+1,0),0),c=texelFetch(uBones,ivec2(i*3+2,0),0); return mat4(a.x,b.x,c.x,0.,a.y,b.y,c.y,0.,a.z,b.z,c.z,0.,a.w,b.w,c.w,1.); }`,
  crowd: `attribute vec4 aBone,aWgt,iPos,iAnim,iTint,iTilt; uniform sampler2D uBones; varying vec4 vI;
    mat4 crowdM(float f){ int i=int(f)*3; ivec2 A=ivec2(i,int(iAnim.x)),B=ivec2(i,int(iAnim.y)); float m=iAnim.z; vec4 a=mix(texelFetch(uBones,A,0),texelFetch(uBones,B,0),m),b=mix(texelFetch(uBones,A+ivec2(1,0),0),texelFetch(uBones,B+ivec2(1,0),0),m),c=mix(texelFetch(uBones,A+ivec2(2,0),0),texelFetch(uBones,B+ivec2(2,0),0),m); return mat4(a.x,b.x,c.x,0.,a.y,b.y,c.y,0.,a.z,b.z,c.z,0.,a.w,b.w,c.w,1.); }`,
};
export const mats = [];
export function material(kind, o = {}) {
  const defs = { ...(o.defines || {}) }; if (kind === 'crowd') defs.CROWD = 1;
  const uni = { ...U, uGlow: { value: 1 }, uFlash: { value: 0 }, uTint: { value: new THREE.Color(1, 1, 1) }, uGhost: { value: 0 }, uFrost: { value: .55 }, uEdge: { value: new THREE.Color(0, 0, 0) }, uDetail: { value: o.detail ?? .5 }, uDS: { value: o.dscale ?? .5 }, uBones: { value: null }, uRimK: { value: o.rim ?? 1 }, uWind: { value: o.wind ?? 0 }, ...(o.uniforms || {}) };
  const vs = `attribute vec4 aCol,aX; varying vec3 vP,vN,vO; varying vec4 vC; varying vec3 vX; uniform float uTime,uWind; ${VHEAD[kind]}
    void main(){ vec3 P,N; ${VERT[kind]} if(uWind>0.){ P.xz+=aX.z*uWind*vec2(sin(uTime*2.1+P.z*2.+P.y*3.),cos(uTime*1.7+P.x*2.+P.y*2.6)); }
    vP=P; vN=N; vO=position; vC=aCol; vX=aX.xyz; gl_Position=projectionMatrix*viewMatrix*vec4(P,1.); }`;
  const fs = `varying vec3 vP,vN,vO; varying vec4 vC; varying vec3 vX; uniform float uGlow,uFlash,uGhost,uDetail,uDS,uRimK,uFrost; uniform vec3 uTint,uEdge; ${LIGHT}
    #ifdef CROWD
    varying vec4 vI;
    #endif
    void main(){
      #ifdef CUT
      { vec3 ax=uEye-uFocus; float q=dot(vP-uFocus,ax)/dot(ax,ax); float cd=length(vP-uFocus-ax*clamp(q,0.,1.)); float cu=smoothstep(8.5,4.5,cd)*smoothstep(.03,.10,q)*smoothstep(1.,1.8,vP.y-uCalm*.2); float dz=fract(52.9829189*fract(dot(floor(gl_FragCoord.xy),vec2(.06711056,.00583715)))); if(cu*1.06>dz) discard; }
      #endif
      vec3 n=normalize(vN); vec3 alb=pow(vC.rgb,vec3(2.2))*uTint; float ao=vC.a, em=vX.x, gl=vX.y;
      vec3 an=abs(n); vec2 uv=an.y>max(an.x,an.z)?vO.xz:(an.x>an.z?vO.zy:vO.xy); vec4 t=texture2D(uNoise,uv*uDS); float dt=t.g*.6+t.a*.4;
      alb*=mix(1.,.45+1.15*dt,uDetail); n=normalize(n+(vec3(t.r,t.g,t.a)-.5)*uDetail*.55); gl=clamp(gl+(dt-.5)*.35*uDetail,0.,1.);
      float wet=1.-smoothstep(.0,.35,vP.y-uLv); wet=max(wet,uWet*.6); alb*=1.-.45*wet; gl=mix(gl,.6,wet*.5);
      #ifdef CUT
      if(uSnow>0.) { float sn=uSnow*smoothstep(.42,.72,n.y+(t.r-.5)*.5)*(1.-em); alb=mix(alb,vec3(.30,.345,.40)*(1.-.1*uIce),sn); }
      #endif
      #ifdef CROWD
      float dis=vI.z; if(dis>0.){ float e=texture2D(uNoise,vO.xy*.55+vO.z*.4).r*.75+.12; if(e<dis) discard; em=max(em,smoothstep(.06,.0,e-dis)); if(e-dis<.06) alb=vec3(1.,.12,.1); }
      if(uIce>0.) { float fr=uIce*uFrost*smoothstep(.35,.95,normalize(vN).y+(t.r-.5)*.9)*(1.-em); alb=mix(alb,vec3(.27,.315,.37),fr); }
      #endif
      if(uGlow<0.) alb*=1.-.88*em; float rk=uRimK;
      #ifdef CROWD
      float gone=clamp(-vI.x,0.,1.); alb=mix(alb,alb*vec3(.34,.22,.22),gone); em*=1.-gone*step(dis,.001); rk*=1.-.85*gone; gl*=1.-.6*gone;
      #endif
      float sh=shadowAt(vP,n); vec3 c=light(vP,n,alb,ao,gl,rk,sh); c+=uEdge*pow(1.-max(dot(n,normalize(uEye-vP)),0.),2.4)*(.4+.6*clamp(n.y+.4,0.,1.)); c+=pow(vC.rgb,vec3(2.2))*em*uGlow*3.2;
      #ifdef CROWD
      float vein=smoothstep(.62,.7,texture2D(uNoise,uv*1.1+.37).b<.13?1.:0.); c+=vec3(2.6,.13,.2)*min(vI.y,1.1)*(vein*.62+.03+pow(1.-max(dot(n,normalize(uEye-vP)),0.),2.)*.5); float hit=max(vI.x,0.), fz=pow(1.-max(dot(n,normalize(uEye-vP)),0.),1.5); c+=vec3(1.25,.5,.36)*hit*(.12+fz*.95); c+=vec3(2.6,.72,.1)*vI.w*(fz*fz*.8+em*.9+smoothstep(.62,1.,vC.r)*.5);
      #endif
      c+=vec3(2.2,.3,.25)*uFlash*pow(1.-max(dot(n,normalize(uEye-vP)),0.),1.3);
      if(uGhost>0.){ float f=pow(1.-max(dot(n,normalize(uEye-vP)),0.),1.6); gl_FragColor=vec4((vec3(1.9,.13,.2)*f+vec3(.16,.01,.02))*uGhost,uGhost*.25*f); return; }
      gl_FragColor=vec4(applyFog(c,vP),1.); }`;
  const m = new THREE.ShaderMaterial({ vertexShader: vs, fragmentShader: fs, uniforms: uni, defines: defs, side: o.side ?? THREE.FrontSide });
  if (o.ghost) { m.transparent = true; m.depthWrite = false; m.blending = THREE.CustomBlending; m.blendSrc = THREE.OneFactor; m.blendDst = THREE.OneMinusSrcAlphaFactor; }
  const dm = new THREE.ShaderMaterial({ vertexShader: `attribute vec4 aCol,aX; uniform float uTime; ${VHEAD[kind]} varying vec3 vO; void main(){ vec3 P,N; ${VERT[kind]} vO=position; gl_Position=projectionMatrix*viewMatrix*vec4(P,1.); }`, fragmentShader: `varying vec3 vO; ${kind === 'crowd' ? 'varying vec4 vI; uniform sampler2D uNoise;' : ''} void main(){ ${kind === 'crowd' ? 'if(vI.z>0.&&texture2D(uNoise,vO.xy*.55+vO.z*.4).r*.75+.12<vI.z) discard;' : ''} gl_FragColor=vec4(1.); }`, uniforms: uni, defines: {}, side: THREE.DoubleSide, colorWrite: false });
  m.userData.depth = dm; mats.push(m); return m;
}
export function instanceMatrices(geo, list) { // static instances: list of Matrix4
  const g = new THREE.InstancedBufferGeometry(); g.index = geo.index; g.userData = geo.userData; for (const k in geo.attributes) g.setAttribute(k, geo.attributes[k]);
  const d = new Float32Array(list.length * 16); list.forEach((m, i) => d.set(m.elements, i * 16)); const ib = new THREE.InstancedInterleavedBuffer(d, 16);
  ['iA', 'iB', 'iC', 'iD'].forEach((n, i) => g.setAttribute(n, new THREE.InterleavedBufferAttribute(ib, 4, i * 4))); g.instanceCount = list.length; return g;
}
