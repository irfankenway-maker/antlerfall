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

## Lanternrest, the village (0.5.0)
- `src/village.js`: who lives there, prices, lanterns, talking, the cages on the road. `src/land.js` holds its decks and walkways (depth `HOME`).
- One of nine lost people waits in a cage on each road. Free them and they move to the village.
- One lantern on the water burns for every depth won, forty in all; the whole village grows brighter with them and with the people home.
- Amber drops from breaking gear, named beasts, lords, coffers and freed people. Hild strengthens each of the six places you wear gear (kept when gear changes, `char.smith`) and raises old finds to your level, Nan sells unknown finds, Ysolt brews for good, Tam rows to the next road.
- Models: `tools/folk.py`, `tools/village.py` (run `make_folk.py`, `make_village.py`).

## 0.6.0: the halls below
- `src/halls.js` builds the rooms under a road; `land.js` lays them out (`dig`) when the seed is at or below `HALL`. A hall is its own hunt (`run.hall`) that carries the road it came from in `run.up`; leaving halfway keeps it in `road.down`.
- `src/wayside.js`: the stair down, the light up, and the old stones with their 45 second blessings (`hero.bless`).
- New beasts: `bear` (attack `maul`) and `caller` (attack `sing`: its pack takes half damage, any hit breaks the song). The warden of a hall is a large bear; its room shuts with roots, and a pillar it charges into stuns it (`game.post`).
- `run.part` counts the dead of packs that are not finished, so walking in and out never brings them back.
- Models: `tools/vault.py`, `tools/beasts.py`; sounds `song`, `door`, `bless` in `tools/sound.py`; lines `u1` to `u10` in `tools/voice.py`.

## 0.7.0: the White Reach
- A second land: from depth 2 a third road goes out over the ice (`run.land >= ICE`, `land.ice`). Three skies (`aurora`, `gold`, `white` in `world.js`), models from `tools/ice.py`.
- `stoat` in `beasts.js`: `dive`, `under`, `burst`. While buried it has `hid` (and `far`), so it can't be drawn, targeted or hit, but still counts as awake. The Rootsnare pulls it out. `token()` limits how many dig at once.
- `mother`, the Hoarmother: `rift` (three lanes), `gale` (a cone that stops turning before it blows, at most five bites) and falling ice. `LORD(kind)` is true for both great lords.
- Winning an ice road raises `char.off`, so the depth goes up and the wood's story waits where it was.

## 0.9.0: patch notes in the game

- `src/notes.js` holds what changed, version by version, in the player's words. **Every release needs an entry there**; `tests/notes.test.mjs` fails without one.
- The page "What's new" opens from the title and from the version number in Settings. `store.read` is the last version somebody has read up to; it decides the small light on the title.
- Settings, What's new and Quit are a light row under the title's main choices, so the title fits at 740x360 up to the Deck with everything on it.

## 0.8.7: nor after a long fight

- 0.2 s after a busy moment `Pace` leaves out two pictures (`heat`, `owe`), so what piled up behind it doesn't stay as delay; and it never listens again while the game itself is too slow, so `Sharp` can act.
- `CHROME=/path node scripts/fight.mjs` plays the built game through a minute of busy moments and a too heavy fight on a pretend Deck.

## 0.8.6: no delay left behind

- After a busy moment the row of finished pictures is full and refreshes come late. Where a limiter was found but the Deck's rate can't be read, `Pace` now listens again too, first after 3 s and then ever less (`lull`), so the delay goes away. A limiter found before is kept while pictures come no faster than it.
- `Sharp` takes a raise back at once when pictures get late (`up`), so phones no longer sharpen until they stutter. It judges by the rate really drawn, also at a limit of 30 on a 45 Hz screen.
- Only phones and tablets by name never look for a limiter: a Deck's own browser may report touch. On a Deck that can't tell its rate, one is looked for again in play (`seek`).

## 0.8.5: phones and a limit of 30

- `evenly()` never goes below 28 a second (30 on a 45 Hz screen was 22), and phones never look for a limiter outside (`new Pace({ out: false })`): a slowish picture on a 120 Hz phone looked like one.

