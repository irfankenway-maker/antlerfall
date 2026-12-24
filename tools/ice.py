"""The White Reach: a frozen sea where the giants fell. Ice, great bones, and what the dead still hold."""
import numpy as np
from sdf import Model, noise, fbm, rot, hexc
from props import lantern, candle, WD
ICE, ICE2, DEEP, GB, GB2, IRON, SKIN, SKIN2, GOLD, STONE = '#9cc9dd', '#6fa9c8', '#3d7ba0', '#bdb9ad', '#908b80', '#474d58', '#74848f', '#566571', '#b98a3c', '#5d6670'
def frosted(amount=.7, edge=.35, f=1.4, rime='#b8ccd8'):
    def paint(v, n, c, e, g, ao):
        k = np.clip((n[:, 1] - edge + .8 * fbm(v, f)) * 2.2, 0, 1) * amount * (e < .1); low = np.clip(1 - v[:, 1] / .9, 0, 1) * .55 * (e < .1); k = np.maximum(k, low)
        c = c * (1 - k[:, None]) + np.array(hexc(rime)) * (.85 + .3 * noise(v, 5)[:, None]) * k[:, None]; return c * (.86 + .28 * fbm(v, 2.7)[:, None]), e, np.clip(g + .15 * k, 0, 1)
    return paint
def icy(v, n, c, e, g, ao): # clear blue in the hollows, white where it is worn
    t = np.clip(.5 + .5 * n[:, 1] + .7 * fbm(v, 1.3), 0, 1)[:, None]; k = np.clip((ao - .35) * 1.5, 0, 1)[:, None]; q = np.array(hexc(DEEP)) * (1 - t) + np.array(hexc(ICE)) * t; q = np.array(hexc('#2a6c96')) * (1 - k) + q * k; w = (e > .1)[:, None]; return np.where(w, c, q), np.maximum(e, .0), np.where(e > .1, g, .82)
def _shard(m, a, b, r, rng, col=ICE, k=.03): # a faceted blade of ice
    a, b = np.array(a, float), np.array(b, float); d = b - a; L = np.linalg.norm(d); d /= L; up = np.array([0, 1, 0]); ax = np.cross(up, d); s = np.linalg.norm(ax); c = d @ up
    if s < 1e-5: R = np.eye(3)
    else: ax /= s; K = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]]); R = np.eye(3) + K * s + K @ K * (1 - c)
    n = 5 + int(rng.integers(0, 2)); th = rng.uniform(0, 6); N = [np.array([np.cos(th + i / n * 6.283), .0, np.sin(th + i / n * 6.283)]) for i in range(n)]; tip = rng.uniform(.22, .4) * L; R = R.astype(np.float32)
    def f(p):
        q = (p - a.astype(np.float32)) @ R; y = q[..., 1]; o = np.full(y.shape, -9., np.float32)
        for i, u in enumerate(N): w = q[..., 0] * u[0] + q[..., 2] * u[2]; o = np.maximum(o, w - r * (1 - .25 * y / L)); t2 = tip * (1 + .5 * (i % 2)); nn = np.hypot(r, t2); o = np.maximum(o, (w * t2 + (y - L) * r) / nn)
        return np.maximum(o, -y - .3)
    e = L + r; return m._add(f, a - r - .3 if False else np.minimum(a, b) - r * 1.3, np.maximum(a, b) + r * 1.3, col, None, k, gloss=.8)
def spire(seed=1, h=7.5):
    rng = np.random.default_rng(seed); m = Model(.03); _shard(m, (0, -.5, 0), (rng.uniform(-.8, .8), h, rng.uniform(-.6, .6)), 1.0, rng)
    for i in range(9): a = i / 9 * 6.283 + rng.uniform(-.3, .3); H = h * rng.uniform(.18, .68); r = rng.uniform(.55, 1.15); _shard(m, (np.cos(a) * r, -.5, np.sin(a) * r), (np.cos(a) * (r + H * .3), H, np.sin(a) * (r + H * .3)), rng.uniform(.28, .62), rng, ICE2 if i % 2 else ICE)
    m.disp = lambda P: .03 * fbm(P, 1.4); m.paint = icy; return m
