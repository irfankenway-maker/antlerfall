"""The drowned forest: trees, roots, castle ruins, lantern boat, rocks."""
import numpy as np
from sdf import Model, noise, fbm, rot, hexc
BK, BK2, MOSS, ST, ST2, WD = '#3a332c', '#2a2622', '#434f38', '#666c6c', '#4d5456', '#5a4028'
def mossy(amount=.9, edge=.25, col='#49553a', f=1.6, low=None):
    def paint(v, n, c, e, g, ao):
        mo = np.clip((n[:, 1] - edge + .8 * fbm(v, f)) * 2.4, 0, 1) * amount * (e < .1)
        c = c * (1 - mo[:, None]) + np.array(hexc(col)) * (.8 + .5 * noise(v, 5)[:, None]) * mo[:, None]
        wet = np.clip(1 - v[:, 1] / .5, 0, 1)[:, None]; c = c * (1 - .5 * wet) * (.85 + .3 * fbm(v, 2.7)[:, None])
        return c, e, np.clip(g + wet[:, 0] * .6, 0, 1)
    return paint
def tree(seed=1, h=11, r=1.05):
    rng = np.random.default_rng(seed); m = Model(.35)
    pts = [(rng.uniform(-.25, .25) * i * .6, i / 6 * h, rng.uniform(-.25, .25) * i * .6) for i in range(7)]; pts[0] = (0, -.4, 0)
    m.curve(pts, [r * 1.25, r, r * .85, r * .78, r * .74, r * .7, r * .66], BK, None, .4)
    for i in range(9):
        a = i / 9 * 6.283 + rng.uniform(-.25, .25); L = rng.uniform(2.2, 3.9); P = [(0, 1.9, 0)]
        for t in (.3, .6, .85, 1.05): a += rng.uniform(-.28, .28); P.append((np.cos(a) * L * t, 1.35 * max(1 - t, 0) ** 1.6 - .35 * (t > .95) + rng.uniform(0, .22), np.sin(a) * L * t))
        m.curve(P, [.5, .4, .28, .2, .08], BK if i % 2 else BK2, None, .22)
    for i in range(5):
        a = rng.uniform(0, 6.28); y = h * rng.uniform(.5, .85); L = rng.uniform(2.2, 4); P = [(0, y, 0)]
        for t in (.35, .7, 1): P.append((np.cos(a) * L * t, y + 1.3 * t + rng.uniform(-.3, .4), np.sin(a) * L * t)); a += rng.uniform(-.4, .4)
        m.curve(P, [.4, .26, .16, .04], BK, None, .2)
    m.disp = lambda P: .13 * np.abs(noise(P * np.array([1, .16, 1], np.float32), 3.1)) + .05 * noise(P * np.array([1, .3, 1], np.float32), 7) - .06
    m.paint = mossy(.85, .3); return m
def rootarch(seed=2):
    rng = np.random.default_rng(seed); m = Model(.18)
    for j in range(4):
        P = []
        for t in np.linspace(0, 1, 9): P.append((-2.9 + 5.8 * t + rng.uniform(-.14, .14), -.5 + 2.75 * np.sin(np.pi * t) ** .75 + .16 * j * np.sin(t * 9 + j * 2), .32 * np.sin(t * 6 + j * 1.6) + .1 * j))
        m.curve(P, [.36, .33, .27, .23, .22, .23, .26, .3, .34] if j < 2 else [.17] * 9, BK if j % 2 else BK2, None, .12)
    for i in range(11): t = rng.uniform(.15, .85); x = -2.9 + 5.8 * t; y = -.5 + 2.75 * np.sin(np.pi * t) ** .75; a = rng.uniform(-1, 1); m.cone((x, y, a * .2), (x + a * .3, y + .55, a * .55), .07, .006, '#4a2a22', None, .06)
    m.disp = lambda P: .05 * np.abs(noise(P * 1.0, 4)) - .02; m.paint = mossy(.9, .2); return m
