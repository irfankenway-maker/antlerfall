import * as THREE from 'three';
// One set of controls from touch, controller, or keyboard and mouse. The last one used decides what the screen shows.
export const ACTS = ['cut', 'step', 'turn', 'snare', 'bloom'];
export const PAD = { cut: [2], step: [0], turn: [3], snare: [1], bloom: [5, 7] }, KEYS = { cut: ['KeyJ'], step: ['Space'], turn: ['KeyQ'], snare: ['KeyE'], bloom: ['KeyR'] };
export const PADN = ['A', 'B', 'X', 'Y', 'LB', 'RB', 'LT', 'RT', 'View', 'Menu', 'L3', 'R3', 'Up', 'Down', 'Left', 'Right'], keyName = c => c.replace(/^Key|^Digit/, '').replace('ShiftLeft', 'Shift').replace('ControlLeft', 'Ctrl');
export class Input {
  constructor(settings, ui) {
    this.s = settings; this.ui = ui; this.x = this.z = this.mag = 0; this.aim = null; this.hold = { cut: false }; this.keys = new Set(); this.mode = matchMedia('(pointer:coarse)').matches ? 'touch' : 'keys'; this.st = null; this.prev = []; this.nav = 0; this.listen = null; this.mouse = null; this.mhold = false; this.thold = false;
    addEventListener('keydown', e => { if (e.repeat) return; if (this.listen && e.code !== 'Escape') { e.preventDefault(); const f = this.listen; this.listen = null; f('keys', e.code); return; } this.keys.add(e.code); this.set('keys'); if (e.code === 'Escape' || e.code === 'KeyP') { ui.back(); return; } if (ui.playing) { for (const a of ACTS) if (this.map('keys', a).includes(e.code)) { this.act(a); e.preventDefault(); } } else { const d = { ArrowUp: [0, -1], ArrowDown: [0, 1], ArrowLeft: [-1, 0], ArrowRight: [1, 0], KeyW: [0, -1], KeyS: [0, 1], KeyA: [-1, 0], KeyD: [1, 0] }[e.code]; if (d) { ui.move(...d); e.preventDefault(); } } });
    addEventListener('keyup', e => this.keys.delete(e.code)); addEventListener('blur', () => { this.keys.clear(); this.mhold = false; }); addEventListener('contextmenu', e => e.preventDefault());
    const c = document.getElementById('c'); addEventListener('pointermove', e => { if (e.pointerType === 'mouse' && (e.movementX || e.movementY)) { this.set('keys'); this.mouse = [e.clientX, e.clientY]; } if (this.st?.id === e.pointerId) { this.st.px = e.clientX; this.st.py = e.clientY; } });
    c.addEventListener('pointerdown', e => { if (!ui.playing) return; if (e.pointerType === 'mouse') { this.set('keys'); this.mouse = [e.clientX, e.clientY]; if (e.button === 0) { this.mhold = true; this.act('cut'); } else if (e.button === 2) this.act('step'); return; } this.set('touch'); if (e.clientX < innerWidth * .5 && !this.st) this.st = { id: e.pointerId, ox: e.clientX, oy: e.clientY, px: e.clientX, py: e.clientY }; });
    const up = e => { if (e.pointerType === 'mouse') this.mhold = false; if (this.st?.id === e.pointerId) this.st = null; }; addEventListener('pointerup', up); addEventListener('pointercancel', up);
  }
  map(kind, a) { const own = this.s[kind === 'pad' ? 'pad' : 'keys'][a]; return own !== undefined ? [own] : (kind === 'pad' ? PAD : KEYS)[a]; }
  set(m) { if (this.mode !== m) { this.mode = m; this.ui.mode(m); } }
  bind(el, a) { let id = null; el.addEventListener('pointerdown', e => { if (!this.ui.playing) return; e.preventDefault(); id = e.pointerId; if (e.pointerType !== 'mouse') this.set('touch'); el.classList.add('down'); if (a === 'cut') this.thold = true; this.act(a); }); const up = e => { if (e.pointerId !== id) return; id = null; el.classList.remove('down'); if (a === 'cut') this.thold = false; }; addEventListener('pointerup', up); addEventListener('pointercancel', up); }
  act(a) { this.game.want(a); this.ui.used(a); }
  poll(dt, cam) {
    let x = 0, z = 0; const K = this.keys, k = (...c) => c.some(q => K.has(q)); if (k('KeyA', 'ArrowLeft')) x--; if (k('KeyD', 'ArrowRight')) x++; if (k('KeyW', 'ArrowUp')) z--; if (k('KeyS', 'ArrowDown')) z++; let l = Math.hypot(x, z); if (l) { x /= l; z /= l; }
    const S = this.st, R = 46; if (S) { let dx = S.px - S.ox, dy = S.py - S.oy; l = Math.hypot(dx, dy); if (l > R * 1.25) { const o = (l - R * 1.25) / l; S.ox += dx * o; S.oy += dy * o; } const m = Math.min(1, Math.max(0, l / R - .12) / .7); if (l > 0) { x = dx / l * m; z = dy / l * m; } } this.ui.stick(S, R);
    let held = false; const g = [...(navigator.getGamepads?.() || [])].find(p => p && p.connected && p.buttons.length > 8); if (g) {
      const dz = Math.hypot(g.axes[0], g.axes[1]), on = i => g.buttons[i]?.pressed || g.buttons[i]?.value > .4, hit = i => on(i) && !this.prev[i]; if (dz > .3 || g.buttons.some((b, i) => on(i))) this.set('pad'); if (dz > .2) { const m = Math.min(1, (dz - .2) / .65); x = g.axes[0] / dz * m; z = g.axes[1] / dz * m; }
      if (this.listen) { const i = g.buttons.findIndex((b, i) => hit(i)); if (i >= 0) { const f = this.listen; this.listen = null; f('pad', i); } }
      else if (this.ui.playing) { for (const a of ACTS) if (this.map('pad', a).some(hit)) this.act(a); held = this.map('pad', 'cut').some(on); if (hit(9)) this.ui.back(); const d = [(on(15) ? 1 : 0) - (on(14) ? 1 : 0), (on(13) ? 1 : 0) - (on(12) ? 1 : 0)]; if (d[0] || d[1]) { x = d[0]; z = d[1]; l = Math.hypot(x, z); x /= l; z /= l; } }
      else { if (hit(0)) this.ui.press(); if (hit(1) || hit(9)) this.ui.back(); let nx = on(15) ? 1 : on(14) ? -1 : 0, ny = on(13) ? 1 : on(12) ? -1 : 0; if (!nx && !ny && dz > .6) Math.abs(g.axes[0]) > Math.abs(g.axes[1]) ? nx = Math.sign(g.axes[0]) : ny = Math.sign(g.axes[1]); this.nav -= dt; if (!nx && !ny) this.nav = 0; else if (this.nav <= 0) { this.nav = this.nav === 0 || this.navd === undefined ? .32 : .16; this.ui.move(nx, ny); } }
      this.prev = g.buttons.map((b, i) => !!on(i));
    }
    this.x = x; this.z = z; this.mag = Math.min(1, Math.hypot(x, z)); this.hold.cut = this.mhold || this.thold || held || this.map('keys', 'cut').some(c => K.has(c)); this.aim = null;
    if (this.mode === 'keys' && this.mouse) { const h = this.game.hero, v = new THREE.Vector3(this.mouse[0] / innerWidth * 2 - 1, 1 - this.mouse[1] / innerHeight * 2, .5).unproject(cam).sub(cam.position), t = (h.y + .6 - cam.position.y) / v.y; if (t > 0) this.aim = Math.atan2(cam.position.x + v.x * t - h.x, cam.position.z + v.z * t - h.z); }
  }
}
