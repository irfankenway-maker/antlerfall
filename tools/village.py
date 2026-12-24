"""Lanternrest: a village on boats and stilts. y = 0 is the level of the decks; the water lies .55 below."""
import numpy as np
from sdf import Model, noise, fbm, rot, hexc
from props import WD, BK, ST, ST2
WD2, WD3, IR, BZ, RO, RO2 = '#4c3521', '#7a5a3a', '#5d6462', '#b9883c', '#4a5a5c', '#36454a'
def aged(moss=.45, col='#4c5a3a'):
    def paint(v, n, c, e, g, ao):
        mo = np.clip((n[:, 1] - .35 + .9 * fbm(v, 1.3)) * 2.2, 0, 1) * moss * (e < .1); c = c * (1 - mo[:, None]) + np.array(hexc(col)) * (.8 + .5 * noise(v, 5)[:, None]) * mo[:, None]
        wet = np.clip((-.1 - v[:, 1]) / .4, 0, 1)[:, None]; return c * (1 - .5 * wet) * (.78 + .4 * fbm(v * np.array([1, .3, 1], np.float32), 4)[:, None]), e, np.clip(g + .5 * wet[:, 0], 0, 1)
    return paint
def roof(m, w, d, y, h, rng, c1=RO, c2=RO2, ox=0, oz=0, over=.45):
    """two slopes of shingles, ridge along x"""
    a = np.arctan2(h, d + over); L = np.hypot(h, d + over)
    for s in (-1, 1):
        R = rot(a * s, 0, 0); m.box((ox, y + h / 2 - .06, oz + s * (d + over) / 2), (w + over * .8, .045, L / 2), WD2, None, .02, R=R)
        for r in range(7):
            t = (r + .5) / 7
            for i in range(int((w + over) * 2 / .42)):
                x = -(w + over * .9) + .21 + i * .42 + (.21 if r % 2 else 0)
                if x > w + over * .9: continue
                m.box((ox + x, y + h * (1 - t) + .02 + rng.uniform(-.012, .02), oz + s * (d + over) * t), (.195, .035, L / 7 * .66), c1 if rng.random() < .6 else c2, None, .012, R=R @ rot(.09 * s, rng.uniform(-.05, .05), 0), r=.02)
    m.cone((ox - w - over * .8, y + h + .05, oz), (ox + w + over * .8, y + h + .05, oz), .085, .085, WD3, None, .02)
    for s in (-1, 1): m.curve([(ox + s * (w + over * .8), y + h + .05, oz), (ox + s * (w + over * .8 + .22), y + h + .3, oz), (ox + s * (w + over * .8 + .18), y + h + .55, oz + .05)], [.075, .055, .02], WD3, None, .02)
def walls(m, w, d, h, rng, ox=0, oz=0, y0=0):
    for i in range(int(w * 2 / .3)): x = -w + .15 + i * .3; [m.box((ox + x, y0 + h / 2, oz + s * d), (.142, h / 2 + rng.uniform(-.02, .02), .05), WD if rng.random() < .5 else WD2, None, .012, r=.02) for s in (-1, 1)]
    for i in range(int(d * 2 / .3)): z = -d + .15 + i * .3; [m.box((ox + s * w, y0 + h / 2, oz + z), (.05, h / 2, .142), WD if rng.random() < .5 else WD2, None, .012, r=.02) for s in (-1, 1)]
    m.box((ox, y0 + h / 2, oz), (w - .02, h / 2, d - .02), '#2a2018', None, .01)
    for sx in (-1, 1):
        for sz in (-1, 1): m.cone((ox + sx * w, -2.4, oz + sz * d), (ox + sx * w, y0 + h + .1, oz + sz * d), .12, .1, WD3, None, .02)
    m.box((ox, y0 - .06, oz), (w + .3, .07, d + .3), WD3, None, .02)
WIN = {}
def frame(m, x, y, z, w, h): # window frame on a wall that faces +z
    m.box((x, y, z + .02), (w, h, .06), '#1d1610', None, .01)
    for s in (-1, 1): m.box((x + s * w, y, z + .06), (.045, h + .06, .05), WD3, None, .01); m.box((x, y + s * h, z + .06), (w + .07, .045, .06), WD3, None, .01)
    m.box((x, y, z + .085), (.02, h, .02), WD3, None, .006); m.box((x, y, z + .085), (w, .02, .02), WD3, None, .006)
