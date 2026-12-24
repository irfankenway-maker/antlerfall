# Antlerfall

A dark fantasy action game in real 3D for the phone browser, the Steam Deck and the desktop. Stage 1: one flooded clearing, Wystan the Thornblade, four skills, three kinds of beast, seven hunts and an endless one.

- `src/` the game (three.js, own renderer, no engine)
- `tools/` makes every model (`make_beasts.py`, `make_hero.py`, `make_props.py`) and every sound (`sound.py`) from code
- `npm run dev` to work on it, `npm run build` to release. Raise `version` in `package.json` for every release, or the update notice will not appear.
- `?manual` in the address stops the clock for tests: `tick(1/60)` moves time, `draw()` draws.