def _blocks(m, x0, x1, y1, th, rng, top):
    y = -.4; row = 0
    while y < y1:
        h = .42; x = x0 + (-.35 if row % 2 else 0)
        while x < x1:
            w = rng.uniform(.6, .95); cx = x + w / 2
            if y < top(cx) and x0 - .1 < cx < x1 + .1: m.box((cx, y + h / 2, rng.uniform(-.035, .035)), (w / 2 - .012, h / 2 - .012, th * rng.uniform(.94, 1.06)), ST if rng.random() < .6 else ST2, None, .02, R=rot(rng.uniform(-.02, .02), rng.uniform(-.03, .03), rng.uniform(-.015, .015)), r=.05)
            x += w
        y += h; row += 1
def wall(seed=5):
    rng = np.random.default_rng(seed); m = Model(.03); _blocks(m, -3, 3, 4.2, .42, rng, lambda x: 2.6 + 1.3 * np.sin(x * 1.3 + .6) - .16 * x)
    for j in range(3): P = [(-3 + 6 * t, .4 + 1.1 * j * t + .5 * np.sin(t * 7 + j * 2), .5 * np.cos(t * 5 + j)) for t in np.linspace(0, 1, 9)]; m.curve(P, [.2, .19, .17, .15, .14, .12, .1, .07, .03], BK, None, .06)
    m.disp = lambda P: .03 * fbm(P, 3); m.paint = mossy(.8, .35, f=1.2); return m
def gate(seed=6):
    rng = np.random.default_rng(seed); m = Model(.03)
    for sx in (-1, 1):
        for i in range(9): m.box((sx * 2.15, -.3 + i * .5, 0), (.56 + .05 * (i % 2), .24, .56 + .05 * (i % 2)), ST if i % 2 else ST2, None, .02, R=rot(0, rng.uniform(-.04, .04), 0), r=.05)
        m.box((sx * 2.15, 4.2, 0), (.76, .13, .76), ST, None, .02, r=.05)
    for i in range(13):
        a = np.pi * (i + .5) / 13
        if i in (8, 9): continue
        m.box((np.cos(a) * 2.05, 4.35 + np.sin(a) * 2.0, 0), (.33, .24, .46), ST if i % 2 else ST2, None, .02, R=rot(0, 0, a), r=.05)
    for j in range(4): P = [((-2.9 + 5.8 * t) * (1 if j % 2 else -1), 2.6 + 3.6 * np.sin(np.pi * t) ** .8 * (1 - .12 * j) - 1.8 * abs(t - .5), .55 * np.cos(t * 9 + j * 1.7)) for t in np.linspace(0, 1, 13)]; m.curve(P, list(np.linspace(.24, .07, 13)), BK, None, .07)
    m.disp = lambda P: .03 * fbm(P, 3); m.paint = mossy(.8, .3, f=1.1); return m
def tower(seed=8):
    rng = np.random.default_rng(seed); m = Model(.03)
    for r in range(24):
        for i in range(11):
            a = (i + .5 * (r % 2)) / 11 * 6.283; top = 7.4 + 2.4 * np.sin(a + 1); y = -.4 + r * .45
            if y > top or (r in (9, 10, 11, 12) and i == 2): continue
            m.box((np.cos(a) * 2, y, np.sin(a) * 2), (.3, .21, .56), ST if rng.random() < .6 else ST2, None, .02, R=rot(0, -a, 0) @ rot(rng.uniform(-.02, .02), 0, 0), r=.05)
    for j in range(5): P = [(np.cos(j * 1.25 + t * 2.6) * (2.42 + .7 * (1 - t) ** 4), -.4 + 7 * t, np.sin(j * 1.25 + t * 2.6) * (2.42 + .7 * (1 - t) ** 4)) for t in np.linspace(0, 1, 12)]; m.curve(P, list(np.linspace(.36, .06, 12)), BK, None, .08)
    m.disp = lambda P: .035 * fbm(P, 2.4); m.paint = mossy(.7, .35, f=.9); return m