def pane(m, x, y, z, w, h): m.box((x, y, z + .096), (w - .035, h - .035, .012), '#ffb653', None, .004, r=.008, em=1)
def door(m, x, z): m.box((x, .9, z + .03), (.42, .9, .06), '#3a2618', None, .01); [m.box((x - .28 + i * .19, .88, z + .08), (.085, .86, .03), '#6b4a2c' if i % 2 else WD, None, .01) for i in range(4)]; m.box((x, 1.84, z + .08), (.52, .06, .09), WD3, None, .01); [m.box((x, q, z + .115), (.36, .03, .012), IR, None, .006, gloss=.7) for q in (.45, 1.35)]; m.ell((x + .27, .92, z + .13), (.03, .03, .03), BZ, None, gloss=.9); m.box((x, -.02, z + .42), (.6, .05, .4), WD3, None, .02)
H = {1: dict(w=1.95, d=1.45, h=2.05, r=1.75, win=[(-1.15, 1.2, .33, .36), (1.2, 1.2, .33, .36)], dr=0), 2: dict(w=1.5, d=1.5, h=3.2, r=1.7, win=[(-.75, 1.15, .28, .36), (-.6, 2.55, .27, .27), (.6, 2.55, .27, .27)], dr=.62)}
def house(k):
    q = H[k]; rng = np.random.default_rng(20 + k); m = Model(.02); walls(m, q['w'], q['d'], q['h'], rng); roof(m, q['w'], q['d'], q['h'], q['r'], rng, *((RO, RO2) if k == 1 else ('#6a4a34', '#523626')))
    for s in (-1, 1): # gables
        for i in range(9): z = -q['d'] + .1 + i * q['d'] * 2 / 9 * .97; hh = q['r'] * (1 - abs(z) / (q['d'] + .45)); m.box((s * q['w'], q['h'] + hh / 2 - .08, z), (.05, max(.05, hh / 2), .15), WD if i % 2 else WD2, None, .012)
        m.box((s * (q['w'] + .03), q['h'] + .55, 0), (.05, .22, .2), '#1d1610', None, .01)
    for x, y, w, h in q['win']: frame(m, x, y, q['d'] + .04, w, h)
    door(m, q['dr'], q['d'] + .04)
    if k == 2: m.box((0, 1.9, q['d'] + .28), (1.6, .05, .3), WD3, None, .02, R=rot(.25, 0, 0)); 
    # chimney, a rope with drying fish, pots
    x = q['w'] * .55
    for i in range(6): m.box((x, q['h'] + .5 + i * .28, -.45), (.24 - .01 * i, .13, .22), ST if i % 2 else ST2, None, .02, R=rot(0, rng.uniform(-.08, .08), 0), r=.04)
    m.cyl(-q['w'] - .5, q['d'] - .3, .0, .55, .2, .24, '#7a5238', None, .02); m.cyl(-q['w'] - .5, q['d'] - .3, .4, .7, .19, .19, '#1d1610', None, .01, cut=True); m.box((-q['w'] - .45, -.05, 0), (.5, .05, q['d'] + .2), WD, None, .02)
    for sx in (-1, 1): m.cone((sx * q['w'], -.5, q['d']), (-sx * q['w'] * .2, -1.6, q['d']), .05, .05, WD, None, .02)
    m.paint = aged(.5); return m
