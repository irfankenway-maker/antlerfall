"""Wystan, the Thornblade: hooded hunter, bark and leather, thorns growing out of his left arm. Blade is its own model."""
import numpy as np
from sdf import Model, noise, fbm, rot, hexc
def lr(fn):
    for sd, s in (('L', 1), ('R', -1)): fn(sd, s)
LE, LE2, CL, CL2, SK, BO, TH, ME = '#4a3021', '#2e2019', '#26352f', '#1a2522', '#a57f68', '#cbb98e', '#ff2a3c', '#8d8f8a'

def skeleton(m):
    b = m.bone
    b('hips', None, (0, 1.0, 0)); b('spine', 'hips', (0, 1.12, -.01)); b('chest', 'spine', (0, 1.32, -.01)); b('neck', 'chest', (0, 1.53, -.01)); b('head', 'neck', (0, 1.62, .015))
    for sd, s in (('L', 1), ('R', -1)):
        b('sh' + sd, 'chest', (.06 * s, 1.47, -.01)); b('ua' + sd, 'sh' + sd, (.2 * s, 1.46, -.01)); b('fa' + sd, 'ua' + sd, (.37 * s, 1.24, -.01)); b('ha' + sd, 'fa' + sd, (.53 * s, 1.03, .03))
    for sd, s in (('L', 1), ('R', -1)):
        b('th' + sd, 'hips', (.1 * s, .96, 0)); b('sn' + sd, 'th' + sd, (.12 * s, .52, .02)); b('ft' + sd, 'sn' + sd, (.13 * s, .1, -.02))

def finish(m):
    m.disp = lambda P: .0035 * noise(P, 30) + .0025 * noise(P * np.array([1, .25, 1], np.float32), 45)
    m.paint = lambda v, n, c, e, g, ao: (c * (.85 + .28 * fbm(v, 14)[:, None]), e, g)
    return m