def boat():
    m = Model(.03); L = 2.1
    for i in range(7): # planks, lofted hull
        u = i / 6 * 2 - 1
        P = []; 
        for t in np.linspace(-1, 1, 11): w = (1 - abs(t) ** 2.4) * .62 + .015; P.append((np.sin(u * 1.35) * w * 1.02, .34 - np.cos(u * 1.35) * .4 * (1 - abs(t) ** 3) + .34 * abs(t) ** 2.6, t * L))
        m.curve(P, [.066] * 11, WD if i % 2 else '#4c3521', None, .035)
    for z in (-.9, .1, 1.0): m.box((0, .37, z), (.55, .03, .13), '#6b4c30', None, .01)
    m.cone((0, .5, L - .1), (0, 1.9, L + .12), .05, .035, WD, None); m.cone((0, 1.88, L + .12), (0, 1.8, L - .32), .03, .022, WD, None)
    lantern(m, (0, 1.42, L - .32)); m.paint = lambda v, n, c, e, g, ao: (c * (.75 + .4 * noise(v * np.array([3, 3, .6], np.float32), 4)[:, None]), e, g); return m
def lantern(m, c):
    x, y, z = c; F = '#2a2320'; m.box((x, y + .3, z), (.13, .02, .13), F, None, .01); m.cone((x, y + .3, z), (x, y + .42, z), .09, .012, F, None, .02); m.box((x, y, z), (.13, .025, .13), F, None, .01)
    for a in (-1, 1):
        for b in (-1, 1): m.cone((x + a * .11, y, z + b * .11), (x + a * .11, y + .3, z + b * .11), .013, .013, F, None, .006)
    m.ell((x, y + .15, z), (.085, .12, .085), '#ffb050', None, .004, em=1)
def post():
    m = Model(.03); m.tube([(0, -.5, 0), (.05, 1.2, .02), (-.02, 2.5, 0)], [.09, .075, .06], WD, None); m.tube([(-.02, 2.42, 0), (.3, 2.62, 0), (.55, 2.5, 0)], [.045, .04, .025], WD, None); lantern(m, (.55, 2.02, 0)); m.cone((.55, 2.4, 0), (.55, 2.52, 0), .01, .01, '#2a2320', None)
    for i in range(3): m.curve([(np.cos(i * 2.1 + t * 7) * (.1 - .02 * t), -.4 + 2.2 * t, np.sin(i * 2.1 + t * 7) * (.1 - .02 * t)) for t in np.linspace(0, 1, 14)], [.03] * 14, BK, None, .02)
    m.paint = mossy(.5, .4); return m
def rock(seed=3):
    rng = np.random.default_rng(seed); m = Model(.12)
    for i in range(6): m.box((rng.uniform(-.5, .5), rng.uniform(0, .45), rng.uniform(-.5, .5)), tuple(rng.uniform(.28, .62, 3)), ST2 if i % 2 else ST, None, .1, R=rot(*rng.uniform(-1, 1, 3)), r=.08)
    m.disp = lambda P: .07 * fbm(P, 1.9) + .03 * fbm(P + 5, 5); m.paint = mossy(.6, .4); return m
def stump(): # an old felled oak: flat pale top, a torn splinter edge, ridged bark, low roots
    rng = np.random.default_rng(4); m = Model(.06); m.cone((0, -.3, 0), (0, .5, 0), .84, .7, BK, None, .1); m.cone((0, .2, 0), (0, .3, 0), .57, .57, '#a5875c', None, .01)
    m.box((0, 1.12, 0), (1.3, .55, 1.3), '#a5875c', None, .02, cut=True)
    m.cone((0, .1, 0), (0, .16, 0), .5, .5, '#a5875c', None, .01)
    for i in range(15):
        a = i / 15 * 6.28 + rng.uniform(-.12, .12); m.cone((np.cos(a) * .66, .3, np.sin(a) * .66), (np.cos(a) * .69, .6 + rng.uniform(.1, .34) * (i % 3 == 0) + rng.uniform(0, .07), np.sin(a) * .69), .13, .025, BK2 if i % 2 else BK, None, .03)
    for i in range(6):
        a = i / 6 * 6.28 + rng.uniform(-.3, .3); m.curve([(np.cos(a) * r, h, np.sin(a) * r) for r, h in ((.5, .22), (.85, .06), (1.15, -.06), (1.5, -.22))], [.24, .17, .11, .05], BK2, None, .1)
    m.disp = lambda P: .07 * np.abs(noise(P * np.array([1, .12, 1], np.float32), 7)) * (P[:, 1] < .5) - .01
    base = mossy(.4, .75)
    def paint(v, n, c, e, g, ao):
        r = np.hypot(v[:, 0], v[:, 2]); top = ((v[:, 1] > .48) & (n[:, 1] > .7) & (r < .66))[:, None]; c, e, g = base(v, n, c, e, g, ao); ring = .75 + .25 * np.sin(r * 58 + 2 * noise(v, 3))[:, None]
        return np.where(top, np.array(hexc('#9a7d55')) * ring, c), e, np.where(top[:, 0], .1, g)
    m.paint = paint; return m