def glass(k): q = H[k]; m = Model(.01); [pane(m, x, y, q['d'] + .04, w, h) for x, y, w, h in q['win']]; return m
def belfry():
    """an open tower of four legs, the roof like a hat; the bell hangs apart so that it can swing"""
    rng = np.random.default_rng(3); m = Model(.03); T = 5.2
    for sx in (-1, 1):
        for sz in (-1, 1): m.tube([(sx * 1.45, -2.4, sz * 1.45), (sx * 1.2, 1.5, sz * 1.2), (sx * .95, T, sz * .95)], [.2, .17, .14], WD3, None, .03)
    for y, r in ((.95, 1.27), (3.1, 1.1), (T - .1, .98)):
        for s in (-1, 1): m.box((0, y, s * r), (r + .12, .09, .07), WD, None, .02); m.box((s * r, y, 0), (.07, .09, r + .12), WD, None, .02)
    for s in (-1, 1): m.cone((-1.2 * s, 1.05, 1.24), (1.1 * s, 3.0, 1.12), .055, .055, WD2, None, .015); m.cone((s * 1.24, 1.05, -1.2), (s * 1.12, 3.0, 1.1), .055, .055, WD2, None, .015)
    m.box((0, 3.2, 0), (1.15, .05, 1.15), WD, None, .02); m.box((0, 3.3, 0), (.62, .3, .62), '#1a1410', None, .01, cut=True); m.cone((-1.05, T - .1, 0), (1.05, T - .1, 0), .1, .1, WD3, None, .02)
    for k, (y0, h, w) in enumerate(((T, 1.1, 1.75), (T + .95, 1.3, .95))): # a roof in two tiers
        for s in range(4):
            a = s * 1.5708; Ry = rot(0, a, 0)
            for r in range(5):
                t = (r + .5) / 5; ww = w * t + .12; n = max(1, int(ww * 2 / .38))
                for i in range(n): x = -ww + (i + .5) * ww * 2 / n; p = Ry @ np.array([x, 0, w * t], np.float32); m.box((p[0], y0 + h * (1 - t) ** 1.25 + rng.uniform(-.01, .02), p[2]), (ww / n * .94, .035, w / 5 * .75), RO if rng.random() < .6 else RO2, None, .015, R=Ry @ rot(np.arctan2(h, w) * (.75 if t > .6 else 1.1), 0, rng.uniform(-.03, .03)), r=.02)
        m.cone((0, y0 + .1, 0), (0, y0 + h * .9, 0), w * .8, .05, WD2, None, .02)
    m.cone((0, T + 2.1, 0), (0, T + 2.9, 0), .07, .015, BZ, None, .02, gloss=.9); m.ell((0, T + 2.45, 0), (.13, .13, .13), BZ, None, .02, gloss=.9)
    for i in range(12): m.box((1.42, .1 + i * .29, -.0), (.03, .03, .3), WD3, None, .01) # ladder
    for s in (-1, 1): m.cone((1.42, -.2, .3 * s), (1.3, 3.5, .3 * s), .04, .04, WD, None, .01)
    m.paint = aged(.5); return m
def bigbell():
    m = Model(.02); P = [(-.1, .2), (-.25, .34), (-.55, .42), (-.95, .5), (-1.2, .66), (-1.3, .74)]; m.cone((0, 0, 0), (0, -.14, 0), .08, .1, IR, None, .02, gloss=.7)
    for (y0, r0), (y1, r1) in zip(P, P[1:]): m.cone((0, y0, 0), (0, y1, 0), r0, r1, '#a87a34', None, .05, gloss=.9)
    m.cone((0, -.8, 0), (0, -1.75, 0), .36, .74, '#6d5226', None, .02, cut=True); m.box((0, -1.62, 0), (1, .26, 1), '#6d5226', None, .01, cut=True); m.cone((0, -.7, 0), (.06, -1.3, 0), .04, .05, IR, None, .01); m.ell((.07, -1.38, 0), (.12, .12, .12), IR, None, .01, gloss=.8)
    for y, r in ((-.5, .425), (-.58, .435), (-1.02, .55), (-1.3, .75)): m.tube([(np.sin(a) * r, y, np.cos(a) * r) for a in np.linspace(0, 6.283, 21)], [.025] * 21, BZ, None, .01, gloss=1)
    m.paint = lambda v, n, c, e, g, ao: (c * (.8 + .4 * fbm(v, 5)[:, None]) + np.array([.0, .07, .06]) * np.clip(fbm(v, 3, seed=4) * 2, 0, 1)[:, None], e, g); return m
def plank(k=0):
    m = Model(.015); rng = np.random.default_rng(k); m.box((0, -.045, 0), (.5, .045, .15), (WD3, '#6b4e33')[k % 2], None, r=.02)
    for x in (-.42, .42): m.ell((x, .002, .06), (.013, .006, .013), IR, None, .004, gloss=.8); m.ell((x, .002, -.06), (.013, .006, .013), IR, None, .004, gloss=.8)
    m.disp = lambda P: .006 * noise(P * np.array([.7, 1, 6], np.float32), 5, k * 3.); m.paint = lambda v, n, c, e, g, ao: (c * (.8 + .4 * fbm(v * np.array([.5, 1, 5], np.float32), 4, seed=k * 2.)[:, None]), e, g); return m
