import index from './sprite.json';
import fxUrl from './assets/audio/fx.ogg?url'; import calmUrl from './assets/audio/calm.ogg?url'; import warUrl from './assets/audio/war.ogg?url'; import woodUrl from './assets/audio/wood.ogg?url'; import windUrl from './assets/audio/wind.ogg?url';
// Sound: one sheet of effects, two music layers that follow the fight, and the wood at night.
const LIMIT = { hit: 4, pop: 4, yelp: 3, groan: 2, splash: 3, thud: 3, snarl: 2, growl: 2, crunch: 2 };
export class Audio {
  constructor(settings) { this.s = settings; this.live = {}; this.last = {}; this.level = 0; this.duck = 0; }
  async start() { // browsers allow sound only after a touch
    if (this.ctx) { if (this.ctx.state !== 'running') this.ctx.resume(); return; }
    const C = this.ctx = new (window.AudioContext || window.webkitAudioContext)({ latencyHint: 'interactive' }), gain = v => { const g = C.createGain(); g.gain.value = v; return g; };
    const lim = C.createDynamicsCompressor(); lim.threshold.value = -3; lim.ratio.value = 20; lim.attack.value = .002; lim.release.value = .12; lim.connect(C.destination); this.master = gain(1); this.master.connect(lim);
    const comp = C.createDynamicsCompressor(); comp.threshold.value = -16; comp.ratio.value = 3; comp.attack.value = .004; comp.release.value = .16; this.fx = gain(1); this.fx.connect(comp); comp.connect(this.master); this.mus = gain(1); this.mus.connect(this.master); this.vo = gain(1); this.vo.connect(this.master); this.volume();
    const get = async u => C.decodeAudioData(await (await fetch(u)).arrayBuffer()); const loop = (b, g) => { const s = C.createBufferSource(); s.buffer = b; s.loop = true; s.connect(g); return s; };
    try { this.sheet = await get(fxUrl); const [calm, war, wood] = await Promise.all([calmUrl, warUrl, woodUrl].map(get)); this.gc = gain(0); this.gw = gain(0); this.go = gain(.5); this.gc.connect(this.mus); this.gw.connect(this.mus); this.go.connect(this.fx); const t = C.currentTime + .05; loop(calm, this.gc).start(t); loop(war, this.gw).start(t); loop(wood, this.go).start(t); this.gi = gain(0); this.gi.connect(this.fx); get(windUrl).then(b => loop(b, this.gi).start()); } catch (e) { console.warn('sound', e); }
  }
  volume() { if (this.ctx) { this.fx.gain.value = this.s.sound * 1.5; this.mus.gain.value = this.s.music * .75; this.vo.gain.value = this.s.voice * 1.9; } }
  // spoken lines: each is its own small file, fetched just before it is needed
  fetch(u) { const M = this.said ||= new Map(); if (!this.ctx || !u) return null; if (!M.has(u)) { M.set(u, fetch(u).then(r => r.arrayBuffer()).then(b => this.ctx.decodeAudioData(b)).catch(() => null)); if (M.size > 24) M.delete(M.keys().next().value); } return M.get(u); }
  speak(u, from = 0) { const C = this.ctx, v = { stop() { this.off = 1; try { this.s?.stop(); } catch { } } }; if (!C || !this.s.voice) return v; this.talk = 1; this.fetch(u)?.then(b => { if (!b || v.off || from >= b.duration) return; const s = v.s = C.createBufferSource(); s.buffer = b; s.connect(this.vo); s.start(0, from); this.talks = (this.talks || 0) + 1; s.onended = () => { this.talks--; }; }); return v; }
  dip() { if (this.ctx) { const g = this.mus.gain, t = this.ctx.currentTime, v = this.s.music * .75; g.cancelScheduledValues(t); g.setValueAtTime(v * .55, t); g.linearRampToValueAtTime(v, t + .3); } }
  play(n, vol = 1, pan = 0, rate = 1) {
    const C = this.ctx; if (!this.sheet || C.state !== 'running' || !this.s.sound) return; const list = index[n]; if (!list) return; const now = C.currentTime; if ((this.live[n] || 0) >= (LIMIT[n] || 2) || now - (this.last[n] || 0) < .028) return; this.last[n] = now; this.live[n] = (this.live[n] || 0) + 1;
    const [at, len] = list[Math.floor(Math.random() * list.length)], s = C.createBufferSource(), g = C.createGain(), p = C.createStereoPanner(); s.buffer = this.sheet; s.playbackRate.value = n === 'horn' || n === 'win' || n === 'rare' ? 1 : (.96 + Math.random() * .08) * rate; g.gain.value = vol; p.pan.value = pan * .7; s.connect(g); g.connect(p); p.connect(this.fx); s.onended = () => this.live[n]--; s.start(now, at, len); if (n === 'bloom' || n === 'roar') this.duck = 1;
  }
  update(dt, intensity, mode) { // mode: title, fight, quiet
    if (!this.gc) return; if (this.gi) { const k = Math.min(1, dt * 1.5); this.gi.gain.value += ((this.ice ? .62 : 0) - this.gi.gain.value) * k; this.go.gain.value += ((this.ice ? 0 : .5) - this.go.gain.value) * k; } const want = mode === 'fight' ? Math.min(1, intensity * 1.6) : 0; this.level += (want - this.level) * Math.min(1, dt * (want > this.level ? 1.4 : .5)); this.duck = Math.max(0, this.duck - dt * .9); this.low = (this.low || 0) + ((this.talks ? 1 : 0) - (this.low || 0)) * Math.min(1, dt * 6); const d = (1 - .55 * this.duck) * (1 - .5 * this.low), q = mode === 'quiet' ? .5 : 1; this.gc.gain.value = (1 - .45 * this.level) * d * q; this.gw.gain.value = this.level * 1.6 * d * q;
  }
  hush(on) { if (this.ctx) on ? this.ctx.suspend() : this.ctx.resume(); }
}