def thorn():
    """eruption spike, along +y, base at the origin, about 1.6 high"""
    m = Model(.05)
    m.tube([(0, -.2, 0), (.05, .5, .04), (.02, 1.05, .12), (.14, 1.6, .2)], [.15, .115, .07, .004], '#3a1518', None, .04, gloss=.6)
    for i in range(7): a = i * 2.4; y = .2 + i * .17; r = .1 - i * .008; m.cone((np.cos(a) * r * .6 + .04, y, np.sin(a) * r * .6 + .05), (np.cos(a) * (r + .24) + .04, y + .17, np.sin(a) * (r + .24) + .05), .035, .003, '#ff3040', None, .03, em=.8, gloss=.6)
    return m

# ---- landmarks: one great thing to see in every glade, each with a light of its own
def candle(m, x, y, z, h=.22, col='#ffd9a0'): m.cone((x, y, z), (x, y + h, z), .045, .04, '#d8cfb4', None, .008, gloss=.5); m.ell((x, y + h + .08, z), (.028, .065, .028), col, None, .004, em=1)
def bell():
    rng = np.random.default_rng(1); m = Model(.05)
    for s in (-1, 1): m.tube([(s * 2.0, -.5, .9), (s * 1.6, 2.2, .1), (s * 1.35, 4.5, -.05)], [.19, .17, .15], WD, None); m.tube([(s * 2.0, -.5, -.9), (s * 1.6, 2.2, -.1), (s * 1.35, 4.5, .05)], [.19, .17, .15], '#4c3521', None); m.cone((s * 1.95, .9, .7), (s * 1.95, .9, -.7), .09, .09, WD, None)
    m.cone((-2.0, 4.35, 0), (2.05, 4.6, 0), .19, .17, '#6b4c30', None)
    P = [(0, 3.95, .55), (0, 3.6, .78), (0, 3.0, .92), (0, 2.3, 1.05), (0, 1.75, 1.35)]; R = rot(.0, 0, .12); o = np.array([.1, 4.35, 0], np.float32); q = lambda y: tuple(o + R @ np.array([0, y - 4.35, 0], np.float32))
    for a, b in zip(P, P[1:]): m.cone(q(a[1]), q(b[1]), a[2], b[2], '#574a30', None, .05, gloss=.65)
    m.cone(q(2.05), q(1.2), .95, 1.2, '#1a1410', None, .04, cut=True); m.cone(q(2.4), q(1.45), .06, .2, '#6d5226', None, .03, gloss=.8); m.cone(q(4.0), q(4.4), .13, .1, '#574a30', None, .03, gloss=.8)
    for y, r in ((3.35, .9), (2.15, 1.13), (1.95, 1.22)):
        m.curve([tuple(o + R @ np.array([np.cos(t) * r, y - 4.35, np.sin(t) * r], np.float32)) for t in np.linspace(0, 6.283, 22)], [.035] * 22, '#86683a', None, .02, gloss=.65)
    for j in range(5): a = j * 1.3; m.curve([(np.cos(a + t * 1.4) * (2.3 - 1.2 * t), -.3 + 4.2 * t, np.sin(a + t * 1.4) * (1.6 - 1.3 * t)) for t in np.linspace(0, 1, 11)], list(np.linspace(.2, .04, 11)), BK, None, .06)
    for i in range(9): a = i * .7; candle(m, np.cos(a) * 1.5 + rng.uniform(-.2, .2), .02, 1.2 + np.sin(a) * .5, rng.uniform(.15, .4), '#ffd07a')
    for s, y in ((-1.62, 3.3), (1.62, 3.0)): lantern(m, (s, y - .4, .75)); m.cone((s, y + .02, .75), (s * .93, y + .6, .1), .02, .02, '#2a2320', None)
    m.disp = lambda P: .02 * fbm(P, 4); m.paint = mossy(.55, .45, f=1.3); return m
