const { contextBridge, ipcRenderer } = require('electron');
let last = null, told = () => {}; ipcRenderer.on('update', (_, u) => { last = u; told(u); });
let beat = null, seen = () => {}; ipcRenderer.on('screen', (_, s) => { beat = s; seen(s); });
contextBridge.exposeInMainWorld('deck', { quit: () => ipcRenderer.send('quit'), update: () => ipcRenderer.send('restart'), onScreen: (f) => { seen = f; if (beat) f(beat); }, onSleep: (f) => ipcRenderer.on('sleep', (_, on) => f(on)), onUpdate: (f) => { told = f; f(last); }, version: process.argv.find((a) => a.startsWith('--game-version='))?.slice(15) || '' });
