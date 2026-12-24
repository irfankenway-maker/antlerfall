import './style.css';
import { loadPack } from './assets.js'; import { Renderer } from './render.js'; import { World } from './world.js'; import { HeroBody } from './hero.js'; import { FX } from './fx.js'; import { Crowd } from './beasts.js'; import { Game } from './game.js'; import { Input } from './input.js'; import { Audio } from './audio.js'; import { UI } from './ui.js'; import { store } from './store.js';
import beastsUrl from './assets/models/beasts.bin?url'; import heroUrl from './assets/models/hero.bin?url'; import propsUrl from './assets/models/props.bin?url';
const $ = id => document.getElementById(id), S = store.settings, boot = $('boot'), prog = p => boot.style.setProperty('--p', p), Q = new URLSearchParams(location.search);
async function main() {
  const packs = []; let got = 0; await Promise.all([[beastsUrl, 0], [heroUrl, 1], [propsUrl, 2]].map(async ([u, i]) => { packs[i] = await loadPack(u); prog(.1 + .2 * ++got); }).concat(document.fonts.load('600 40px Got'), document.fonts.load('500 40px Got'), document.fonts.load('500 17px Grenze')));
  const R = new Renderer($('c')), world = new World(R.scene, packs[2], R), fx = new FX(R.scene, packs[2], world), crowd = new Crowd(R.scene, packs[0]), body = new HeroBody(R.scene, packs[1]), audio = new Audio(S), mobile = matchMedia('(pointer:coarse)').matches; prog(.8);
  const ui = new UI($('ui'), { audio }), input = new Input(S, ui), game = new Game({ input, audio, ui, fx, world, crowd, body, r: R, cam: R.cam, settings: S, mkGhost: () => new HeroBody(R.scene, packs[1], true) }); ui.game = input.game = game; ui.input = input;
  // picture quality: the resolution follows the device's speed when set to Auto
  const auto = { n: 0, t: 0, cap: 1, good: 0 }, quality = q => { const v = q === 'auto' ? (mobile ? 'medium' : 'high') : q; R.scale = 1; auto.cap = 1; auto.n = auto.t = auto.good = 0; R.setQuality(v); world.setQuality(v); R.resize(); };
  ui.apply = k => { if (k === 'quality') quality(S.quality); if (k === 'sound' || k === 'music') audio.volume(); if (k === 'showFps') $('fps').textContent = ''; }; quality(S.quality); addEventListener('resize', () => R.resize());
  const wake = () => { audio.start(); }; addEventListener('pointerdown', wake); addEventListener('keydown', wake); ui.onbegin = () => { audio.start(); if (mobile && !document.fullscreenElement && !matchMedia('(display-mode:fullscreen),(display-mode:standalone)').matches) document.documentElement.requestFullscreen?.({ navigationUI: 'hide' }).then(() => screen.orientation?.lock?.('landscape').catch(() => { })).catch(() => { }); else if (mobile) screen.orientation?.lock?.('landscape').catch(() => { }); };
  document.addEventListener('visibilitychange', () => { audio.hush(document.hidden); if (document.hidden) ui.pause(); }); let lock; const awake = async () => { try { if (ui.playing && !document.hidden && (!lock || lock.released)) lock = await navigator.wakeLock?.request('screen'); } catch { } }; setInterval(awake, 5000);
  const tick = dt => { input.poll(dt, R.cam); game.update(dt); world.update(dt, (a, b) => R.full(a, b)); ui.frame(game, dt); audio.update(dt, game.intensity || 0, game.state === 'play' ? 'fight' : game.state === 'title' ? 'title' : 'quiet'); }, draw = () => { R.resize(); R.render(game.focus); };
  let last = performance.now(), due = 0, fT = 0, fN = 0; const manual = Q.has('manual');
  const loop = now => {
    requestAnimationFrame(loop); const step = 1000 / S.fps; if (now < due - 1.5) return; due = Math.max(due + step, now - step + 1.5); const raw = (now - last) / 1000; last = now; if (raw <= 0) return; tick(Math.min(raw, .1)); draw();
    fT += raw; fN++; if (fT > .5) { if (S.showFps) $('fps').textContent = `${Math.round(fN / fT)} fps`; fT = fN = 0; }
    if (S.quality === 'auto' && raw < .25 && !document.hidden) { auto.t += raw; if (++auto.n === 50) { const ms = auto.t * 20, want = Math.max(step, 16.6); if (ms > want * 1.16 && R.scale > .55) { auto.cap = R.scale * .97; R.scale = Math.max(.55, R.scale * (ms > want * 1.5 ? .8 : .9)); auto.good = 0; } else if (ms < want * 1.05 && R.scale < auto.cap - .04 && ++auto.good > 8) { R.scale = Math.min(auto.cap, R.scale * 1.06); auto.good = 0; } auto.n = auto.t = 0; } }
  };
  game.toTitle(); ui.mode(input.mode); ui.title(); tick(.016); if (manual) R.setQuality(Q.get('q') || 'medium'); R.resize(); draw(); prog(1); boot.style.opacity = 0; setTimeout(() => boot.remove(), 800);
  Object.assign(window, { game, R, ui, input, audio, fx, world, crowd, store, tick, draw, ready: 1 }); if (!manual) requestAnimationFrame(loop);
  // new versions
  const check = async () => { try { const { version } = await (await fetch('/version.json', { cache: 'no-store' })).json(); if (version && version !== __VERSION__) ui.fresh(version); } catch { } }; check(); setInterval(check, 240000); document.addEventListener('visibilitychange', () => { if (!document.hidden) check(); });
  ui.update = async () => { try { const r = await navigator.serviceWorker?.getRegistration(); await r?.update(); for (const k of await caches.keys()) if (k.startsWith('antlerfall-')) await caches.delete(k); } catch { } location.reload(); };
  if ('serviceWorker' in navigator && import.meta.env.PROD) navigator.serviceWorker.register('/sw.js').catch(() => { });
}
main().catch(e => { console.error(e); boot.innerHTML = '<p style="font:17px Georgia,serif;color:#ece2cc;max-width:24em;padding:20px;text-align:center">Antlerfall could not start on this device. It needs WebGL 2, so an up-to-date Chrome usually fixes it.</p>'; });