## 0.8.4: even pictures under a frame limit

- **`src/pace.js`** (shared with Cold Entry): `Pace` decides which refresh gets a picture, so each stays equally long on the screen, and hands the game even time steps; `Sharp` lowers the resolution only when the graphics chip is late, never because of a limit; `src/gauge.js` times that chip.
- **On the Deck** `desktop/screen.cjs` reads the true refresh rate and limit that gamescope writes on X display :0. The browser is never told when the Deck's limit turns an OLED screen from 90 down to 60.
- 60 on a 90 Hz screen is an even 45, and Settings says so.
- **Without a chip timer** (many phones) a limiter is never guessed at: a slow graphics chip looks exactly the same. On the Deck a limit below the screen's rate is looked for again until it is found, and a full row of waiting pictures is emptied by listening again.
- The odds of a beast's attack, the cloak and the water's ripples no longer depend on the frame rate.
- `node scripts/rate.mjs [url]` plays the real loop through 16 pairs of screen and limiter; `node --test tests/pace.test.mjs` tests the parts.

## 0.8.3: the Steam Deck file

- **`desktop/`** is one full-screen Electron window around the same built game. `update.cjs` looks at the latest GitHub release, fetches a newer file beside the running one, checks its sha256 and swaps it in; the next start (or "Update now") is the new version. `art.cjs` puts the four pictures of `desktop/art/` into the Steam library.
- **A release** is: raise the version in package.json, package-lock.json, desktop/package.json and desktop/package-lock.json, then publish a GitHub release `vX.Y.Z`. The workflow builds and attaches `Antlerfall-SteamDeck.AppImage`.
- **In the page** `window.deck` is there only on the Deck: controller first, no touch or keyboard rows in Settings, Quit on the title, sound from the start, a pause when the Deck sleeps or another window comes up.
- `node scripts/steam.mjs` redraws the Steam pictures (needs `npx vite`); `node scripts/deck.mjs FILE FOLDER` plays the finished file with a made-up controller, listens for sound, and tests an update with `AF_FEED`.
- Also: gear of a new rarity no longer borrows the old model's triangles (a fault of 0.8.2).

## 0.8.2: a lighter, clearer fight

- `lighten()` in `assets.js` builds a second, short index for big models; the shadow pass in `render.js` uses it. Trees use a merged index everywhere. Beasts outside the view are not drawn (`Crowd.draw`).
- Damage numbers look for a free place, small ones give way to newer ones, big ones move up. Names of finds fade while beasts are close.
- Less glow in crowds; lords keep their own colours when marked.

## 0.8.1: a clearer first road

- A leader hidden behind a lord, a named beast or a bear shows through it as a pale (Wystan) or gold (Maud) shape: `through()` in `hero.js`.
- Hints (`hints()` in `ui.js`) show the newest thing first, one at a time, never over a banner, and give up after a few seconds. What was learnt is in `store.hints`.
- First road: no named beast in the Bent Wood, Maud waits for level 2 and a quiet moment.
- The boss camera never lets the leader slide under the life bar; loot names put the rarest first and keep clear of the corners.

## 0.8.0: the Bellwarden

- **Maud can lead** (`src/bellwarden.js`). Once she has been met she can be chosen on the title or from the menu in Lanternrest, and always in Free Play. `game.cast()` swaps the two bodies: whoever does not lead walks beside the leader. Level, gear and story are shared; each has their own three tree shapes (`char.alt`).
- **Her skills** sit in the same five places as his, so every relic and tree power works for both: Church bell, Shoulder In, Long Swing, Steeplefall, Last Toll. Blows land when the bell reaches a beast, not all at once.
- **Words**: `words()` retells names and texts for her; `SAY` holds the sentences where changing a word is not enough.
- **Voices**: `tale.here()` keeps a line quiet when the one who says it is not in the land.
- **Model**: `tools/friend.py` draws body, head, mantle and bell apart, four of each by rarity. The face is a second, finer mesh laid into the head.
- The opening and the ending are always Wystan's.
