// What changed, version by version, newest first, in the player's words. Add an entry here for every release: tests/notes.test.mjs fails when the version in package.json has none.
// kinds: new (something to see or do), better (it was there and got better), fixed (it was wrong)
export const NOTES = [
  { v: '0.9.0', on: '27 December 2026', name: 'Written on the bark', lines: [
    ['new', 'This page. It tells what each update brought, back to the first, and the title shows a small light when there is something new to read.'],
    ['new', 'Open it from the title, or from the version number in Settings, even in the middle of a hunt.'],
    ['better', 'The title is tidier, and fits the screen whatever is waiting on it.'],
  ] },
  { v: '0.8.7', on: '25 December 2026', name: 'A steadier hand', lines: [
    ['fixed', 'With a frame limit on, in the game or on the Steam Deck, movement is even and the forest stays sharp.'],
    ['fixed', 'Long, heavy fights no longer leave the controls slower afterwards.'],
    ['better', 'On phones the picture stays smooth, and only gets sharper when there is room for it.'],
    ['new', 'Settings says what the frame limit you chose really gives on your screen.'],
  ] },
  { v: '0.8.3', on: '25 December 2026', name: 'On the Steam Deck', lines: [
    ['new', 'Antlerfall runs on the Steam Deck, full screen and made for the controller. It fetches its own updates.'],
    ['new', 'The game pauses by itself when the Deck goes to sleep.'],
    ['fixed', 'Better gear no longer tears holes in the hunter who wears it.'],
  ] },
  { v: '0.8.2', on: '25 December 2026', name: 'A clearer fight', lines: [
    ['better', 'Damage numbers look for a free place and no longer pile up. The big ones win.'],
    ['better', 'Large packs are much lighter to draw, and glow less.'],
    ['better', 'You can see your hunter through a lord, a named beast or a bear that stands in the way.'],
    ['better', 'The first road is calmer, and hints come one at a time.'],
  ] },
  { v: '0.8.0', on: '25 December 2026', name: 'The Bellwarden', lines: [
    ['new', 'Maud can lead the hunt. Once you have met her, choose her on the title or in Lanternrest. In Free Play she is always there.'],
    ['new', 'Five skills of her own: slow, heavy blows with a church bell on a chain.'],
    ['new', 'Level, gear and story are shared. She and Wystan each keep three thorn trees.'],
  ] },
  { v: '0.7.0', on: '25 December 2026', name: 'The White Reach', lines: [
    ['new', 'A second land, out on the ice. From depth 2 a third road leads there.'],
    ['new', 'Drift stoats dig under the snow and come up beneath you. The Rootsnare pulls them out.'],
    ['new', 'A new great lord, the Hoarmother, waits at the end of the ice.'],
  ] },
  { v: '0.6.0', on: '25 December 2026', name: 'The halls below', lines: [
    ['new', 'Under every road lies a hall: seven rooms, a warden and a treasure room. You can leave halfway and come back.'],
    ['new', 'Two new beasts: the moss bear, and the Caller, whose song protects its pack until you hit it.'],
    ['new', 'Old stones along the road give a blessing for 45 seconds.'],
  ] },
  { v: '0.5.0', on: '25 December 2026', name: 'Lanternrest', lines: [
    ['new', 'A village to come home to between hunts. It grows brighter with every depth you win.'],
    ['new', 'Nine lost people wait in cages on the roads. Free them and they move in.'],
    ['new', 'Spend amber: Hild strengthens your gear, Nan sells unknown finds, Ysolt brews better flasks.'],
  ] },
  { v: '0.4.0', on: '25 December 2026', name: 'A voice in the reeds', lines: [
    ['new', 'A story over six depths, with an opening, an ending and spoken lines.'],
    ['new', 'Maud the Bellwarden fights at your side. You can switch her off in Settings.'],
    ['new', 'Twelve hidden voices to find along the way.'],
  ] },
  { v: '0.3.0', on: '25 December 2026', name: 'The thorn tree', lines: [
    ['new', 'A tree of 37 thorns that change how your skills work. Move the points whenever you like, and keep three shapes.'],
    ['new', 'Two roads to choose from at every depth, each with its own light and its own trial.'],
    ['new', 'The Drowned Stag King.'],
    ['new', 'Better gear shows on your hunter.'],
  ] },
  { v: '0.2.0', on: '25 December 2026', name: 'An open land', lines: [
    ['new', 'Eight glades to roam, with sleeping packs, named beasts and coffers. Before, beasts came in waves.'],
    ['new', 'Levels, six places for gear, and relics that change a skill.'],
    ['better', 'Heavier blows, and smooth, sharp damage numbers.'],
  ] },
  { v: '0.1.0', on: '24 December 2026', name: 'The first clearing', lines: [
    ['new', 'Wystan the Thornblade, five skills and the Old Herald.'],
  ] },
];
const num = v => v.split('.').reduce((a, n) => a * 1000 + +n, 0);
// How many entries came after the version last read.
export const unread = (seen, L = NOTES) => (seen ? L.filter(n => num(n.v) > num(seen)).length : 0);