def pile(): m = Model(.03); m.tube([(0, -2.3, 0), (.02, -.4, 0), (-.01, .92, .01)], [.13, .115, .1], WD, None); m.cone((-.01, .9, .01), (-.01, .97, .01), .115, .085, WD3, None, .02); [m.tube([(np.sin(a) * .118, .62 + .05 * i, np.cos(a) * .118) for a in np.linspace(0, 6.283, 9)], [.025] * 9, '#a08a60', None, .008) for i in range(3)]; m.paint = aged(.5); return m
def mast(): m = Model(.03); m.tube([(0, -2.3, 0), (.02, 1.5, 0), (-.01, 4.1, 0)], [.12, .095, .06], WD, None); m.cone((-.01, 4.05, 0), (-.01, 4.2, 0), .075, .03, BZ, None, .01, gloss=.9); [m.tube([(np.sin(a) * .07, 3.9 + .05 * i, np.cos(a) * .07) for a in np.linspace(0, 6.283, 9)], [.02] * 9, '#a08a60', None, .008) for i in range(3)]; m.paint = aged(.3); return m
def forge():
    m = Model(.03); rng = np.random.default_rng(5)
    for r in range(4):
        for i in range(9): a = i / 9 * 6.283 + .35 * (r % 2); m.box((np.sin(a) * .62 - 1.0, .14 + r * .23, np.cos(a) * .62 - .1), (.21, .11, .14), ST if rng.random() < .5 else ST2, None, .03, R=rot(0, a, 0), r=.04)
    m.cyl(-1, -.1, 0, .8, .55, .55, '#2a2420', None, .02)
    for i in range(16): a = i * 2.4; r = .12 * np.sqrt(i); m.ell((-1 + np.cos(a) * r, .84 + .03 * (i % 3), -.1 + np.sin(a) * r), (.09, .07, .09), '#ff7a26' if i % 3 else '#3a2018', None, .01, em=.9 if i % 3 else 0)
    for s in (-1, 1): m.cone((-1 + .6 * s, .9, -.55), (-1 + .3 * s, 2.3, -.45), .06, .05, IR, None, .02, gloss=.5)
    m.cone((-1, 1.75, -.4), (-1, 2.45, -.45), .62, .2, '#3c4041', None, .02, gloss=.5); m.cone((-1, 1.55, -.4), (-1, 1.95, -.4), .7, .4, '#1a1614', None, .01, cut=True); m.cone((-1, 2.4, -.45), (-1, 3.4, -.5), .17, .15, '#3c4041', None, .02, gloss=.5)
    m.cyl(.35, .2, -.02, .52, .29, .25, WD2, None, .02); m.box((.35, .56, .2), (.13, .07, .1), IR, None, .02, gloss=.8); m.box((.35, .7, .2), (.27, .075, .11), '#79827f', None, .02, gloss=.95); m.cone((.6, .7, .2), (.9, .73, .2), .07, .015, '#79827f', None, .03, gloss=.95)
    for i in range(3): m.cone((1.2 + i * .16, 0, -.6), (1.15 + i * .18, 1.25 + .1 * i, -.72), .02, .014, IR, None, .004, gloss=.8); m.box((1.15 + i * .18, 1.4 + .1 * i, -.735), (.035, .24, .008), '#a9b4b4', None, .008, r=.006, gloss=1)
    m.box((1.35, .55, -.74), (.42, .04, .05), WD3, None, .01); m.cyl(-.15, -.85, 0, .58, .25, .28, WD, None, .02); m.cyl(-.15, -.85, .5, .6, .23, .23, '#0e1a1c', None, .008, gloss=1)
    m.paint = aged(.12); return m