def pine(seed=3): # dead wood, black, with ice hanging from it
    rng = np.random.default_rng(seed); m = Model(.1); m.curve([(0, -.4, 0), (.1, 3, 0), (-.05, 6, .1), (.1, 9.6, 0)], [.42, .32, .22, .05], '#2f2b2b', None, .1)
    for i in range(24):
        y = 1.8 + i * .31; a = i * 2.4 + rng.uniform(-.3, .3); L = (9.8 - y) * .3 * rng.uniform(.6, 1.15); e = (np.cos(a) * L, y - .32 * L, np.sin(a) * L); m.curve([(0, y, 0), (np.cos(a) * L * .55, y + .04, np.sin(a) * L * .55), e], [.11, .075, .02], '#2b2727', None, .06)
        for t in (.45, .7, .92): x, z = np.cos(a) * L * t, np.sin(a) * L * t; yy = y - .32 * L * t ** 2; m.cone((x, yy, z), (x, yy - rng.uniform(.25, .75), z), .055, .006, ICE, None, .03, gloss=.9)
        if i % 2: m.ell((np.cos(a) * L * .6, y - .02, np.sin(a) * L * .6), (.36, .12, .36), '#aebfca', None, .1)
    for i in range(6): a = i * 1.05; m.curve([(0, .4, 0), (np.cos(a) * .7, .05, np.sin(a) * .7), (np.cos(a) * 1.3, -.25, np.sin(a) * 1.3)], [.26, .16, .05], '#2f2b2b', None, .1)
    m.paint = frosted(.75, .4); return m
def spine(seed=4): # a stretch of a giant's backbone, half under the snow
    rng = np.random.default_rng(seed); m = Model(.09)
    for i in range(6):
        x = -2.75 + i * 1.1; y = .5 + .75 * np.sin((i + .6) / 6.2 * np.pi); z = rng.uniform(-.16, .16); w = rng.uniform(.8, 1.05); m.box((x, y, z), (.3 * w, .36 * w, .4 * w), GB, None, .12, r=.12, gloss=.35); m.cone((x + .1, y + .3, 0), (x - .5, y + .95 + .35 * np.sin(i * 1.7 + .5), rng.uniform(-.2, .2)), .22, .05, GB, None, .12, gloss=.35)
        for s in (-1, 1): m.cone((x, y + .1, .3 * s), (x - .1, y + .35, 1.05 * s), .19, .08, GB2, None, .1); m.curve([(x, y, .5 * s), (x - .05, y + .1, 1.35 * s), (x - .1, -.5, 1.75 * s)], [.14, .13, .1], GB, None, .08) if i % 2 == 0 else None
    for i in range(7): x = -2.6 + i * .85; m.cone((x, .9, .2), (x, .35, .28), .06, .006, ICE, None, .03, gloss=.9)
    m.disp = lambda P: .035 * fbm(P, 2.6) + .012 * noise(P, 14); m.paint = frosted(.7, .45); return m
def ribs(): # you walk in under them
    m = Model(.08)
    for j, z in enumerate((-.55, .55)):
        for s in (-1, 1): P = [(s * 3.0 * np.cos(t) * (1 if t < 1.2 else 1), -.5 + 3.5 * np.sin(t) ** .8, z + .25 * np.sin(t * 2)) for t in np.linspace(.02, 1.38 - .15 * (j == (s > 0)), 9)]; m.curve(P, list(np.linspace(.33, .1, 9)), GB if (j + s) % 2 else GB2, None, .06, gloss=.35)
    for i in range(12): t = .4 + (i % 6) * .17; s = 1 if i < 6 else -1; x, y = s * 3.0 * np.cos(t), -.5 + 3.5 * np.sin(t) ** .8; m.cone((x, y - .1, .55 if i % 2 else -.55), (x, y - .75 + .1 * (i % 3), .55 if i % 2 else -.55), .07, .006, ICE, None, .04, gloss=.9)
    m.disp = lambda P: .03 * fbm(P, 3); m.paint = frosted(.65, .4); return m
