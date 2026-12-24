// Everything the game remembers on this device.
const KEY = 'antlerfall', DEF = { settings: { level: 'hunter', fps: 60, quality: 'auto', sound: .9, music: .6, shake: 1, numbers: 'big', buzz: true, showFps: false, size: 1, layout: {}, pad: {}, keys: {} }, best: {}, run: null, taught: 0 };
const copy = o => JSON.parse(JSON.stringify(o)); let saved = {}; try { saved = JSON.parse(localStorage.getItem(KEY)) || {}; } catch { }
export const store = { ...copy(DEF), ...saved, settings: { ...copy(DEF.settings), ...saved.settings } };
export const save = () => { try { localStorage.setItem(KEY, JSON.stringify(store)); } catch { } };
export const resetProgress = () => { store.best = {}; store.run = null; store.taught = 0; save(); };
