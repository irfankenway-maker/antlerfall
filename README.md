# Antlerfall

A dark fantasy action role-playing game in real 3D, seen from above, for the phone browser, the Steam Deck and the desktop. Wystan the Thornblade walks a drowned land of eight glades, wakes sleeping packs and named beasts, levels up, finds gear and relics that change his skills, grows a thorn tree of 37 nodes with three saved shapes, and goes one depth deeper each time the Old Herald or the Drowned Stag King falls. Every depth offers two roads, each with its own land, light and twist.

- `src/` the game (three.js, own renderer, no engine)
- `tools/` makes every model (`make_beasts.py`, `make_hero.py`, `make_props.py`) and every sound (`sound.py`) from code
- `npm run dev` to work on it, `npm run build` to release. Raise `version` in `package.json` for every release, or the update notice will not appear.
- `?manual` in the address stops the clock for tests: `tick(1/60)` moves time, `draw()` draws.

## Story, voices and the companion (0.4.0)
- `src/tale.js` holds the story: who says what and when, the two lords, the hidden voices. `src/lines.json` and `src/assets/voice` are written by `tools/voice.py` (free Kokoro voices); change a line there and run it again.
- `src/friend.js` is Maud the Bellwarden. Her model comes from `tools/friend.py`; build it with `PYTHONPATH=tools python tools/make_friend.py`.
- The opening and the ending are played in the real land by `opening()` and `finale()` in `src/game.js`.