def sword(): # taller than a tower, driven through the ice
    m = Model(.03); R = rot(.05, .3, .16); o = np.array([0, -.4, 0], np.float32); q = lambda x, y, z: tuple(o + R @ np.array([x, y, z], np.float32))
    m.box(q(0, 3.6, 0), (.72, 4.0, .1), '#6c7683', None, .02, R=R, r=.05, gloss=.75); m.box(q(0, 3.6, 0), (.16, 3.9, .15), '#3d444e', None, .02, R=R, r=.03, gloss=.7); m.box(q(0, 7.75, 0), (1.75, .22, .28), GOLD, None, .04, R=R, r=.08, gloss=.7)
    for s in (-1, 1): m.ell(q(1.8 * s, 7.75, 0), (.32, .34, .34), GOLD, None, .06, gloss=.7)
    m.cone(q(0, 7.9, 0), q(0, 9.7, 0), .2, .17, '#3a2a22', None, .03)
    for i in range(6): m.cone(q(-.2, 8.1 + i * .28, 0), q(.2, 8.2 + i * .28, 0), .215, .215, '#5a4030', None, .02)
    m.ell(q(0, 9.95, 0), (.4, .4, .32), GOLD, None, .05, gloss=.7); m.ell(q(0, 9.95, .22), (.16, .16, .14), '#6fe8ff', None, .01, em=.9)
    for i in range(6): y = 1.6 + i * .85; m.box(q(.0, y, .13), (.05, .24, .03), '#6fe8ff', None, .005, R=R @ rot(0, 0, .5 * (-1) ** i), r=.01, em=.75)
    rng = np.random.default_rng(3)
    for i in range(10): a = i * .63; H = rng.uniform(.8, 2.6); _shard(m, (np.cos(a) * .8, -.5, np.sin(a) * .6), (np.cos(a) * (1 + H * .35), H, np.sin(a) * (.8 + H * .35)), rng.uniform(.2, .45), rng)
    for i in range(9): x = -1.5 + i * .37; m.cone(q(x, 7.55, .1), q(x, 6.9 - .3 * (i % 3), .1), .07, .006, ICE, None, .03, gloss=.9)
    m.paint = frosted(.55, .5); return m
def tuskgate():
    m = Model(.07); rng = np.random.default_rng(5)
    for s in (-1, 1):
        P = [(s * (3.1 - 3.0 * np.sin(t) ** 2.4 * .92), -.5 + 6.6 * np.sin(t) ** .95, .5 * np.sin(t * 2.2) * s) for t in np.linspace(0, 1.45, 13)]; m.curve(P, list(np.linspace(.62, .1, 13)), GB, None, .05, gloss=.5)
        for i in (2, 4, 6): x, y, z = P[i]; m.cone((x, y - .12, z), (x, y + .12, z), .66 - i * .035, .64 - i * .035, IRON, None, .03, gloss=.6)
        for i in range(5): a = i * 1.25; _shard(m, (s * 3.1 + np.cos(a) * .6, -.5, np.sin(a) * .7), (s * 3.1 + np.cos(a) * 1.1, rng.uniform(.9, 2.2), np.sin(a) * 1.3), .32, rng)
        m.cone((s * 1.35, 5.0, 0), (s * 1.35, 3.6, .1), .03, .03, IRON, None, .01); lantern(m, (s * 1.35, 3.15, .1))
    m.cone((-1.9, 4.7, 0), (1.9, 4.85, 0), .17, .15, '#3a3230', None, .04); m.ell((0, 5.15, .1), (.5, .55, .5), GB2, None, .08); m.cone((0, 5.0, .4), (0, 4.65, .8), .26, .16, GB2, None, .08)
    for s in (-1, 1): m.ell((.2 * s, 5.2, .52), (.13, .12, .14), '#0a0c10', None, .03, cut=True); m.ell((.17 * s, 5.18, .45), (.1, .09, .09), '#6fe8ff', None, .01, em=1); m.tube([(.35 * s, 5.5, 0), (1.0 * s, 6.1, -.1), (1.15 * s, 6.9, .1)], [.12, .1, .02], GB, None, .04)
    m.disp = lambda P: .02 * fbm(P, 3); m.paint = frosted(.6, .45); return m