def lanterntree():
    rng = np.random.default_rng(12); m = Model(.16); m.curve([(0, -.4, 0), (.12, 1, .06), (-.1, 2.2, 0), (.1, 3.3, -.1)], [.62, .42, .36, .3], '#4a4238', None, .2); tips = []
    for i in range(8):
        a = i / 8 * 6.283 + rng.uniform(-.2, .2); L = rng.uniform(1.6, 2.6); P = [(0, 2.6 + .1 * i, 0)]
        for t in (.35, .7, 1): P.append((np.cos(a) * L * t, 2.8 + .12 * i + 1.1 * t - .5 * t * t, np.sin(a) * L * t)); a += rng.uniform(-.35, .35)
        m.curve(P, [.22, .15, .09, .03], '#4a4238', None, .1); tips += [P[2], P[3]]
    for i in range(8): a = i / 8 * 6.283 + .3; m.curve([(0, .7, 0), (np.cos(a) * .8, .15, np.sin(a) * .8), (np.cos(a + .2) * 1.7, -.25, np.sin(a + .2) * 1.7)], [.3, .2, .06], '#3d362e', None, .15)
    for i, (x, y, z) in enumerate(tips): l = .35 + .3 * (i % 3); m.cone((x, y, z), (x, y - l, z), .012, .012, '#2a2320', None, .006); lantern(m, (x, y - l - .42, z))
    m.disp = lambda P: .04 * np.abs(noise(P * np.array([1, .2, 1], np.float32), 5)) - .015; m.paint = mossy(.6, .4); return m
def skull():
    m = Model(.12); B1, B2 = '#b9b196', '#8b8268'; T = rot(-.42, .25, .16); at = lambda x, y, z: tuple(np.array([0, .75, 0], np.float32) + T @ np.array([x, y, z], np.float32))
    m.ell(at(0, .55, -.5), (.95, .8, 1.05), B1, None, .2, R=T, gloss=.4); m.cone(at(0, .45, .2), at(0, -.05, 2.5), .68, .36, B1, None, .2, gloss=.4); m.ell(at(0, .2, 2.3), (.42, .3, .5), B2, None, .15, R=T)
    for s in (-1, 1):
        m.ell(at(.62 * s, .62, .38), (.34, .3, .36), '#0a0a08', None, .06, R=T, cut=True); m.ell(at(.48 * s, .56, .3), (.16, .15, .16), '#4dffd8', None, .02, em=.9); m.ell(at(.16 * s, .12, 2.62), (.1, .1, .2), '#0a0a08', None, .04, R=T, cut=True); m.ell(at(.7 * s, .2, .1), (.2, .16, .6), B2, None, .1, R=T)
        A = [at(.45 * s, 1.1, -.7), at(1.1 * s, 1.9, -1.2), at(2.1 * s, 2.5, -1.2), at(2.7 * s, 3.4, -.6), at(2.7 * s, 4.2, .1)]; m.curve(A, [.27, .24, .2, .13, .03], '#7d6b4a', None, .1)
        for a, b, r in ((A[1], at(1.2 * s, 2.0, .5), .16), (A[2], at(1.9 * s, 3.7, -1.9), .14), (A[2], at(2.6 * s, 2.7, .4), .13), (A[3], at(3.5 * s, 3.9, -1.0), .1)): m.cone(a, b, r, .02, '#8f7d5a', None, .08)
        for i in range(6): m.cone(at(.3 * s, -.02 - .02 * i, 1.0 + i * .22), at(.3 * s, -.25, 1.02 + i * .22), .07, .05, B2, None, .03, gloss=.5)
    for j in range(5): a = j * 1.2; m.curve([(np.cos(a + t * 2) * (2.0 - .7 * t), -.3 + 1.9 * np.sin(t * 2.6), np.sin(a + t * 2) * (2.0 - .7 * t)) for t in np.linspace(0, 1, 10)], list(np.linspace(.2, .05, 10)), BK, None, .07)
    m.disp = lambda P: .035 * fbm(P, 3); m.paint = mossy(.75, .45, f=.9); return m
