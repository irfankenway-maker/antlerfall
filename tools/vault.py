"""The halls under the drowned kingdom, the way down to them, and the wayside stones."""
import numpy as np
from sdf import Model, noise, fbm, rot, hexc
from props import _blocks, mossy
ST, ST2, ST3, DK, IRON, GOLD = '#6d7678', '#535d61', '#3d4549', '#2a2622', '#2c2f33', '#b98a3e'
def weathered(moss=.35, tide=1.0, col='#4d6350'):
    """stone that has stood under water: a dark tide line, pale salt above it"""
    base = mossy(moss, .45, col, 1.3)
    def paint(v, n, c, e, g, ao):
        dry = (e < .1)[:, None]; k = np.clip((tide - v[:, 1] + .4 * fbm(v, 1.8)) * 1.6, 0, 1)[:, None]; c = np.where(dry, c * (1 - .42 * k) + np.array(hexc('#243a38')) * .3 * k, c); c2, e, g = base(v, n, c, e, g, ao); return np.where(dry, c2, c), e, g
    return paint
def pillar(seed=2, h=6.4, snapped=False):
    rng = np.random.default_rng(seed); m = Model(.03)
    m.box((0, .0, 0), (.86, .24, .86), ST2, None, .02, r=.05); m.box((0, .34, 0), (.7, .14, .7), ST, None, .02, r=.05); m.cyl(0, 0, .46, .62, .62, .55, ST, None, .04)
    n = int(h / .72)
    for i in range(n): # drums, each turned a little
        y = .62 + i * .72; a = rng.uniform(0, 1); tilt = .03 * (i + 1) / n if snapped else 0
        m.cyl(tilt * i, 0, y, y + .7, .47, .455, ST if i % 2 else ST2, None, .015)
        for k in range(10): b = a + k * .6283; m.cone((np.cos(b) * .5 + tilt * i, y + .06, np.sin(b) * .5), (np.cos(b) * .49 + tilt * i, y + .64, np.sin(b) * .49), .055, .055, ST3, None, .03, cut=True)
    if snapped:
        for i in range(7): a = i * .9; m.cone((np.cos(a) * .3, .6 + n * .72 - .1, np.sin(a) * .3), (np.cos(a) * .34, .6 + n * .72 + rng.uniform(.0, .4), np.sin(a) * .34), .16, .05, ST2, None, .03)
    else:
        y = .62 + n * .72; m.cyl(0, 0, y, y + .16, .5, .66, ST, None, .03); m.box((0, y + .3, 0), (.8, .15, .8), ST2, None, .02, r=.05)
        for a in range(4): b = a * 1.5708 + .785; m.cone((np.cos(b) * .5, y - .1, np.sin(b) * .5), (np.cos(b) * .95, y + .42, np.sin(b) * .95), .09, .02, GOLD, None, .03, gloss=.8) # antler tines under the capital
    for j in range(3 if not snapped else 2): P = [(np.cos(j * 2.1 + t * 3.4) * (.56 + .5 * (1 - t) ** 5), -.2 + min(h, 5.4) * t * (1 if j else .7), np.sin(j * 2.1 + t * 3.4) * (.56 + .5 * (1 - t) ** 5)) for t in np.linspace(0, 1, 12)]; m.curve(P, list(np.linspace(.13, .02, 12)), DK, None, .04)
    m.disp = lambda P: .022 * fbm(P, 3.2) - .004; m.paint = weathered(.35, .95); return m
def _arch(m, w, y0, r, rng, col=ST, th=.5, n=11):
    for i in range(n): a = np.pi * (i + .5) / n; pt = 1 + .22 * np.sin(a) ** 3; m.box((np.cos(a) * r, y0 + np.sin(a) * r * pt, 0), (.3, np.pi * r / n * .52, th), col if i % 2 else ST2, None, .02, R=rot(0, 0, a), r=.05)