def icerock(seed=7):
    rng = np.random.default_rng(seed); m = Model(.03)
    for i in range(7): a = i / 7 * 6.283 + rng.uniform(-.3, .3); r = .0 if i == 0 else rng.uniform(.3, .55); H = rng.uniform(.55, 1.25) if i else 1.4; _shard(m, (np.cos(a) * r, -.3, np.sin(a) * r), (np.cos(a) * (r + .25), H, np.sin(a) * (r + .25)), rng.uniform(.3, .48), rng, ICE2 if i % 2 else ICE)
    m.disp = lambda P: .02 * fbm(P, 2); m.paint = icy; return m
# ---- landmarks
def hand():
    m = Model(.13); m.cone((0, -.6, 0), (.1, 1.5, .1), .85, .62, SKIN, None, .15); m.box((.1, 2.25, .15), (.88, .72, .36), SKIN, None, .2, R=rot(-.15, .1, .04), r=.25)
    for i, (x, L, b) in enumerate(((-.62, 1.0, .5), (-.18, 1.25, .35), (.28, 1.2, .55), (.72, .95, .8))): P = [(x, 2.75, .1), (x * 1.12, 2.75 + L * .85, .12 + .1 * b), (x * 1.15, 2.75 + L * 1.35, .5 + .4 * b), (x * 1.12, 2.75 + L * 1.35, 1.05 + .35 * b)]; m.tube(P, [.29, .25, .22, .14], SKIN if i % 2 else SKIN2, None, .07); m.ell(P[3], (.15, .1, .2), '#39434c', None, .03, gloss=.6)
    m.tube([(-.75, 1.75, .2), (-1.45, 2.3, .55), (-1.5, 2.95, .95)], [.33, .27, .16], SKIN, None, .1)
    th = np.linspace(0, 6.283, 14); m.curve([(-.18 * 1.05 + np.cos(t) * .3, 3.2, .12 + np.sin(t) * .3) for t in th], [.085] * 14, GOLD, None, .015, gloss=.9); m.ell((-.19, 3.2, .5), (.17, .15, .13), '#ffcf6a', None, .01, em=1)
    m.curve([(np.cos(t) * .82 + .05, 1.0 + .06 * np.sin(t * 3), np.sin(t) * .8 + .05) for t in th], [.14] * 14, IRON, None, .03, gloss=.6)
    for i in range(3): m.tube([(.75 - .2 * i, 1.0, .5 + .1 * i), (1.1 - .2 * i, .5, .9 + .1 * i), (1.5 - .1 * i, -.2, 1.2 + .2 * i)], [.07, .07, .07], IRON, None, .02)
    rng = np.random.default_rng(2)
    for i in range(9): a = i * .7; H = rng.uniform(.5, 1.3); _shard(m, (np.cos(a) * .95, -.4, np.sin(a) * .95), (np.cos(a) * (1.2 + H * .3), H, np.sin(a) * (1.2 + H * .3)), rng.uniform(.18, .34), rng)
    for x, y, z in ((-.7, 4.1, .8), (-.2, 4.35, .95), (.35, 4.3, 1.05), (.8, 3.95, 1.1)): m.cone((x, y, z), (x, y - .7, z), .08, .006, ICE, None, .04, gloss=.9)
    m.disp = lambda P: .03 * fbm(P, 3) + .012 * noise(P, 13); m.paint = frosted(.6, .45); return m