def hero():
    m = Model(.03); skeleton(m)
    # torso
    m.ell((0, 1.38, 0), (.19, .17, .125), LE, 'chest', .06); m.cone((0, 1.25, 0), (0, 1.12, 0), .135, .125, LE, 'spine', .06); m.ell((0, 1.0, 0), (.155, .11, .12), CL2, 'hips', .05)
    m.ell((0, 1.4, .075), (.14, .11, .06), LE2, 'chest', .02)
    for i in range(3): # rib-like chest straps
        y = 1.45 - i * .075; m.tube([(-.16, y, .07), (0, y - .035, .142), (.16, y, .07)], [.014, .017, .014], BO, 'chest', .01, gloss=.5)
    m.tube([(.17, 1.52, .04), (.02, 1.3, .15), (-.14, 1.1, .1)], [.022, .024, .022], '#6a4327', 'chest', .008, gloss=.4)
    m.tube([(-.145, 1.07, .02), (-.1, 1.06, .11), (0, 1.055, .135), (.1, 1.06, .11), (.145, 1.07, .02), (.1, 1.06, -.1), (0, 1.06, -.13), (-.1, 1.06, -.1), (-.145, 1.07, .02)], [.026] * 9, '#5a3820', 'hips', .008, gloss=.5)
    m.ell((0, 1.055, .15), (.04, .035, .02), BO, 'hips', .006, gloss=.8); m.box((-.15, 1.0, .06), (.045, .055, .035), '#5a3820', 'hips', .01, r=.015); m.box((.155, 1.0, -.03), (.04, .06, .05), '#4d311d', 'hips', .01, r=.015)
    # neck, head, hood
    m.cone((0, 1.5, -.01), (0, 1.6, .01), .062, .055, SK, 'neck', .02)
    m.ell((0, 1.70, .025), (.082, .11, .095), '#4a352b', 'head', .02); m.ell((0, 1.635, .062), (.062, .055, .058), '#1d130e', 'head', .02) # beard
    m.cone((0, 1.70, .11), (0, 1.675, .132), .014, .018, '#4a352b', 'head', .012)
    lr(lambda sd, s: m.ell((.032 * s, 1.712, .108), (.0165, .011, .012), '#ff5a48', 'head', .003, em=.9))
    lr(lambda sd, s: m.ell((.032 * s, 1.714, .108), (.0175, .0115, .013), '#ff5a48', 'head', .003, em=1))
    # arms
    def arm(sd, s):
        a, e, h = (.2 * s, 1.46, -.01), (.37 * s, 1.24, -.01), (.53 * s, 1.03, .03)
        m.cone((.07 * s, 1.46, -.01), a, .08, .078, LE, 'sh' + sd, .04); m.cone(a, e, .07, .05, CL, 'ua' + sd, .03); m.cone(e, h, .052, .038, LE, 'fa' + sd, .02)
        m.cone((.43 * s, 1.165, 0), (.505 * s, 1.065, .025), .058, .046, LE2, 'fa' + sd, .01, gloss=.4)
        m.ell((.555 * s, .995, .04), (.04, .05, .04), LE2, 'ha' + sd, .015); m.cone((.55 * s, .99, .06), (.575 * s, .94, .06), .024, .018, LE2, 'ha' + sd, .015)
    lr(arm)
    t = np.linspace(0, 1, 26); A = np.array([.2, 1.46, -.01]); E = np.array([.37, 1.24, -.01]); Hh = np.array([.53, 1.03, .03])
    for ph in (0, np.pi):
        pts = [];
        for u in t:
            c = A + (E - A) * min(u * 2, 1) + (Hh - E) * max(u * 2 - 1, 0); r = .082 - .03 * u; an = u * 13 + ph; pts.append(c + np.array([.77, .64, 0]) * np.cos(an) * r * np.array([1, 1, 1]) + np.array([0, 0, 1]) * np.sin(an) * r)
        for bn, sl in (('uaL', slice(0, 14)), ('faL', slice(13, 26))): m.curve([tuple(p) for p in pts[sl]], [.014] * len(pts[sl]), '#3d1c1a' if ph else '#51261f', bn, .006, gloss=.5)
        for j in range(1, 25, 3):
            c = A + (E - A) * min(t[j] * 2, 1) + (Hh - E) * max(t[j] * 2 - 1, 0); o = (pts[j] - c); o /= np.linalg.norm(o); m.cone(tuple(pts[j]), tuple(pts[j] + o * .06 + np.array([0, .02, 0])), .013, .002, TH, 'uaL' if j < 13 else 'faL', .005, em=.7)
    for i in range(5): m.tube([(.17 + .03 * i, 1.53 - .01 * i, -.04 + .02 * i), (.2 + .045 * i, 1.63 - .018 * i, -.06 + .02 * i), (.24 + .05 * i, 1.68 - .035 * i, -.1 + .03 * i)], [.022, .014, .002], '#4a211c', 'shL', .012, gloss=.5)
    # legs
    def leg(sd, s):
        h, k, a = (.1 * s, .96, 0), (.12 * s, .52, .02), (.13 * s, .1, -.02)
        m.cone(h, k, .095, .06, '#2c2723', 'th' + sd, .03); m.cone(k, a, .062, .045, LE2, 'sn' + sd, .02); m.cone((.12 * s, .47, .02), (.13 * s, .14, -.015), .072, .056, LE, 'sn' + sd, .015, gloss=.35)
        m.ell((.12 * s, .53, .06), (.05, .06, .035), '#5b4a34', 'sn' + sd, .012); m.cone((.13 * s, .055, -.04), (.14 * s, .05, .13), .055, .045, LE2, 'ft' + sd, .03, gloss=.35)
        for i in range(3): m.tube([(.06 * s, .4 - i * .1, .03), (.125 * s, .4 - i * .1, .085), (.185 * s, .4 - i * .1, .02)], [.01] * 3, '#7a5a35', 'sn' + sd, .005)
    lr(leg)
    m.disp = lambda P: .0035 * noise(P, 30) + .0025 * noise(P * np.array([1, .25, 1], np.float32), 45)
    def paint(v, n, c, e, g, ao): return c * (.85 + .28 * fbm(v, 14)[:, None]), e, g
    m.paint = paint
    return m