def bay(seed=4):
    """one bay of the hall wall, six wide: a tall blind arch with a stag carved in it"""
    rng = np.random.default_rng(seed); m = Model(.03); _blocks(m, -3, 3, 5.5, .4, rng, lambda x: 5.2 + .25 * np.sin(x * 2.1 + seed))
    m.box((0, 1.7, .5), (1.28, 1.7, .34), ST3, None, .03, cut=True); m.ell((0, 3.3, .5), (1.28, 1.4, .34), ST3, None, .03, cut=True)
    for sx in (-1, 1): m.cyl(sx * 1.5, .42, -.3, 3.2, .2, .17, ST, None, .02); m.box((sx * 1.5, 3.3, .42), (.28, .12, .28), ST, None, .02, r=.04); m.box((sx * 1.5, .1, .42), (.3, .3, .3), ST2, None, .02, r=.05)
    for i in range(11): a = np.pi * (i + .5) / 11; m.box((np.cos(a) * 1.52, 3.42 + np.sin(a) * 1.5, .42), (.17, .23, .2), ST if i % 2 else ST2, None, .02, R=rot(0, 0, a), r=.04)
    m.cone((0, 1.0, .28), (0, 1.9, .3), .34, .26, ST2, None, .08); m.ell((0, 2.25, .36), (.17, .24, .16), ST, None, .06); m.cone((0, 2.2, .42), (0, 1.98, .56), .1, .06, ST, None, .04) # the carved stag, worn flat
    for s in (-1, 1): m.tube([(.08 * s, 2.44, .36), (.36 * s, 2.8, .34), (.62 * s, 3.2, .32), (.6 * s, 3.62, .3)], [.06, .055, .045, .02], ST, None, .03); m.cone((.36 * s, 2.8, .34), (.24 * s, 3.3, .32), .045, .015, ST, None, .02); m.cone((.55 * s, 3.08, .32), (.86 * s, 3.3, .3), .04, .015, ST, None, .02); m.ell((.07 * s, 2.28, .5), (.032, .032, .03), '#46e6d0', None, .006, em=.9)
    m.box((0, 5.35, .1), (3.02, .14, .56), ST2, None, .02, r=.05)
    for j in range(2): P = [((-2.8 + 5.4 * t) * (1 if j else -1), 5.3 - 2.4 * np.sin(t * 2.4) * (.6 + .4 * j), .5 + .12 * np.sin(t * 9 + j)) for t in np.linspace(0, 1, 12)]; m.curve(P, list(np.linspace(.15, .03, 12)), DK, None, .05)
    m.disp = lambda P: .025 * fbm(P, 3); m.paint = weathered(.3, 1.0); return m
def kerb(seed=6):
    """the broken foot of a wall, three wide, for the sides the eye looks over"""
    rng = np.random.default_rng(seed); m = Model(.03); _blocks(m, -1.5, 1.5, .95, .4, rng, lambda x: .55 + .4 * np.sin(x * 2.3 + 1)); m.disp = lambda P: .03 * fbm(P, 3); m.paint = weathered(.5, .5); return m
def tomb(seed=7):
    rng = np.random.default_rng(seed); m = Model(.03); m.box((0, .12, 0), (.72, .16, 1.3), ST2, None, .02, r=.04); m.box((0, .5, 0), (.56, .3, 1.12), ST3, None, .02, r=.04); m.box((0, .86, 0), (.68, .09, 1.24), ST, None, .02, r=.04)
    for z in (-.8, -.27, .27, .8):
        for s in (-1, 1): m.cyl(.57 * s, z, .26, .78, .07, .07, ST, None, .02)
    m.cone((0, 1.0, .75), (0, 1.02, -.35), .17, .24, ST, None, .06); m.ell((0, 1.06, -.66), (.15, .15, .19), ST, None, .05); m.ell((0, 1.02, .98), (.14, .13, .12), ST, None, .05); m.ell((0, 1.17, -.06), (.17, .06, .13), ST2, None, .03) # someone lies on the lid
    m.cone((0, 1.2, -.12), (0, 1.17, .78), .035, .02, ST2, None, .015); m.box((0, 1.2, -.1), (.17, .025, .03), ST2, None, .01)
    for s in (-1, 1): m.tube([(.08 * s, 1.16, -.78), (.26 * s, 1.2, -1.0), (.42 * s, 1.24, -.96)], [.035, .03, .01], ST2, None, .015)
    m.disp = lambda P: .014 * fbm(P, 4); m.paint = weathered(.4, .5); return m
def brazier():
    m = Model(.03)
    for i in range(3): a = i * 2.094 + .5; m.tube([(np.cos(a) * .42, -.05, np.sin(a) * .42), (np.cos(a) * .16, .55, np.sin(a) * .16), (np.cos(a) * .36, 1.12, np.sin(a) * .36), (np.cos(a) * .58, 1.42, np.sin(a) * .58)], [.045, .04, .04, .012], IRON, None, .02, gloss=.6); m.cone((np.cos(a) * .3, .95, np.sin(a) * .3), (np.cos(a + .5) * .52, 1.3, np.sin(a + .5) * .52), .026, .008, IRON, None, .012, gloss=.6)
    m.ell((0, 1.08, 0), (.38, .24, .38), IRON, None, .03, gloss=.6); m.box((0, 1.36, 0), (.6, .2, .6), IRON, None, .02, cut=True); m.tube([(np.cos(a) * .37, 1.16, np.sin(a) * .37) for a in np.linspace(0, 6.283, 13)], [.035] * 13, GOLD, None, .012, gloss=.8)
    rng = np.random.default_rng(2)
    for i in range(12): a = rng.uniform(0, 6.28); r = rng.uniform(0, .25); m.ell((np.cos(a) * r, 1.16 + rng.uniform(-.02, .06), np.sin(a) * r), (.085, .06, .08), '#ff8a2a' if i % 3 else '#2a1610', None, .015, em=.9 if i % 3 else .1)
    m.disp = lambda P: .006 * noise(P, 14); return m