def helm():
    m = Model(.07); T = rot(-.22, .2, -.2); o = np.array([0, .95, 0], np.float32); q = lambda x, y, z: tuple(o + T @ np.array([x, y, z], np.float32))
    m.ell(q(0, .3, -.1), (1.45, 1.5, 1.55), IRON, None, .1, R=T, gloss=.65); m.ell(q(0, .1, .35), (1.15, 1.25, 1.4), '#0b0d12', None, .05, R=T, cut=True); m.ell(q(0, .1, .25), (.95, 1.1, 1.05), GB, None, .08, R=T, gloss=.35)
    for s in (-1, 1): m.ell(q(.38 * s, .25, 1.32), (.27, .22, .16), '#07090c', None, .06, R=T, cut=True); m.ell(q(.37 * s, .24, 1.2), (.19, .15, .12), '#59d9ff', None, .02, em=1); m.curve([q(1.25 * s, .75, -.1), q(2.2 * s, 1.1, .0), q(2.75 * s, 1.95, .25), q(2.6 * s, 2.9, .6)], [.36, .3, .2, .04], GB, None, .05, gloss=.5); m.cone(q(1.3 * s, .78, -.1), q(1.5 * s, .86, -.08), .42, .4, GOLD, None, .03, gloss=.7); m.box(q(.98 * s, -.45, .85), (.13, .75, .42), IRON, None, .06, R=T @ rot(0, .3 * s, 0), r=.06, gloss=.65)
    m.box(q(0, .3, 1.42), (.13, .75, .09), GOLD, None, .03, R=T, r=.04, gloss=.7); m.curve([q(np.sin(t) * 1.44, .62, -.1 + np.cos(t) * 1.52) for t in np.linspace(-1.5, 1.5, 11)], [.13] * 11, GOLD, None, .03, gloss=.7); m.curve([q(0, .3 + np.sin(t) * 1.5, -.1 + np.cos(t) * 1.55) for t in np.linspace(.3, 2.6, 11)], [.15] * 11, GOLD, None, .03, gloss=.7)
    for i in range(7): x = -.5 + i * .165; m.cone(q(x, -.62, 1.12 - abs(x) * .2), q(x, -.86, 1.14 - abs(x) * .2), .085, .06, GB, None, .02, gloss=.5)
    rng = np.random.default_rng(6)
    for i in range(10): a = i * .63 + .2; H = rng.uniform(.3, 1.0); _shard(m, (np.cos(a) * 1.4, -.4, np.sin(a) * 1.4), (np.cos(a) * (1.6 + H * .3), H, np.sin(a) * (1.6 + H * .3)), rng.uniform(.18, .34), rng)
    base = frosted(.6, .5)
    def paint(v, n, c, e, g, ao): # what is inside the helm is bone, whatever stands closest to it
        c, e, g = base(v, n, c, e, g, ao); u = (v - o) @ T; ins = ((u / np.array([1.16, 1.2, 1.5]) - np.array([0, .02, .1])) ** 2).sum(1) < 1.02; ins &= (u[:, 2] > .3) & (np.abs(u[:, 0]) < .86) & (e < .1) & (np.abs(u[:, 0]) > .15) | (u[:, 2] > .3) & (u[:, 2] < 1.36) & (np.abs(u[:, 0]) < .86) & (e < .1) & (np.abs(u[:, 1]) < 1.0)
        b = np.array(hexc(GB)) * (.55 + .5 * np.clip(ao, 0, 1))[:, None]; c = np.where(ins[:, None], b, c); g = np.where(ins, .3, g)
        for s in (-1, 1): d = np.linalg.norm((u - np.array([.38 * s, .25, 1.2])) / np.array([.3, .25, .3]), axis=1); k = np.clip((1.05 - d) * 3, 0, 1); c = c * (1 - k[:, None]) + np.array(hexc('#59d9ff')) * k[:, None]; e = np.maximum(e, k * .9)
        return c, e, g
    m.disp = lambda P: .02 * fbm(P, 3); m.paint = paint; return m
