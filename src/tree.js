// The thorn tree: a point for every level, moved freely whenever he likes. Five limbs, one for each skill, and the trunk that carries them.
// add: what each point adds (n = points in it). A node without add is a power: one point, and a skill works differently.
const L = {
  cut: ['Twin blades', [
    ['c1', 'Keen Edge', 3, n => `Your cuts hit ${8 * n}% harder.`, n => ({ cut: 8 * n })],
    ['c2', 'Quick Hands', 3, n => `You attack ${5 * n}% faster.`, n => ({ as: 5 * n })], ['c3', 'Heavy Hands', 3, n => `The third cut hits ${16 * n}% harder.`, n => ({ third: 16 * n })],
    ['quills', 'Thrown Thorns', 1, () => 'Every third cut throws five thorns that pierce and mark whatever they pass through.'], ['quake', 'Split Ground', 1, () => 'Every third cut cracks the ground and throws small beasts into the air all around you.'],
    ['reap', 'The Harvest', 1, () => 'Cuts on a beast with five or more marks are always critical.']]],
  step: ['Briar Step', [
    ['s1', 'Light Feet', 3, n => `Briar Step returns ${8 * n}% sooner.`, n => ({ stepcd: 8 * n })],
    ['s2', 'Passing Blades', 3, n => `Briar Step hits ${40 * n}% harder.`, n => ({ step: 40 * n })], ['s3', 'Thick Bark', 3, n => `+${6 * n} armour.`, n => ({ arm: 6 * n })],
    ['wake', 'Briar Wake', 1, () => 'Your path sprouts a hedge that cuts and holds the beasts that touch it.'], ['scent', 'Blood Scent', 1, () => 'A kill within two seconds of a step gives the step back at once.'],
    ['redstep', 'Red Shadow', 1, () => 'Stepping through a beast with four or more marks bursts them.']]],
  bloom: ['Red Bloom', [
    ['b1', 'Deep Red', 3, n => `Red Bloom hits ${10 * n}% harder.`, n => ({ bloom: 10 * n })],
    ['b2', 'Early Spring', 3, n => `Red Bloom returns ${8 * n}% sooner.`, n => ({ bloomcd: 8 * n })], ['b3', 'Bitter Fruit', 3, n => `Each beast you bloom gives ${1.5 * n} more sap.`, n => ({ bloomsap: 1.5 * n })],
    ['seeds', 'Scattered Seeds', 1, () => 'Every burst leaves a mark on the beasts it touches.'], ['fury', 'Red Fury', 1, () => 'After a bloom of ten marks or more, you hit 30% harder for five seconds.'],
    ['wood', 'The Whole Wood', 1, () => 'A bloom of forty marks or more finishes every common beast in sight that is under a third of its life.']]],
  turn: ['Reaping Turn', [
    ['t1', 'Strong Arms', 3, n => `Reaping Turn hits ${10 * n}% harder.`, n => ({ turn: 10 * n })],
    ['t2', 'Long Breath', 3, n => `Reaping Turn costs ${9 * n}% less sap.`, n => ({ turncost: 9 * n })], ['t3', 'Wide Arc', 3, n => `Reaping Turn reaches ${6 * n}% further.`, n => ({ wide: 6 * n })],
    ['wind', 'Red Wind', 1, () => 'While you turn, thorns fly outward from the blades.'], ['iron', 'Iron Thorns', 1, () => 'While you turn you take 40% less harm.'],
    ['last', 'Last Turn', 1, () => 'Letting go hurls everything away. The longer the turn, the harder it hits.']]],
  snare: ['Rootsnare', [
    ['n1', 'Thick Roots', 3, n => `Rootsnare hits ${45 * n}% harder.`, n => ({ snare: 45 * n })],
    ['n2', 'Patient Roots', 3, n => `Rootsnare holds ${(.5 * n).toFixed(1)} seconds longer.`, n => ({ hold: .5 * n })], ['n3', 'Spreading Roots', 3, n => `Rootsnare reaches ${7 * n}% wider.`, n => ({ spread: 7 * n })],
    ['strangle', 'Strangle', 1, () => 'Held beasts are hurt twice a second and gain a mark each second.'], ['hungry', 'Hungry Soil', 1, () => 'Rootsnare drags every beast it holds into one heap.'],
    ['grove', 'The Grove', 1, () => 'Catch six or more and half the wait and all of the sap come back.']]],
};
const TRUNK = [
  ['h1', 'Heartwood', 5, n => `+${9 * n} life.`, n => ({ life: 9 * n })], ['h2', 'Old Bark', 5, n => `+${7 * n} armour.`, n => ({ arm: 7 * n })], ['h3', 'Long Stride', 3, n => `You walk ${4 * n}% faster.`, n => ({ ms: 4 * n })], ['h4', 'Keen Nose', 3, n => `${10 * n}% better finds.`, n => ({ luck: 10 * n })],
  ['deepcup', 'Deep Cup', 1, () => 'You carry two more draughts of red water.'], ['again', 'Not Yet', 1, () => 'Once in every land, a killing blow leaves you standing with half your life.'],
  ['root', 'The Deep Root', 99, n => `Everything you do hits ${2 * n}% harder. It has no end.`, n => ({ dmg: 2 * n })],
];
export const NODES = {}, LIMB = L, LIMBS = Object.keys(L);
// where they grow: x 0..1 across, y 0 (ground) .. 1 (crown)
LIMBS.forEach((k, i) => { const cx = .125 + i * .1875, lean = (i - 2) * .006, dip = -.045 * Math.abs(i - 2), at = [[0, .3], [-.044, .49], [.044, .49], [-.046, .695], [.046, .695], [0, .9]], from = [[], [0], [0], [1, 2], [1, 2], [3, 4]]; L[k][1].forEach(([id, name, max, text, add], j) => { NODES[id] = { id, limb: k, name, max, text, add, power: !add, x: cx + at[j][0] + lean * j, y: at[j][1] + dip, from: from[j].map(q => L[k][1][q][0]) }; }); });
TRUNK.forEach(([id, name, max, text, add], j) => { NODES[id] = { id, limb: 'trunk', name, max, text, add, power: !add, x: [.2, .35, .65, .8, .94, .06, .5][j], y: [.1, .07, .07, .1, .1, .1, .04][j], from: [] }; });
export const limbName = k => k === 'trunk' ? 'The trunk' : L[k][0];
export const own = c => (c.trees ||= [{}, {}, {}])[c.tree ||= 0];
export const spent = t => Object.values(t).reduce((a, b) => a + b, 0);
export const points = (c, free) => (free ? 200 : c.lv - 1) - spent(own(c));
// what a node asks for: something beneath it, and enough points spread through its limb (or a grown Heartwood, for the powers of the trunk)
export const ask = (t, id) => { const n = NODES[id]; if (id === 'again') return ['h1', 3, t.h1 || 0]; if (id === 'deepcup') return ['h4', 3, t.h4 || 0]; if (!n.power) return null; const top = n.from.some(q => NODES[q].power), under = Object.values(NODES).filter(q => q.limb === n.limb && q.id !== id && (top || !q.power)); return [n.limb, top ? 9 : 5, under.reduce((a, q) => a + (t[q.id] || 0), 0)]; };
export const reach = (t, id) => { const n = NODES[id], a = ask(t, id); return (!n.from.length || n.from.some(q => t[q])) && (!a || a[2] >= a[1]); };
export const canGrow = (c, id, free) => { const t = own(c); return points(c, free) > 0 && (t[id] || 0) < NODES[id].max && reach(t, id); };
export const canCut = (c, id) => { const t = own(c); if (!t[id]) return false; const u = { ...t }; if (--u[id] < 1) delete u[id]; return Object.keys(u).every(k => reach(u, k)); };
export function grow(c, id, d) { const t = own(c); t[id] = (t[id] || 0) + d; if (t[id] <= 0) delete t[id]; }
export function growAll(c) { const t = own(c); for (const id in NODES) t[id] = id === 'root' ? 10 : NODES[id].max; }