def statue():
    m = Model(.07); S1, S2 = '#7b8380', '#5f6866'; rng = np.random.default_rng(4)
    m.box((0, .1, 0), (1.35, .5, 1.2), S2, None, .04, r=.08); m.box((0, .68, -.05), (1.1, .14, 1.0), S1, None, .03, r=.05)
    m.cone((-.35, .85, .1), (-.38, 1.5, .55), .27, .27, S1, None); m.cone((-.38, 1.5, .55), (-.32, 1.75, -.15), .26, .33, S1, None); m.cone((.38, .95, .45), (.36, 1.0, -.45), .26, .2, S1, None); m.cone((.38, .98, .4), (.28, 1.75, -.1), .26, .32, S1, None) # kneeling
    m.cone((0, 1.75, -.12), (0, 2.65, .06), .5, .56, S1, None, .1); m.ell((0, 2.85, .08), (.66, .3, .36), S1, None, .1); m.cone((0, 2.95, .14), (0, 3.2, .26), .19, .17, S1, None); m.ell((0, 3.38, .36), (.24, .31, .27), S1, None, .05); m.ell((0, 3.2, .5), (.17, .26, .14), S2, None, .06)
    for i in range(8): a = i / 8 * 6.283; m.cone((np.cos(a) * .24, 3.52, .33 + np.sin(a) * .25), (np.cos(a) * .29, 3.84 + .08 * (i % 2), .31 + np.sin(a) * .3), .06, .018, '#9a7a3c', None, .015, gloss=.8)
    for s in (-1, 1): m.cone((.62 * s, 2.82, .1), (.68 * s, 2.15, .5), .2, .15, S1, None); m.cone((.68 * s, 2.15, .5), (.1 * s, 2.1, .95), .15, .12, S1, None); m.ell((.72 * s, 2.95, .05), (.27, .2, .27), S2, None, .04)
    m.box((0, 1.5, .98), (.11, .82, .035), '#8f9a98', None, .01, r=.02, gloss=.7); m.box((0, 2.32, .98), (.4, .055, .06), '#9a7a3c', None, .01, r=.02, gloss=.8); m.cone((0, 2.35, .98), (0, 2.75, .98), .05, .05, '#5a3820', None); m.ell((0, 2.82, .98), (.09, .09, .09), '#9a7a3c', None, gloss=.8)
    for i in range(9): x = -.55 + i * .1375; m.tube([(x, 2.75, -.28), (x * 1.25, 1.7, -.62), (x * 1.6, .85, -.75)], [.13, .13, .1], S2 if i % 2 else S1, None, .03) # stone cloak
    for i in range(14): candle(m, -1.15 + (i % 7) * .38, .55 if i < 7 else .02, 1.02 + .3 * (i > 6) + rng.uniform(-.06, .06), rng.uniform(.12, .36), '#9fd8ff')
    for j in range(4): a = j * 1.6 + .6; m.curve([(np.cos(a + t * 3) * (1.6 - .9 * t), -.3 + 3.0 * t, np.sin(a + t * 3) * (1.5 - .9 * t)) for t in np.linspace(0, 1, 12)], list(np.linspace(.17, .03, 12)), BK, None, .05)
    m.disp = lambda P: .018 * fbm(P, 4); m.paint = mossy(.75, .4, f=1.2); return m