def ship():
    m = Model(.04); L = 3.3; T = rot(.1, 0, .2); o = np.array([0, .35, 0], np.float32); q = lambda x, y, z: tuple(o + T @ np.array([x, y, z], np.float32))
    for i in range(9):
        u = i / 8 * 2 - 1; P = []
        for t in np.linspace(-1, 1, 13): w = (1 - abs(t) ** 2.6) * .95 + .02; P.append(q(np.sin(u * 1.35) * w, .62 - np.cos(u * 1.35) * .75 * (1 - abs(t) ** 3) + 1.15 * abs(t) ** 4, t * L))
        m.curve(P, [.1] * 13, WD if i % 2 else '#45301f', None, .04)
    for s in (-1, 1): m.curve([q(0, 1.7, s * L), q(0, 2.6, s * (L + .3)), q(0, 3.15, s * (L + .05)), q(0, 3.0, s * (L - .3)), q(0, 2.75, s * (L - .2))], [.14, .12, .1, .08, .06], '#5b412a', None, .04)
    for z in (-2, -1, 0, 1, 2): m.box(q(0, .55, z), (.8, .035, .16), '#6b4c30', None, .01, R=T)
    m.cone(q(0, .1, 0), q(.12, 4.2, .1), .13, .1, WD, None, .03); m.cone(q(-1.55, 3.5, .2), q(1.6, 3.9, .0), .075, .065, WD, None, .03)
    for i in range(12): x = -1.4 + i * .245; l = (2.2, 1.9, 2.4, 1.2, 2.0, .8, 2.3, 1.7, 2.1, 1.1, 1.8, 2.2)[i]; m.tube([q(x, 3.56 + .1 * i / 3, .15), q(x * 1.02, 3.5 - l * .5, .42), q(x, 3.5 - l, .3)], [.125, .14, .05], '#6d2b2b' if i % 4 < 2 else '#8d846f', None, .03, wind=.35)
    for s in (-1, 1):
        for i in range(5): z = -1.7 + i * .85; m.cone(q(.96 * s * (1 - (abs(z) / L) ** 3), .72, z), q(1.04 * s * (1 - (abs(z) / L) ** 3), .72, z), .33, .3, ('#6d2b2b', '#38505f', '#85693a')[i % 3], None, .02, gloss=.4); m.ell(q(1.08 * s * (1 - (abs(z) / L) ** 3), .72, z), (.1, .1, .1), IRON, None, .02, gloss=.8)
    lantern(m, q(0, 2.35, L - .25)); lantern(m, q(-.95, 3.0, .3)); lantern(m, q(0, 2.35, -L + .1))
    rng = np.random.default_rng(8)
    for i in range(16): a = i / 16 * 6.283; H = rng.uniform(.3, .9); x, z = np.cos(a) * 1.1, np.sin(a) * 3.1; _shard(m, (x, -.4, z), (x * 1.2, H, z * 1.1), rng.uniform(.2, .38), rng)
    m.paint = frosted(.6, .5); return m
def cairn():
    rng = np.random.default_rng(3); m = Model(.04)
    for i in range(6):
        a = i / 6 * 6.283 + .3; h = 2.3 + .9 * np.sin(i * 2.1) ** 2; x, z = np.cos(a) * 1.75, np.sin(a) * 1.4; R = rot(rng.uniform(-.1, .1), -a + 1.57, rng.uniform(-.12, .12)); m.box((x, h / 2 - .4, z), (.4, h / 2 + .3, .2), STONE, None, .05, R=R, r=.12)
        for j in range(4): p = np.array([x, .55 + j * .42, z]) + R @ np.array([.04 * (-1) ** j, 0, .2]); m.box(tuple(p), (.035, .15, .035), '#7dffcf', None, .005, R=R @ rot(0, 0, .55 * (-1) ** j), r=.01, em=.95); p = np.array([x, .55 + j * .42, z]) - R @ np.array([.04 * (-1) ** j, 0, .2]); m.box(tuple(p), (.035, .15, .035), '#7dffcf', None, .005, R=R @ rot(0, 0, .55 * (-1) ** j), r=.01, em=.95)
    for i in range(16): a = i * 2.4; r = .14 + .045 * i; m.box((np.cos(a) * r, .55 - r * .6, np.sin(a) * r), tuple(rng.uniform(.16, .3, 3)), STONE if i % 2 else '#737c84', None, .03, R=rot(*rng.uniform(-1, 1, 3)), r=.06)
    m.cone((0, .4, 0), (0, 1.5, 0), .05, .04, WD, None, .02); m.ell((0, 1.62, 0), (.17, .19, .19), GB, None, .02, gloss=.4)
    m.disp = lambda P: .025 * fbm(P, 3); m.paint = frosted(.7, .5); return m