def stand():
    """Nan's stall: eels, lanterns, things out of the water"""
    m = Model(.03); rng = np.random.default_rng(8)
    for x in (-1.35, 1.35): m.cone((x, 0, -.55), (x, 2.6, -.6), .07, .06, WD3, None); m.cone((x, 0, .6), (x, 2.1, .75), .07, .055, WD3, None)
    for i in range(11): x = -1.5 + i * .3; m.tube([(x, 2.72, -.8), (x, 2.55 - .05 * (i % 2), 0), (x, 2.08, .95), (x, 1.78 - .08 * (i % 2), 1.02)], [.1, .115, .11, .055], '#b1402e' if i % 2 else '#d8c79c', None, .025, wind=.2)
    m.box((0, .78, .35), (1.45, .05, .42), WD3, None, .015); [m.box((-1.3 + i * .29, .38, .72), (.135, .38, .03), WD if i % 2 else WD2, None, .012) for i in range(10)]
    for i in range(6): x = -1.2 + i * .15; m.curve([(x, .87, .1), (x + .04, .89, .3), (x - .03, .88, .5), (x + .02, .87, .68)], [.03, .045, .04, .015], '#5f747c' if i % 2 else '#7d8a7c', None, .01, gloss=.95)
    m.cyl(.15, .35, .82, .95, .18, .24, '#8a6a42', None, .01); [m.ell((.15 + np.cos(i * 2.4) * .1, .97 + .02 * (i % 2), .35 + np.sin(i * 2.4) * .1), (.06, .05, .06), '#e8973a', None, .008, gloss=.9, em=.35) for i in range(6)]
    m.box((.72, .95, .35), (.24, .13, .17), '#5a3a22', None, .01, r=.03); m.box((.72, .99, .35), (.25, .02, .18), BZ, None, .006, gloss=.9); m.cone((1.15, .83, .4), (1.15, 1.1, .4), .06, .03, '#4f8a86', None, .008, gloss=.95); m.cone((1.28, .83, .2), (1.28, 1.02, .2), .05, .025, '#9a4a5a', None, .008, gloss=.95)
    for i in range(5): x = -1.0 + i * .5; m.cone((x, 2.45, -.1), (x, 2.12, -.1), .008, .008, '#2a2320', None, .003); m.curve([(x, 2.12, -.1), (x + .03, 1.95, -.08), (x - .02, 1.72, -.1), (x, 1.55, -.1)], [.012, .035, .032, .012], '#7a6a58', None, .01, gloss=.7)
    m.cyl(1.75, .2, 0, .66, .26, .28, WD, None, .02); m.cyl(1.75, .2, .55, .68, .24, .24, WD2, None, .008); [m.tube([(1.75 + np.sin(a) * .29, y, .2 + np.cos(a) * .29) for a in np.linspace(0, 6.283, 13)], [.02] * 13, IR, None, .005, gloss=.7) for y in (.15, .48)]
    m.paint = aged(.12); return m
def kettle():
    """Ysolt's corner: a great pot on a tripod, jars and hanging herbs"""
    m = Model(.02); rng = np.random.default_rng(2)
    for i in range(3): a = i * 2.094 + .5; m.cone((np.cos(a) * .62, 0, np.sin(a) * .62), (0, 1.75, 0), .035, .03, WD3, None, .01)
    m.cone((0, 1.7, 0), (0, 1.0, 0), .012, .012, IR, None, .004); m.ell((0, .62, 0), (.4, .33, .4), '#2c2e2e', None, .02, gloss=.7); m.ell((0, 1.05, 0), (.5, .24, .5), '#2c2e2e', None, .01, cut=True); m.tube([(np.sin(a) * .36, .8, np.cos(a) * .36) for a in np.linspace(0, 6.283, 15)], [.035] * 15, '#3c4041', None, .01, gloss=.7); m.cyl(0, 0, .6, .76, .33, .33, '#d8323c', None, .005, em=.55, gloss=1)
    m.box((0, .03, 0), (.5, .04, .5), ST2, None, .02, r=.03); [m.cone((np.cos(i * 1.05) * .32, .09, np.sin(i * 1.05) * .32), (0, .2, 0), .05, .04, '#3a2418', None, .01) for i in range(6)]; [m.ell((np.cos(i * 2.4) * .06 * i ** .5, .14, np.sin(i * 2.4) * .06 * i ** .5), (.06, .06, .06), '#ff8a30', None, .01, em=.9) for i in range(8)]
    m.box((1.5, .45, -.3), (.6, .04, .28), WD3, None, .01); [m.cone((1.5 + sx * .5, 0, -.3 + sz * .2), (1.5 + sx * .5, .45, -.3 + sz * .2), .035, .035, WD, None, .01) for sx in (-1, 1) for sz in (-1, 1)]
    for i in range(6): x = 1.05 + i * .18; hh = .16 + .08 * (i % 3); m.cone((x, .5, -.3 + .08 * (i % 2)), (x, .5 + hh, -.3 + .08 * (i % 2)), .06, .05, ('#a02c34', '#3f7a5a', '#a8803a')[i % 3], None, .008, gloss=1, em=.25); m.cone((x, .5 + hh, -.3 + .08 * (i % 2)), (x, .55 + hh, -.3 + .08 * (i % 2)), .025, .025, '#c9b083', None, .004)
    m.cone((.85, 0, -.6), (.85, 2.1, -.62), .05, .045, WD3, None); m.cone((2.2, 0, -.6), (2.2, 2.1, -.62), .05, .045, WD3, None); m.cone((.8, 2.0, -.62), (2.25, 2.0, -.62), .03, .03, WD, None)
    for i in range(6): x = 1.0 + i * .22; m.cone((x, 2.0, -.6), (x, 1.82, -.58), .01, .02, '#8a7a4a', None, .004); [m.cone((x, 1.85, -.58), (x + np.cos(j * 1.3) * .09, 1.48 + .05 * (j % 2), -.58 + np.sin(j * 1.3) * .07), .02, .03, ('#6d7a3c', '#8a5a7a', '#5a7a4c')[i % 3], None, .01, wind=.25) for j in range(5)]
    m.paint = aged(.1); return m