def way(seed=9):
    """the way down: a stair sunk between two carved harts, with cold light at its foot"""
    rng = np.random.default_rng(seed); m = Model(.03)
    for i in range(7): m.box((0, .3 - i * .3, 1.35 - i * .42), (1.15, .16, .27), ST if i % 2 else ST2, None, .015, r=.04)
    for s in (-1, 1):
        for k in range(6): m.box((s * 1.42, .1 + (k % 2) * .02 + .0, 1.3 - k * .52), (.3, .5, .25), ST if (k + s) % 2 else ST2, None, .015, R=rot(0, rng.uniform(-.04, .04), 0), r=.05)
        for i in range(6): m.box((s * 1.5, .5 + i * .5, -1.45), (.44 + .04 * (i % 2), .24, .44 + .04 * (i % 2)), ST if i % 2 else ST2, None, .015, r=.05)
        m.cone((s * 1.55, .5, 1.42), (s * 1.55, 1.05, 1.36), .26, .19, ST, None, .05); m.ell((s * 1.55, 1.26, 1.44), (.15, .17, .2), ST, None, .05); m.cone((s * 1.55, 1.24, 1.54), (s * 1.55, 1.12, 1.78), .1, .06, ST, None, .03) # kneeling harts
        for q in (-1, 1): m.tube([(s * 1.55 + .07 * q, 1.4, 1.4), (s * 1.55 + .24 * q, 1.66, 1.32), (s * 1.55 + .3 * q, 1.94, 1.38)], [.045, .04, .012], ST2, None, .02); m.ell((s * 1.55 + .085 * q, 1.3, 1.57), (.03, .03, .03), '#5affe0', None, .006, em=1)
    m.box((0, -.6, -1.7), (1.2, 2.6, .2), '#0b1214', None, .02); m.ell((0, -.75, -1.5), (1.05, 1.25, .1), '#1fa996', None, .05, em=.12)
    for i in range(1, 7): m.box((0, .455 - i * .3, 1.35 - i * .42 + .24), (1.08, .02, .03), '#2ec8b4', None, .008, em=.05 + .045 * i)
    for i in range(11): a = np.pi * (i + .5) / 11; m.box((np.cos(a) * 1.5, 3.4 + np.sin(a) * 1.25, -1.45), (.32, .24, .42), ST if i % 2 else ST2, None, .02, R=rot(0, 0, a), r=.05)
    m.ell((0, 4.75, -1.3), (.24, .27, .24), ST, None, .05); m.cone((0, 4.7, -1.2), (0, 4.45, -.95), .15, .08, ST, None, .04) # and one looking down from the arch
    for q in (-1, 1): m.tube([(.12 * q, 4.95, -1.35), (.5 * q, 5.3, -1.4), (.92 * q, 5.42, -1.35), (1.1 * q, 5.85, -1.25)], [.075, .07, .055, .015], ST2, None, .03); m.cone((.5 * q, 5.3, -1.4), (.42 * q, 5.85, -1.4), .05, .015, ST2, None, .02); m.cone((.86 * q, 5.4, -1.36), (1.32 * q, 5.46, -1.2), .045, .015, ST2, None, .02); m.ell((.11 * q, 4.8, -1.08), (.05, .045, .04), '#5affe0', None, .006, em=1)
    for j in range(4): P = [((-2.3 + 4.6 * t) * (1 if j % 2 else -1), .1 + 4.9 * np.sin(np.pi * t) ** .7 * (1 - .06 * j), -1.45 + .5 * np.cos(t * 8 + j * 1.7)) for t in np.linspace(0, 1, 13)]; m.curve(P, list(np.linspace(.2, .06, 13)), DK, None, .06)
    m.disp = lambda P: .025 * fbm(P, 3); m.paint = weathered(.75, .3, '#4f6a3c'); return m
def shrine(seed=3):
    """a wayside stone: roots hold up a heart of light"""
    rng = np.random.default_rng(seed); m = Model(.04); m.cyl(0, 0, -.3, .14, 1.0, .92, ST2, None, .03); m.cyl(0, 0, .1, .3, .72, .66, ST, None, .03)
    for i in range(8): a = i * .785; m.box((np.cos(a) * .82, .15, np.sin(a) * .82), (.05, .03, .09), GOLD, None, .01, R=rot(0, -a, 0), gloss=.8)
    for i in range(6):
        a = i * 1.047; P = [(np.cos(a + t * 1.9) * (.62 - .46 * np.sin(t * 2.1) + .5 * max(t - .6, 0) * 1.7), .05 + 1.75 * t, np.sin(a + t * 1.9) * (.62 - .46 * np.sin(t * 2.1) + .5 * max(t - .6, 0) * 1.7)) for t in np.linspace(0, 1, 11)]; m.curve(P, list(np.linspace(.13, .03, 11)), DK if i % 2 else '#4a3a2c', None, .05)
    for i in range(6): a = i * 1.047 + 1.9; x, z = np.cos(a) * .5, np.sin(a) * .5; m.tube([(x, 1.76, z), (x * 1.35, 2.06, z * 1.35), (x * 1.2, 2.4, z * 1.2)], [.045, .038, .008], '#b9a679', None, .02, gloss=.5); m.cone((x * 1.35, 2.06, z * 1.35), (x * 1.95, 2.2, z * 1.95), .03, .006, '#b9a679', None, .015, gloss=.5)
    m.disp = lambda P: .02 * noise(P, 7); m.paint = mossy(.6, .5, '#4f6a3c'); return m
