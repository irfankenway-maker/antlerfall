// The Steam Deck and Linux build: one full-screen window around the same game, with its files inside.
const { app, BrowserWindow, Menu, ipcMain, net, powerMonitor, powerSaveBlocker, protocol, session } = require('electron');
const update = require('./update.cjs'), { dress } = require('./art.cjs'), screen_ = require('./screen.cjs'), path = require('node:path'), { pathToFileURL } = require('node:url');
const ROOT = path.join(__dirname, 'app'), HOME = 'game://play/', window_ = process.argv.includes('--window');
// Gamescope and the desktop both serve X11. The Deck's graphics driver is fine, so never fall back to software for being "unknown".
for (const [k, v] of [['ozone-platform', 'x11'], ['ignore-gpu-blocklist'], ['enable-gpu-rasterization'], ['autoplay-policy', 'no-user-gesture-required'], ['disable-renderer-backgrounding'], ['disable-component-update'], ['force-device-scale-factor', '1']]) app.commandLine.appendSwitch(k, v);
protocol.registerSchemesAsPrivileged([{ scheme: 'game', privileges: { standard: true, secure: true, supportFetchAPI: true, stream: true } }]);
if (!app.requestSingleInstanceLock()) app.quit();
app.whenReady().then(() => {
  Menu.setApplicationMenu(null); powerSaveBlocker.start('prevent-display-sleep');
  protocol.handle('game', (req) => { const p = decodeURIComponent(new URL(req.url).pathname), f = path.normalize(path.join(ROOT, p === '/' ? 'index.html' : p)); return f.startsWith(ROOT + path.sep) ? net.fetch(pathToFileURL(f).toString()) : new Response('', { status: 404 }); });
  session.defaultSession.setSpellCheckerDictionaryDownloadURL('game://none/'); session.defaultSession.setSpellCheckerLanguages([]); session.defaultSession.setPermissionRequestHandler((_, what, done) => done(['pointerLock', 'fullscreen'].includes(what)));
  const w = new BrowserWindow({ width: 1280, height: 800, fullscreen: !window_, backgroundColor: '#04090b', icon: path.join(ROOT, 'icon-512.png'), webPreferences: { preload: path.join(__dirname, 'preload.cjs'), additionalArguments: [`--game-version=${app.getVersion()}`], contextIsolation: true, sandbox: true, backgroundThrottling: false, spellcheck: false } });
  w.webContents.setWindowOpenHandler(() => ({ action: 'deny' })); w.webContents.on('will-navigate', (e, url) => { if (!url.startsWith(HOME)) e.preventDefault(); });

  ipcMain.on('quit', () => app.quit()); ipcMain.on('restart', update.restart);
  const rest = (on) => { if (!w.isDestroyed()) w.webContents.send('sleep', on); }; powerMonitor.on('suspend', () => rest(true)); powerMonitor.on('resume', () => rest(false)); w.on('blur', () => rest(true)); w.on('focus', () => rest(false));   // the page never counts as hidden here, so say when it is
  let news = null; update.watch((u) => { news = u; if (!w.isDestroyed()) w.webContents.send('update', u); }); w.webContents.on('did-finish-load', () => news && w.webContents.send('update', news));
  let beat = null; screen_.watch((s) => { beat = s; if (!w.isDestroyed()) w.webContents.send('screen', s); }); w.webContents.on('did-finish-load', () => beat && w.webContents.send('screen', beat));   // what the Deck's screen really does
  w.webContents.on('render-process-gone', (_, d) => { if (d.reason !== 'clean-exit') w.reload(); });
  w.loadURL(HOME + (process.env.AF_QUERY || ''));
  dress({ pictures: path.join(__dirname, 'art'), word: 'antlerfall', data: app.getPath('userData') });   // its own pictures in the Steam library
});
app.on('window-all-closed', () => app.quit());
