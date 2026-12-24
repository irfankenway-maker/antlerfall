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