def crates():
    m = Model(.02); Q = [(0, .3, 0, .1), (.72, .27, .1, -.2), (.3, .82, .02, .35)]
    for x, y, z, a in Q:
        R = rot(0, a, 0); h = .29 if y < .5 else .22; m.box((x, y, z), (h, h, h), WD, None, .01, R=R, r=.02)
        for s in (-1, 1):
            for t in (-1, 1): p = R @ np.array([s * h, 0, t * h], np.float32); m.box((x + p[0], y, z + p[2]), (.045, h + .015, .045), WD3, None, .008, R=R, r=.012); p = R @ np.array([0, s * h, t * h], np.float32); m.box((x + p[0], y + s * h, z + p[2]), (h, .04, .04), WD3, None, .008, R=R, r=.012)
    m.cyl(-.65, .1, 0, .7, .24, .25, '#6b4a2c', None, .02); m.cyl(-.65, .1, .6, .72, .21, .21, WD2, None, .008); [m.tube([(-.65 + np.sin(a) * .255, y, .1 + np.cos(a) * .255) for a in np.linspace(0, 6.283, 13)], [.02] * 13, IR, None, .005, gloss=.7) for y in (.14, .52)]
    m.tube([(.1 + np.cos(t) * (.25 - t * .006), .035 + t * .006, .65 + np.sin(t) * (.25 - t * .006)) for t in np.linspace(0, 16, 40)], [.032] * 40, '#a08a60', None, .006); m.paint = aged(.2); return m
def lampion(): # hangs from the origin
    m = Model(.012); m.cone((0, 0, 0), (0, -.12, 0), .008, .008, '#2a2320', None, .003); m.ell((0, -.3, 0), (.155, .165, .155), '#ff9a3a', None, .004, em=1); m.cone((0, -.13, 0), (0, -.17, 0), .075, .085, '#6b3a20', None, .006); m.cone((0, -.43, 0), (0, -.47, 0), .085, .07, '#6b3a20', None, .006); m.cone((0, -.47, 0), (0, -.62, 0), .012, .02, '#b1402e', None, .006, wind=.3)
    for i in range(8): a = i * .785; m.tube([(np.sin(a) * r, y, np.cos(a) * r) for y, r in ((-.17, .09), (-.23, .142), (-.3, .16), (-.37, .142), (-.43, .09))], [.007] * 5, '#8a4a20', None, .003)
    return m
def float_(): # one of forty: a candle in a paper house, on a leaf of wood
    m = Model(.012); m.cyl(0, 0, -.03, .06, .28, .26, WD3, None, .01); m.box((0, .24, 0), (.13, .17, .13), '#ffbe6a', None, .006, r=.02, em=1)
    for sx in (-1, 1):
        for sz in (-1, 1): m.cone((sx * .135, .04, sz * .135), (sx * .135, .42, sz * .135), .013, .013, '#4a2f1c', None, .004)
    for y in (.07, .41): [m.box((0, y, s * .135), (.145, .012, .012), '#4a2f1c', None, .004) or m.box((s * .135, y, 0), (.012, .012, .145), '#4a2f1c', None, .004) for s in (-1, 1)]
    m.cyl(0, 0, .4, .43, .05, .05, '#4a2f1c', None, .006); return m
def cage(): # living roots, closed round whoever stood still too long
    m = Model(.04)
    for i in range(9): a = i / 9 * 6.283; m.curve([(np.cos(a + t * 1.1) * r, y, np.sin(a + t * 1.1) * r) for t, r, y in ((0, 1.15, -.3), (.2, .85, .25), (.45, .7, .95), (.75, .5, 1.6), (1, .12, 2.05))], [.14, .11, .085, .06, .03], '#4a2420' if i % 2 else '#3a2c26', None, .04)
    for i in range(16): a = i * 2.4; y = .15 + i * .11; r = .82 - .22 * max(0, y - .6); m.cone((np.cos(a) * r, y, np.sin(a) * r), (np.cos(a) * (r + .24), y + .12, np.sin(a) * (r + .24)), .035, .003, '#ff3040', None, .02, em=.7, gloss=.6)
    return m