def stair():
    rng = np.random.default_rng(6); m = Model(.03); m.cone((0, -.5, 0), (0, 5.0, 0), .36, .33, ST2, None, .03)
    for i in range(19):
        a = i * .42; y = .1 + i * .255
        if i in (12, 15): continue
        m.box((np.cos(a) * 1.05, y, np.sin(a) * 1.05), (.86, .11, .33), ST if i % 2 else ST2, None, .02, R=rot(0, -a, 0) @ rot(0, 0, rng.uniform(-.04, .04)), r=.04)
        if i % 2 and i < 15: m.cone((np.cos(a) * 1.8, y, np.sin(a) * 1.8), (np.cos(a) * 1.8, y + .75, np.sin(a) * 1.8), .055, .045, ST, None, .02)
    a = 18 * .42; m.box((np.cos(a) * 1.0, 4.95, np.sin(a) * 1.0), (1.05, .14, .8), ST, None, .02, R=rot(0, -a, 0), r=.05)
    for i in range(20): a = i / 20 * 6.283; r = 2.35; h = .5 + .5 * abs(np.sin(a * 1.5)); m.box((np.cos(a) * r, h * .4 - .2, np.sin(a) * r), (.2, h * .5, .36), ST2 if i % 2 else ST, None, .02, R=rot(0, -a, 0), r=.05)
    for i in range(6): a = i * 1.05 + .4; y = .75 + i * .72; x, z = np.cos(a) * .48, np.sin(a) * .48; m.ell((x, y, z), (.1, .15, .1), '#c58bff', None, .02, em=.95); m.ell((x * .85, y - .16, z * .85), (.13, .05, .13), '#6d5226', None, .02, gloss=.8)
    for j in range(5): m.curve([(np.cos(j * 1.25 + t * 4) * (1.9 - .9 * t), -.4 + 5.4 * t, np.sin(j * 1.25 + t * 4) * (1.9 - .9 * t)) for t in np.linspace(0, 1, 13)], list(np.linspace(.24, .04, 13)), BK, None, .06)
    m.disp = lambda P: .025 * fbm(P, 3); m.paint = mossy(.75, .35, f=1.1); return m
def stalls():
    m = Model(.04); rng = np.random.default_rng(9)
    for k, (ox, oz, ry, cl) in enumerate(((-1.55, 0, .25, '#8c2f2a'), (1.6, -.35, -.3, '#a8742a'))):
        Rk = rot(0, ry, .05 * (1 if k else -1)); at = lambda x, y, z: tuple(np.array([ox, 0, oz], np.float32) + Rk @ np.array([x, y, z], np.float32))
        for x in (-1.15, 1.15):
            for z in (-.7, .7): m.cone(at(x, -.5, z), at(x * .98, 2.35 + .35 * (z < 0), z), .075, .06, WD, None)
        for i in range(9): x = -1.3 + i * .325; m.tube([at(x, 2.85, -.95), at(x, 2.62 - .1 * np.sin(i * 1.7) ** 2, 0), at(x, 2.25, 1.0), at(x, 1.95 - .12 * (i % 2), 1.08)], [.115, .13, .125, .06], cl if i % 2 else '#cbb98e', None, .03, wind=.25)
        m.box(at(0, .82, .45), (1.2, .06, .4), '#6b4c30', None, .02, R=Rk, r=.02); m.box(at(0, .4, .62), (1.15, .36, .05), '#4c3521', None, .02, R=Rk)
        for i in range(8): x = -.95 + i * .27; m.ell(at(x, .98, .42 + .12 * (i % 2)), (.12, .11, .12), ('#c2542c', '#87923a', '#7a5a35', '#b88a3a')[i % 4], None, .02, gloss=.5)
        lantern(m, at(-.75, 1.72, .9)); lantern(m, at(.75, 1.66, .9)); m.cone(at(-.75, 2.1, .9), at(-.75, 2.35, .85), .012, .012, '#2a2320', None); m.cone(at(.75, 2.05, .9), at(.75, 2.35, .85), .012, .012, '#2a2320', None)
        for i in range(2): x = -.7 + i * 1.5; m.cone(at(x, -.2, 1.35), at(x + .05, .62, 1.38), .3, .29, '#5a4028', None, .02); m.cone(at(x, .1, 1.35), at(x + .02, .16, 1.36), .32, .32, '#3c4044', None, .01, gloss=.6); m.cone(at(x, .42, 1.36), at(x + .02, .48, 1.37), .315, .315, '#3c4044', None, .01, gloss=.6)
    m.paint = mossy(.45, .55); return m
