# Antlerfall

A dark fantasy action role-playing game in real 3D, seen from above, for the phone browser, the Steam Deck and the desktop. Wystan the Thornblade walks a drowned land of eight glades, wakes sleeping packs and named beasts, levels up, finds gear and relics that change his skills, grows a thorn tree of 37 nodes with three saved shapes, and goes one depth deeper each time the Old Herald or the Drowned Stag King falls. Every depth offers two roads, each with its own land, light and twist.

- `src/` the game (three.js, own renderer, no engine)
- `tools/` makes every model (`make_beasts.py`, `make_hero.py`, `make_props.py`) and every sound (`sound.py`) from code
- `npm run dev` to work on it, `npm run build` to release. Raise `version` in `package.json` for every release, or the update notice will not appear.
- `?manual` in the address stops the clock for tests: `tick(1/60)` moves time, `draw()` draws.