CLOTH = [('#3b3a30', '#29291f'), ('#26352f', '#1a2522'), ('#3a2f22', '#241d15'), ('#2b1418', '#190b0f')]
def hood(t):
    """0 rain hood, 1 with a young crown, 2 a stag's brow, 3 the thorn crown"""
    m = Model(.03); skeleton(m); C, C2 = CLOTH[t]
    m.ell((0, 1.745, -.015), (.132, .137, .142), C, 'head', .03); m.ell((0, 1.69, .115), (.092, .12, .115), C2, 'head', .02, cut=True); m.ell((0, 1.68, .02), (.098, .13, .105), C2, 'head', .02, cut=True)
    m.cone((0, 1.83, .02), (0, 1.79, -.2 - .03 * t), .08, .02, C, 'head', .05); m.tube([(-.106, 1.72, .075), (-.084, 1.83, .118), (0, 1.875, .14), (.084, 1.83, .118), (.106, 1.72, .075)], [.02, .024, .027, .024, .02], C, 'head', .015)
    m.ell((0, 1.555, -.01), (.165, .062, .135), C, 'chest', .04); m.ell((0, 1.52, .06), (.14, .062, .1), C2, 'chest', .03)
    if t == 1: lr(lambda sd, s: (m.tube([(.08 * s, 1.845, .03), (.15 * s, 1.95, -.01), (.175 * s, 2.07, .03)], [.018, .015, .003], BO, 'head', .01, gloss=.5), m.cone((.145 * s, 1.94, -.005), (.23 * s, 1.98, -.03), .012, .002, BO, 'head', .008, gloss=.5)))
    if t == 2:
        m.ell((0, 1.845, .085), (.092, .05, .085), BO, 'head', .015, gloss=.6); m.cone((0, 1.85, .12), (0, 1.79, .235), .056, .03, BO, 'head', .02, gloss=.6)
        lr(lambda sd, s: (m.ell((.052 * s, 1.842, .155), (.022, .017, .02), '#120a06', 'head', .006, cut=True), m.tube([(.075 * s, 1.88, .06), (.18 * s, 1.99, .0), (.27 * s, 2.09, .02), (.29 * s, 2.23, .09)], [.024, .021, .016, .003], '#b99a5a', 'head', .01, gloss=.6), m.cone((.17 * s, 1.98, .005), (.16 * s, 2.13, .06), .014, .002, '#b99a5a', 'head', .008), m.cone((.26 * s, 2.08, .02), (.36 * s, 2.13, -.02), .013, .002, '#b99a5a', 'head', .008)))
    if t == 3:
        for i in range(11): a = i / 11 * 6.283; x, z = np.sin(a), np.cos(a); h = .2 + .1 * abs(x) + .03 * (i % 2); m.cone((x * .115, 1.82, -.01 + z * .125), (x * (.17 + .05 * abs(x)), 1.84 + h, -.02 + z * .16), .02, .002, '#4a1a1e', 'head', .008, gloss=.6); m.cone((x * .15, 1.83 + h * .62, -.015 + z * .148), (x * (.172 + .05 * abs(x)), 1.85 + h, -.02 + z * .162), .012, .002, TH, 'head', .004, em=.9)
        m.tube([(np.sin(a) * .122, 1.82, -.01 + np.cos(a) * .132) for a in np.linspace(0, 6.283, 13)], [.021] * 13, '#4a1a1e', 'head', .008, gloss=.6)
        lr(lambda sd, s: (m.tube([(.1 * s, 1.86, 0), (.24 * s, 1.98, -.05), (.33 * s, 2.13, -.03), (.32 * s, 2.32, .05)], [.026, .023, .017, .003], '#5b2226', 'head', .01, gloss=.6), m.cone((.23 * s, 1.97, -.05), (.25 * s, 2.17, .04), .015, .002, TH, 'head', .006, em=.6), m.cone((.32 * s, 2.11, -.03), (.45 * s, 2.2, -.08), .014, .002, TH, 'head', .006, em=.6)))
    return finish(m)
