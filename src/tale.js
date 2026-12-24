import LINES from './lines.json';
import { GLADES, edge, solids } from './land.js';
// The story: who says what, and when. Every beat is told once to each hunter. Fights are never stopped for it.
const URL_ = import.meta.glob('./assets/voice/*.ogg', { eager: true, query: '?url', import: 'default' }), url = i => URL_[`./assets/voice/${i}.ogg`], hyp = Math.hypot;
export const WHO = LINES._who, text = i => LINES[i][1], who = i => LINES[i][0];
export const ECHOES = Object.keys(LINES).filter(k => /^(lanterntree|skull|statue|stalls|stair|bell)\d$/.test(k));
// chapter, when, lines. start: on arrival. clear 1: that glade is won. at 4: he walks in and nothing is awake.
const BEATS = [
  [1, 'clear', 1, 'a1'], [1, 'met', 0, 'a3 a4 a5'], [1, 'at', 4, 'a6', 1], [1, 'at', 6, 'a7', 1],
  [2, 'start', 0, 'b1', 1], [2, 'clear', 2, 'b2 b3 b4+ b5+'],
  [3, 'start', 0, 'c1', 1], [3, 'clear', 2, 'c2 c3+'],
  [4, 'start', 0, 'd1 d2+ d3+'], [4, 'clear', 4, 'd4', 1],
  [5, 'start', 0, 'e1', 1], [5, 'clear', 2, 'e2 e3', 1],
  [6, 'start', 0, 'f1 f2 f3', 1], [7, 'start', 0, 'g1 g2+ g3+'], [8, 'start', 0, 'g4 g5+ g6+'], [9, 'start', 0, 'g7'], [10, 'start', 0, 'g8', 1],
];
// what the two lords of the gate say, by how often he has met them
const LORDS = { herald: [['a8 a9', 'a10 a11'], ['c4 c5', 'c6'], ['e4 e5', 'e6'], ['g11', 'g12']], king: [['b6 b7', 'b9 b8+'], ['d5 d6', 'd7'], ['f4 f5', 'f6 f7 f8 f9'], ['g9', 'g10']] };
export class Tale {
  constructor(o) { Object.assign(this, o); this.q = []; this.now = null; this.gap = 0; this.tick = 0; this.wait = {}; this.calm = 9; this.idle = 0; }
  get g() { return this.game; }
  friend() { return this.g.friend?.on; }
  // ---- speaking
  say(list, o = {}) { const L = list.split(' ').map(s => [s.replace('+', ''), s.endsWith('+')]).filter(([, f]) => !f || this.friend()).map(([i]) => ({ i, ...o })); if (!L.length) return; L[L.length - 1].end = o.end; if (o.now) this.hush(); this.q = this.q.filter(l => !l.bark); this.q.push(...L); for (const l of L) this.audio.fetch(url(l.i)); }
  bark(set, p = .5, gap = 16) { const g = this.g, n = this.time; if (set[0] === 'm' && !this.friend() || g.state !== 'play' || this.now || this.q.length || n < (this.wait.any || 0) || n < (this.wait[set] || 0) || Math.random() > p) return; const L = Object.keys(LINES).filter(k => k.startsWith(set) && k !== this.last); const i = L[Math.floor(Math.random() * L.length)]; if (!i) return; this.last = i; this.wait.any = n + gap * .5; this.wait[set] = n + gap * 2; this.q.push({ i, bark: 1 }); }
  hush() { this.q.length = 0; this.stop(); }
  stop() { const l = this.now; this.now = null; l?.v?.stop(); this.ui.speech(null); }
  skip() { const L = [...(this.now ? [this.now] : []), ...this.q]; this.hush(); for (const l of L) l.end?.(); }
  begin(l) { this.now = l; l.t = 0; l.d = LINES[l.i][2]; l.v = this.audio.speak(url(l.i), l.from || 0); this.ui.speech(l.i, l.quiet ? '' : WHO[who(l.i)], text(l.i), who(l.i)); }
  update(dt) {
    const g = this.g; this.time = (this.time || 0) + dt; if (g.state === 'paused' || g.state === 'bag' || g.state === 'title') { if (this.now) { const l = this.now; l.v?.stop(); l.from = l.t; this.q.unshift(l); this.now = null; this.ui.speech(null); } if (g.state === 'title') this.q.length = 0; if (g.state !== 'title' && !this.replay) return; }
    if (this.now) { const l = this.now; l.t += dt; if (l.t + (l.from || 0) > l.d + .15) { this.now = null; l.v = null; this.gap = l.bark ? .1 : .32; this.ui.speech(null, this.q.length > 0); l.end?.(); } } else if ((this.gap -= dt) <= 0 && this.q.length) this.begin(this.q.shift());
    if (g.state === 'play' && (this.tick -= dt) < 0) { this.tick = .25; this.look(); }
  }
  // ---- what has happened
  told(k) { const c = this.g.char; c.told ||= []; if (c.told.includes(k)) return true; c.told.push(k); return false; }
  heard(k) { return !!this.g.char.told?.includes(k); }
  look() {
    const g = this.g, h = g.hero, run = g.run; if (!run || h.dead || g.scene) return; const awake = g.foes.some(f => !f.dead && !f.far && f.state !== 'sleep'); this.calm = awake ? 0 : this.calm + .25; if (awake && !this.was && this.calm === 0) this.bark('m_f', .4, 26); this.was = awake;
    if (awake || this.now || this.q.length) { if (awake) this.idle = 0; if (awake && h.hp < h.max * .3) this.bark('m_l', .5, 20); return; } if (this.calm < 1) return;
    const ch = g.char.story || 1, F = this.friend(); for (const [c, when, n, lines, f] of BEATS) { const k = lines.split(' ')[0]; if (c !== ch && !(when === 'met') || f && !F || this.heard(k)) continue; const ok = when === 'start' ? g.clock > 3 : when === 'met' ? F && this.calm > 1.2 : when === 'at' ? g.glade === n : g.glade === n && !g.foes.some(q => !q.dead && q.pack >= 0 && g.packs[q.pack].g === n && !g.packs[q.pack].tight); if (!ok) continue; this.told(k); this.say(lines); g.keep(); return; }
    if (F && (this.idle += .25) > 28) { this.idle = 0; this.bark('m_w', .8, 40); }
  }
  lord(kind, falls) { const c = this.g.char, m = c.met ||= {}, n = m[kind] || 0, s = LORDS[kind][Math.min(n, 3)][falls ? 1 : 0]; if (falls) m[kind] = n + 1; const last = falls && kind === 'king' && n === 2; this.say(s, { now: 1, end: last ? () => this.g.ending() : undefined }); return last; }
  // ---- voices left behind at the old places
  echoes() { const g = this.g, c = g.char, H = c.echo ||= []; return GLADES.map(G => { if (!G.mark || !G.at) return null; const id = [1, 2].map(n => G.mark + n).find(i => !H.includes(i)); if (!id) return null; let b = null, s = -9; for (let i = 0; i < 24; i++) { const a = 1.57 + (i % 2 ? 1 : -1) * i * .13, r = G.at[2] + 1.5, x = G.at[0] + Math.cos(a) * r, z = G.at[1] + Math.sin(a) * r, v = Math.min(1.2, -edge(x, z)) - i * .03 - (solids.some(q => hyp(q[0] - x, q[1] - z) < q[2] + .7) ? 5 : 0); if (v > s) { s = v; b = [x, z]; } } return { id, x: b[0], z: b[1], t: 0 }; }).filter(Boolean); }
  hear(i) { this.replay = 1; this.hush(); this.q.push({ i, end: () => { this.replay = 0; } }); this.gap = 0; }
}
