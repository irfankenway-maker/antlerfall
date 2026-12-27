// Everything the game remembers on this device.
const KEY = 'antlerfall', DEF = { settings: { level: 'hunter', fps: 60, quality: 'auto', sound: .9, music: .6, voice: .9, friend: true, words: true, shake: 1, nums: 'all', crush: false, buzz: true, showFps: false, size: 1, layout: {}, pad: {}, keys: {} }, chars: {}, run: null, taught: 0 };
const copy = o => JSON.parse(JSON.stringify(o)); let saved = {}; try { saved = JSON.parse(localStorage.getItem(KEY)) || {}; } catch { }
export const store = { ...copy(DEF), ...saved, settings: { ...copy(DEF.settings), ...saved.settings } };
if (store.run && !store.run.seed) { store.run = null; store.taught = 0; store.settings.layout = {}; } if (!saved.chars) { store.taught = 0; store.settings.layout = {}; } // hunts from before the open land
export const returning = !!saved.settings; // somebody has played here before
export const save = () => { try { localStorage.setItem(KEY, JSON.stringify(store)); } catch { } };
export const resetProgress = () => { store.chars = {}; store.run = null; store.taught = 0; store.hints = []; save(); };