def coat(t):
    """0 oiled coat, 1 with bark on one shoulder, 2 bronze and bone, 3 the briar mantle"""
    m = Model(.02); skeleton(m); C, C2 = CLOTH[t]; n = 12
    for i in range(n):
        a = i / n * 2 * np.pi + .26; x, z = np.sin(a), np.cos(a); L = (.36 if abs(z) < .8 else .3) + (.05 if t > 1 else 0); bn = 'thL' if x > .25 else 'thR' if x < -.25 else 'hips'
        m.tube([(x * .135, 1.02, z * .11), (x * .18, .86, z * .155), (x * .215, 1.0 - L - .05 * (i % 2), z * .19)], [.047, .045, .018], C if i % 2 else C2, bn, .02, wind=.2)
        if t == 2 and i % 2: m.ell((x * .185, .86, z * .165), (.03, .05, .03), '#b98a3e', bn, .01, gloss=.8)
        if t == 3: m.tube([(x * .19, .84, z * .17), (x * .225, 1.02 - L, z * .2)], [.012, .004], TH, bn, .005, em=.55, wind=.2)
    m.ell((0, 1.395, .005), (.197, .15, .135), C, 'chest', .03); m.cone((0, 1.27, 0), (0, 1.1, 0), .143, .135, C2, 'spine', .04)
    lr(lambda sd, s: m.cone((.07 * s, 1.462, -.01), (.2 * s, 1.462, -.01), .086, .086, C, 'sh' + sd, .03))
    if t == 0: lr(lambda sd, s: m.ell((.215 * s, 1.48, -.01), (.1, .05, .1), C2, 'sh' + sd, .03))
    if t == 1:
        for i, (y, r) in enumerate([(1.535, .1), (1.475, .105), (1.41, .095)]): m.ell((-.215 - i * .03, y - .01, -.01), (r, .032, r * 1.05), '#6b5a40' if i % 2 else '#54452f', 'uaR' if i else 'shR', .012, R=rot(0, 0, .55), gloss=.35)
        for i in range(4): m.cone((-.17 - .04 * i, 1.57 - .012 * i, -.05), (-.2 - .06 * i, 1.67 - .02 * i, -.12), .016, .003, BO, 'shR', .01, gloss=.5)
    if t == 2:
        BZ = '#b98a3e'
        for sd, s in (('L', 1), ('R', -1)):
            for i, (y, r) in enumerate([(1.55, .118), (1.485, .122), (1.415, .108)]): m.ell(((.215 + i * .034) * s, y - .01, -.01), (r, .03, r * 1.05), BZ if i % 2 == 0 else '#d8cba6', ('ua' if i else 'sh') + sd, .008, R=rot(0, 0, -.55 * s), gloss=.8)
            m.tube([(.25 * s, 1.58, -.02), (.34 * s, 1.68, -.04), (.36 * s, 1.8, .0)], [.022, .016, .003], '#d8cba6', 'sh' + sd, .01, gloss=.6)
        m.ell((0, 1.41, .085), (.135, .11, .065), BZ, 'chest', .012, gloss=.85); m.ell((0, 1.42, .15), (.034, .045, .02), '#74d6c4', 'chest', .004, em=.7); 
        for i in range(3): m.ell((0, 1.27 - i * .062, .125), (.1 - .012 * i, .028, .03), BZ if i % 2 else '#d8cba6', 'spine', .008, gloss=.8)
    if t == 3:
        for i in range(13):
            a = (i / 12 * 2 - 1) * 2.25; x, z = np.sin(a), -np.cos(a); h = .13 + .13 * (1 - abs(i / 12 * 2 - 1)); m.tube([(x * .14, 1.52, z * .11), (x * .24, 1.58 + h * .5, z * .19 - .02), (x * .3, 1.6 + h, z * .23 - .05)], [.03, .02, .002], '#4a1a1e', 'chest', .012, gloss=.55); m.cone((x * .26, 1.59 + h * .66, z * .205 - .03), (x * .302, 1.605 + h, z * .232 - .05), .012, .002, TH, 'chest', .004, em=.85)
        for sd, s in (('L', 1), ('R', -1)):
            for i in range(3): m.ell(((.215 + i * .034) * s, 1.535 - i * .065, -.01), (.112 - .004 * i, .032, .115), '#571e24' if i % 2 else '#3a1216', ('ua' if i else 'sh') + sd, .012, R=rot(0, 0, -.55 * s), gloss=.55); m.cone(((.29 + i * .03) * s, 1.55 - i * .07, -.02), ((.4 + i * .035) * s, 1.63 - i * .07, -.06), .022, .002, TH, ('ua' if i else 'sh') + sd, .006, em=.5)
        for i in range(4): y = 1.46 - i * .07; m.tube([(-.13, y, .095), (0, y - .03, .15), (.13, y, .095)], [.009, .012, .009], TH, 'chest' if i < 3 else 'spine', .005, em=.75)
    return finish(m)

