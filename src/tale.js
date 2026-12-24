import LINES from './lines.json';
import { GLADES, edge, solids, land } from './land.js';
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
// what the two lords of the gate say, by how far the story is; four more pairs go round for ever
const LORDS = { herald: [['a8 a9', 'a10 a11'], ['c4 c5', 'c6'], ['e4 e5', 'e6'], ['g11', 'g12'], ['g13', 'g14'], ['g22', 'g23'], ['g24', 'g25']], king: [['b6 b7', 'b9 b8+'], ['d5 d6', 'd7'], ['f4 f5', 'f6 f7'], ['g9', 'g10'], ['g15', 'g16'], ['g17', 'g18'], ['g19 g20', 'g21']], mother: [['i4 i5+', 'i6 i7+'], ['i8+ i9', 'i10'], ['i11', 'i12+ i13']] };
const HIS = ['m_b2', 'm_b3', 'm_f4', 'm_h3', 'm_r2']; // things Maud says to Wystan when he is the one in front
export class Tale {
  constructor(o) { Object.assign(this, o); this.q = []; this.now = null; this.gap = 0; this.tick = 0; this.wait = {}; this.calm = 9; this.idle = 0; }
  get g() { return this.game; }
  friend() { return this.g.friend?.on; }
  here(w) { return w === 'maud' ? this.g.maud || this.friend() : w === 'wystan' ? !this.g.maud || this.friend() : true; } // is the one who says it in the land at all
  // ---- speaking
  say(list, { end, on, ...o } = {}) { let cut = 0; const L = list.split(' ').map(s => [s.replace('+', ''), s.endsWith('+')]).filter(([i, f]) => { const w = who(i), ok = this.here(w) || !f && w !== 'wystan'; if (!ok && w === 'wystan') cut = 1; return ok && !(cut && w === 'maud'); }).map(([i]) => ({ i, ...o })); if (!L.length) { end?.(); return; } L[0].on = on; L[L.length - 1].end = end; if (o.now) this.hush(); this.q = this.q.filter(l => !l.bark); this.q.push(...L); for (const l of L) this.audio.fetch(url(l.i)); }
  bark(set, p = .5, gap = 16) { const g = this.g, n = this.time; if (!this.here({ m: 'maud', v: 'wystan' }[set[0]]) || g.state !== 'play' || this.now || this.q.length || n < (this.wait.any || 0) || n < (this.wait[set] || 0) || Math.random() > p) return; const L = Object.keys(LINES).filter(k => k.startsWith(set) && k !== this.last && !(g.maud && HIS.includes(k)) && (k !== 'm_h2' || g.village.g_ > .55)); const i = L[Math.floor(Math.random() * L.length)]; if (!i) return; this.last = i; this.wait.any = n + gap * .5; this.wait[set] = n + gap * 2; this.q.push({ i, bark: 1 }); }
  hush() { this.q.length = 0; this.replay = 0; this.aside = null; this.stop(); }
  next() { const l = this.now; if (!l) return; this.stop(); this.gap = .12; l.end?.(); } // on to the next line
  stop() { const l = this.now; this.now = null; l?.v?.stop(); this.ui.speech(null); }
  skip() { const L = [...(this.now ? [this.now] : []), ...this.q]; this.hush(); for (const l of L) l.end?.(); }
  begin(l) { this.now = l; l.t = 0; l.d = LINES[l.i][2]; l.v = this.audio.speak(url(l.i), l.from || 0); this.ui.speech(l.i, l.quiet ? '' : WHO[who(l.i)], text(l.i), who(l.i)); if (!l.from) l.on?.(); }
  update(dt) {
    const g = this.g; this.time = (this.time || 0) + dt; if (g.state === 'paused' || g.state === 'bag' || g.state === 'title') { if (this.now && !this.now.rep) { const l = this.now; l.v?.stop(); l.from = (l.from || 0) + l.t; this.q.unshift(l); this.now = null; this.ui.speech(null); } if (g.state === 'title') { if (this.now || this.q.length) this.hush(); return; } if (!this.replay) return; } else if (this.replay) this.unhear();
    if (this.now) { const l = this.now; l.t += dt; if (l.t + (l.from || 0) > l.d + .15) { this.now = null; l.v = null; this.gap = l.bark ? .1 : .32; this.ui.speech(null, this.q.length > 0); l.end?.(); } } else if ((this.gap -= dt) <= 0 && this.q.length) this.begin(this.q.shift());
    if (g.state === 'play' && (this.tick -= dt) < 0) { this.tick = .25; this.look(); }
  }
  lines(id) { return Object.keys(LINES).filter(k => k.replace(/\d$/, '') === id); }
  // ---- what has happened
  told(k) { const c = this.g.char; c.told ||= []; if (c.told.includes(k)) return true; c.told.push(k); return false; }
  open() { return this.heard('o1'); } // a hunt from before the story keeps quiet until the next one begins
  warm() { this.cold ??= Object.keys(LINES).filter(k => /^[mwtv]_/.test(k)); const k = this.cold.pop(); if (k) this.audio.fetch(url(k)); } // short calls are fetched early, one by one
  heard(k) { return !!this.g.char.told?.includes(k); }
  look() {
    const g = this.g, h = g.hero, run = g.run; if (!run || h.dead || g.scene) return; if (g.clock > 6) this.warm(); if (run.home) return; const awake = g.foes.some(f => !f.dead && (!f.far || f.hid) && f.state !== 'sleep'); this.calm = awake ? 0 : this.calm + .25; if (awake && !this.was && this.calm === 0) this.bark('m_f', .4, 26); this.was = awake; if (run.hall) { if (awake) { this.idle = 0; if (h.hp < h.max * .3) this.bark(g.maud ? 'v_l' : 'm_l', .5, 20); return; } if (this.now || this.q.length || this.calm < 1.5 || !this.open()) return; const k = g.glade === 0 && 'u3 u4+' || g.glade === 1 && 'u8+ u9', id = k && k.split(' ')[0]; if (k && !this.heard(id)) { this.told(id); this.say(k); g.keep(); } return; }
    if (awake || this.now || this.q.length) { if (awake) this.idle = 0; if (awake && h.hp < h.max * .3) this.bark(g.maud ? 'v_l' : 'm_l', .5, 20); return; } if (this.calm < 1 || !this.open()) return;
    const ch = g.char.story || 1, F = this.friend(); if (land.ice) { const k = g.clock > 3 && !this.heard('i1') ? 'i1 i2+' : g.glade === 4 && F && !this.heard('i14') ? 'i14 i15' : 0; if (k) { this.told(k.split(' ')[0]); this.say(k); g.keep(); return; } } else for (const [c, when, n, lines, f] of BEATS) { const k = lines.split(' ')[0]; if (c !== ch && !(when === 'met') || f && !F || this.heard(k)) continue; const ok = when === 'start' ? g.clock > 3 : when === 'met' ? F && this.calm > 1.2 : when === 'at' ? g.glade === n : g.glade === n && !g.foes.some(q => !q.dead && q.pack >= 0 && g.packs[q.pack].g === n && !g.packs[q.pack].tight); if (!ok) continue; this.told(k); this.say(lines); g.keep(); return; }
    if (F && (this.idle += .25) > 28) { this.idle = 0; this.bark('m_w', .8, 40); }
  }
  lord(kind, falls) {
    const g = this.g, c = g.char, m = c.met ||= {}, ch = c.story || 1, A = LORDS[kind]; if (kind === 'mother') { if (!falls) { if (g.run.spoke) return false; g.run.spoke = 1; } this.say(A[(m.mother || 0) % A.length][falls ? 1 : 0], { now: 1 }); if (falls) m.mother = (m.mother || 0) + 1; return false; } if (falls) m[kind] = (m[kind] || 0) + 1; if (!this.open()) return false;
    if (!falls && g.run.spoke) { const L = [1, 2, 3].map(n => `t_${kind[0]}${n}`).filter(k => k !== this.last); this.last = L[Math.floor(Math.random() * L.length)]; this.say(this.last, { now: 1 }); return false; } if (!falls) g.run.spoke = 1;
    const last = falls && kind === 'king' && ch === 6 && !c.ended; this.say(A[ch < 7 ? ch - 1 >> 1 : 3 + (ch - 7 >> 1) % (A.length - 3)][falls ? 1 : 0], { now: 1, end: last ? () => g.finale() : undefined }); return last;
  }
  // ---- voices left behind at the old places
  echoes() { const g = this.g, c = g.char, H = c.echo ||= []; return GLADES.map(G => { if (!G.mark || !G.at || land.ice) return null; const id = [1, 2].map(n => G.mark + n).find(i => !H.includes(i)); if (!id) return null; let b = null, s = -9; for (let i = 0; i < 24; i++) { const a = 1.57 + (i % 2 ? 1 : -1) * i * .13, r = G.at[2] + 1.5, x = G.at[0] + Math.cos(a) * r, z = G.at[1] + Math.sin(a) * r, v = Math.min(1.2, -edge(x, z)) - i * .03 - (solids.some(q => hyp(q[0] - x, q[1] - z) < q[2] + .7) ? 5 : 0); if (v > s) { s = v; b = [x, z]; } } return { id, x: b[0], z: b[1], t: 0 }; }).filter(Boolean); }
  hear(i) { if (this.replay) this.stop(); else this.aside = this.q; this.replay = 1; this.q = [{ i, rep: 1, end: () => this.unhear() }]; this.gap = 0; this.audio.fetch(url(i)); } // the story waits while an old voice is heard again
  unhear() { if (!this.replay) return; this.replay = 0; if (this.now) this.stop(); this.q = this.aside || []; this.aside = null; }
}
