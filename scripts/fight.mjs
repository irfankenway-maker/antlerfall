// CHROME=/path node scripts/fight.mjs [url]: plays the built game (npx vite preview) on a pretend Deck with 60 in the game and on the Deck, through a minute of busy moments, and checks
// that no delay stays behind; then a fight that is too heavy for the graphics chip, which has to cost sharpness and not smoothness. Clock, screen and chip are made up, the game loop is real.
import { chromium } from 'playwright';
const open = async ({ deck = false, w = 1280, h = 800, dpr = 1, touch = false, chip = false, url = process.argv[2] || 'http://127.0.0.1:4173/' } = {}) => {
  const b = await chromium.launch({ executablePath: process.env.CHROME, args: ['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const c = await b.newContext({ viewport: { width: w, height: h }, deviceScaleFactor: dpr, hasTouch: touch, isMobile: touch }), p = await c.newPage(); p.setDefaultTimeout(120000); p.on('pageerror', e => console.log('ERR', e.message));
  await p.addInitScript(([deck, chip]) => {
    const X = { TIME_ELAPSED_EXT: 1, GPU_DISJOINT_EXT: 2 }; const P = WebGL2RenderingContext.prototype, ge = P.getExtension; P.getExtension = function (n) { return n === 'EXT_disjoint_timer_query_webgl2' ? (chip ? X : null) : ge.call(this, n); };
    if (chip) { const bq = P.beginQuery, eq = P.endQuery, gq = P.getQueryParameter, gp = P.getParameter; P.beginQuery = function (t, q) { if (t !== 1) return bq.call(this, t, q); }; P.endQuery = function (t) { if (t !== 1) return eq.call(this, t); }; P.getQueryParameter = function (q, n) { return n === this.QUERY_RESULT_AVAILABLE ? true : (window.CHIP || 0) * 1e6; }; P.getParameter = function (n) { return n === 2 ? false : gp.call(this, n); }; }
    let q = [], id = 0; window.CLOCK = 0; window.PLAYED = false; const raf = window.requestAnimationFrame.bind(window), now = performance.now.bind(performance); window.requestAnimationFrame = f => { if (!window.PLAYED) return raf(f); q.push(f); return ++id; }; performance.now = () => (window.PLAYED ? window.CLOCK : now()); window.FIRE = t => { window.CLOCK = t; const L = q; q = []; for (const f of L) f(t); };
    if (deck) window.deck = { version: '9.9.9', quit() {}, update() {}, onUpdate() {}, onSleep() {}, onScreen: f => { window.TELL = f; } };
  }, [deck, chip]);
  await p.goto(url); await p.waitForFunction(() => window.ready); await p.waitForTimeout(1500);
  await p.evaluate(async () => {
    const C = game.pick('hunter'); C.lv = 14; C.story = 9; C.told = ['o1', 'u1', 'c1', 'b1']; store.taught = 9; ui.teach = 9; store.settings.friend = false; game.enter({ ...game.road(3, 0), seed: 7, land: 1, mood: 'moon', tw: [] }); ui.play();
    R.render = () => { window.DREW = 1; window.CLOCK += window.CPU || 0; }; over.frame = () => {}; world.update = () => {}; let s = 0; const u = game.update.bind(game); game.update = dt => { s += dt; window.SIM = s; u(dt); };
    window.PLAYED = true; await new Promise(r => setTimeout(r, 200)); FIRE(performance.now() + 1);
    // o: ticks, shows, room, T, gpu(tMs, pixels per css px) ms, cpu(t) ms, at: {ms: fn}
    window.sim = (o) => { const D = 1000 / o.shows, G = 1000 / o.ticks, t0 = CLOCK + 50, room = o.room || 2, row = [], shown = [], ev = (o.at || []).slice(), drawn = []; let t = 0, pop = o.shows === o.ticks ? G : 3.3, z = 7, gf = 0; const rnd = () => (z = (z * 16807) % 2147483647) / 2147483647;
      const until = to => { for (; pop <= to; pop += D) if (row.length && row[0].done <= pop - .5) shown.push({ pop, ...row.shift() }); };
      while (t < o.T) { let n = (Math.floor(t / G + 1e-6) + 1) * G; until(n); while (row.length >= room) { n = pop + .05; until(n); n = Math.ceil(n / G - 1e-3) * G; if (o.shows !== o.ticks) n = pop - D + .3; until(n); } t = Math.max(n + rnd() * .3, t + .5);
        while (ev.length && ev[0][0] <= t) ev.shift()[1]();
        window.DREW = 0; const px = R.w / innerWidth, c = o.gpu ? o.gpu(t, px) : 4; window.CHIP = c; window.CPU = o.cpu ? o.cpu(t) : 3; FIRE(t0 + t); const cpu = CLOCK - (t0 + t); if (DREW) { gf = Math.max(gf, t + cpu) + c; row.push({ t, sim: SIM, done: gf, px: R.w / innerWidth }); drawn.push(t); } t += Math.max(0, cpu - .01) > G ? cpu - G : 0; game.hero.hp = game.hero.max; }
      return { shown, drawn, D }; };
    window.stat = (L, D) => { const h = L.slice(1).map((s, i) => [Math.round((s.pop - L[i].pop) / D), s.sim - L[i].sim]), u = h.map(x => x[0]).sort((a, b) => a - b)[h.length >> 1]; const T = L.at(-1).pop - L[0].pop; return { fps: +(1000 * h.length / T).toFixed(1), uneven: +(100 * h.filter(x => x[0] !== u).length / h.length).toFixed(1), speed: +((L.at(-1).sim - L[0].sim) * 1000 / T).toFixed(2), wait: +(L.reduce((a, s) => a + s.pop - s.t, 0) / L.length).toFixed(0), px: +L.at(-1).px.toFixed(2), tick: +(window.pace?.tick||0).toFixed(1), cap: +(window.pace?.cap||0).toFixed(1), gives: window.pace?.gives(store.settings.fps) }; };
  });
  return { b, p };
};

let bad = 0; const ok = (n, v) => { console.log(v ? 'ok  ' : 'FAIL', n); if (!v) bad++; }, { b, p } = await open({ deck: true, chip: true });
for (const told of [60, 0]) for (const room of [2, 3]) for (const [name, every, len, c, g] of [['25 ms of game, 0.3 s each second', 1000, 300, 25, 7], ['the same each 3 seconds', 3000, 300, 25, 7], ['24 ms of graphics, 0.5 s each 2 seconds', 2000, 500, 4, 24], ['60 ms once each 1.5 seconds', 1500, 20, 60, 7]]) {
  const s = await p.evaluate(([told, room, every, len, c, g]) => { store.settings.fps = 60; ui.apply('fps'); TELL({ hz: 90, limit: 7 }); TELL({ hz: told, limit: told }); game.state = 'play'; const hot = t => t > 10000 && t < 70000 && t % every < len; const q = sim({ ticks: 90, shows: 60, room, T: 110000, gpu: t => hot(t) ? g : 7, cpu: t => hot(t) ? c : 4 }); return stat(q.shown.filter(s => s.pop > 72000), q.D); }, [told, room, every, len, c, g]);
  ok(`${told ? 'rate known  ' : 'rate unknown'}, room for ${room}, ${name}: afterwards ${s.fps} a second, ${s.wait} ms from drawing to seeing`, s.wait < 36 && s.fps > 59.5);
}
await b.close();
for (const need of [12, 16, 22]) { const { b, p } = await open({ deck: true, chip: true }), s = await p.evaluate(need => { store.settings.fps = 60; ui.apply('fps'); TELL({ hz: 60, limit: 60 }); game.state = 'play'; const px0 = R.w / innerWidth, q = sim({ ticks: 90, shows: 60, room: 3, T: 60000, gpu: (t, px) => need * (t > 20000 && t < 50000 ? 1.6 : 1) * (px / px0) ** 2, cpu: () => 4 }); return stat(q.shown.filter(s => s.pop > 30000 && s.pop < 50000), q.D); }, need); ok(`graphics of ${need} ms, 1.6 times that in a fight: ${s.fps} a second at ${s.px} of the sharpness`, s.fps > 52); await b.close(); }
console.log(bad ? `fight: ${bad} failed` : 'fight: all good'); process.exit(bad ? 1 : 0);