def blade(t=0):
    """grip at the origin, blade along +y, edge towards +z. 0 worn iron, 1 river steel, 2 gilded bone, 3 living briar"""
    m = Model(.01); ST, ED, EM, BO = [('#59615f', '#c9cfca', .12, '#cbb98e'), ('#51686a', '#6ff0dc', .7, '#cbb98e'), ('#cfc09a', '#ffbe4a', .8, '#c8923a'), ('#3a1519', '#ff2a3c', 1, '#6b1f27')][t]; wide = [.86, 1, 1.16, 1.2][t]
    m.cone((0, -.09, 0), (0, .09, 0), .017, .017, '#3a2418', None); m.ell((0, -.11, 0), (.026, .03, .026), BO, None, gloss=.6)
    m.tube([(0, .1, -.07), (0, .085, 0), (0, .12, .09)], [.008, .022, .006], BO, None, .012, gloss=.6)
    P = [(0, .1 + .84 * t, .02 + .17 * t * t - .02 * np.sin(t * 3.1)) for t in np.linspace(0, 1, 9)]
    W = [w * wide for w in [.034, .04, .044, .045, .043, .038, .03, .018, .003]]
    for i in range(8): # flat blade from flattened ellipsoids along the curve
        a, b = np.array(P[i]), np.array(P[i + 1]); c = (a + b) / 2; L = np.linalg.norm(b - a); th = np.arctan2(b[2] - a[2], b[1] - a[1]); w = (W[i] + W[i + 1]) / 2
        m.ell(tuple(c), (.0095, L * .85, w), ST, None, .012, R=rot(th, 0, 0), gloss=1)
        m.ell(tuple(c + np.array([0, -np.sin(th), np.cos(th)]) * w * .72), (.006, L * .7, w * .34), ED, None, .006, R=rot(th, 0, 0), em=EM, gloss=1)
    for i in (2, 4, 6): c = np.array(P[i]); m.cone(tuple(c + [0, 0, -W[i] * .8]), tuple(c + [0, .07, -W[i] - .055]), .013, .002, ST, None, .01, gloss=1)
    if t > 0: m.tube([(0, .1, -.09), (0, .12, -.15), (0, .2, -.17)], [.014, .012, .002], BO, None, .008, gloss=.7); m.cone((0, .11, .08), (0, .2, .15), .014, .002, BO, None, .008, gloss=.7)
    if t == 2:
        for i in range(1, 7): c = np.array(P[i]); m.ell(tuple(c), (.014, .018, .014), '#ffbe4a', None, .004, em=.6)
        m.ell((0, .1, 0), (.03, .03, .035), BO, None, gloss=.9)
    if t == 3:
        for i in range(1, 8): c = np.array(P[i]); m.cone(tuple(c + [0, 0, -W[i] * .8]), tuple(c + [0, .05, -W[i] - .075]), .015, .002, '#5b2226', None, .008, gloss=.7); m.cone(tuple(c + [0, 0, W[i] * .7]), tuple(c + [0, .06, W[i] + .045]), .014, .002, ED, None, .008, em=.8)
        m.curve([(np.cos(u * 14) * .024, -.08 + u * .5, np.sin(u * 14) * .03 + .01) for u in np.linspace(0, 1, 22)], [.008] * 22, '#7a2a30', None, .004)
    return m