def beacon(): # whale oil and jawbones, still burning for a crew that will not come
    m = Model(.05); rng = np.random.default_rng(4)
    for i in range(4): a = i * 1.571 + .785; m.curve([(np.cos(a) * 1.7, -.5, np.sin(a) * 1.7), (np.cos(a) * 1.45, 1.4, np.sin(a) * 1.45), (np.cos(a) * .85, 2.7, np.sin(a) * .85), (np.cos(a) * 1.0, 3.7, np.sin(a) * 1.0)], [.2, .19, .15, .03], GB, None, .04, gloss=.45)
    m.cone((0, 1.7, 0), (0, 2.45, 0), .45, .95, IRON, None, .04, gloss=.6); m.cone((0, 2.25, 0), (0, 2.8, 0), .6, .85, '#120d0a', None, .02, cut=True)
    for i in range(9): a = i * .7; r = .45 * (i % 3) / 2; m.cone((np.cos(a) * r, 2.62, np.sin(a) * r), (np.cos(a) * r * .6, 3.15 + .7 * ((i * 5) % 4) / 3, np.sin(a) * r * .6), .24, .03, '#ff9a3a', None, .03, em=1)
    m.curve([(np.cos(t) * 1.05, 2.4, np.sin(t) * 1.05) for t in np.linspace(0, 6.283, 14)], [.09] * 14, IRON, None, .02, gloss=.6)
    for i in range(12): a = i * .52; r = 1.1 + .3 * (i % 3); m.cone((np.cos(a) * r, .1, np.sin(a) * r), (np.cos(a + .9) * r, .25 + .1 * (i % 2), np.sin(a + .9) * r), .11, .09, GB2 if i % 2 else WD, None, .03)
    for i in range(3): a = i * 2.1 + .4; m.cone((np.cos(a) * 1.9, -.2, np.sin(a) * 1.9), (np.cos(a) * 1.92, .65, np.sin(a) * 1.92), .32, .3, '#5a4028', None, .02); m.cone((np.cos(a) * 1.9, .15, np.sin(a) * 1.9), (np.cos(a) * 1.9, .22, np.sin(a) * 1.9), .34, .34, IRON, None, .01, gloss=.6)
    m.disp = lambda P: .012 * fbm(P, 4) * (P[:, 1] < 2); m.paint = frosted(.6, .5); return m
def shield():
    m = Model(.05); T = rot(-.42, .1, .05); o = np.array([0, 1.75, -.1], np.float32); q = lambda x, y, z: tuple(o + T @ np.array([x, y, z], np.float32)); rng = np.random.default_rng(5)
    m.ell(q(0, 0, 0), (2.35, 2.35, .3), '#5a3f2a', None, .04, R=T); 
    for i in range(9): x = -2.0 + i * .5; h = np.sqrt(max(2.3 ** 2 - x * x, 0)); m.box(q(x, 0, .22), (.225, h * .96, .1), '#6a4a30' if i % 2 else '#7b3a34', None, .02, R=T, r=.03)
    m.curve([q(np.cos(t) * 2.32, np.sin(t) * 2.32, .15) for t in np.linspace(0, 6.283, 28)], [.19] * 28, IRON, None, .03, gloss=.65); m.ell(q(0, 0, .3), (.72, .72, .42), IRON, None, .06, R=T, gloss=.7); m.ell(q(0, 0, .68), (.26, .26, .14), '#b98aff', None, .01, R=T, em=1)
    for i in range(6): a = i / 6 * 6.283; m.cone(q(np.cos(a) * .7, np.sin(a) * .7, .34), q(np.cos(a) * 2.2, np.sin(a) * 2.2, .28), .12, .08, GOLD, None, .03, gloss=.7); m.ell(q(np.cos(a + .52) * 1.5, np.sin(a + .52) * 1.5, .34), (.12, .12, .07), '#b98aff', None, .01, R=T, em=.9)
    for i, (x, y) in enumerate(((-1.2, .8), (.9, 1.2), (1.4, -.4))): m.cone(q(x, y, .2), q(x * 1.15, y * 1.15 + .1, 1.9), .06, .05, WD, None, .02); [m.cone(q(x * 1.13, y * 1.13 + .1, 1.6), q(x * 1.13 + d, y * 1.13 + .1, 2.0), .1, .01, '#3a3a40', None, .03) for d in (-.14, .14)]
    m.cone((-1.5, -.4, -1.2), (-.9, 2.0, -.7), .3, .22, STONE, None, .06); m.cone((1.4, -.4, -1.3), (1.0, 2.0, -.7), .32, .22, STONE, None, .06)
    for i in range(12): a = i * .53; H = rng.uniform(.3, 1.0); _shard(m, (np.cos(a) * 1.9, -.4, np.sin(a) * 1.0), (np.cos(a) * 2.1, H, np.sin(a) * 1.25), rng.uniform(.18, .32), rng)
    m.disp = lambda P: .012 * fbm(P, 3); m.paint = frosted(.6, .55); return m
