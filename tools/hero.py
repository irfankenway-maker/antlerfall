"""Wystan, the Thornblade: hooded hunter, bark and leather, thorns growing out of his left arm. Blade is its own model."""
import numpy as np
from sdf import Model, noise, fbm, rot, hexc
def lr(fn):
    for sd, s in (('L', 1), ('R', -1)): fn(sd, s)
LE, LE2, CL, CL2, SK, BO, TH, ME = '#4a3021', '#2e2019', '#26352f', '#1a2522', '#a57f68', '#cbb98e', '#ff2a3c', '#8d8f8a'

def hero():
    m = Model(.03); b = m.bone
    b('hips', None, (0, 1.0, 0)); b('spine', 'hips', (0, 1.12, -.01)); b('chest', 'spine', (0, 1.32, -.01)); b('neck', 'chest', (0, 1.53, -.01)); b('head', 'neck', (0, 1.62, .015))
    for sd, s in (('L', 1), ('R', -1)):
        b('sh' + sd, 'chest', (.06 * s, 1.47, -.01)); b('ua' + sd, 'sh' + sd, (.2 * s, 1.46, -.01)); b('fa' + sd, 'ua' + sd, (.37 * s, 1.24, -.01)); b('ha' + sd, 'fa' + sd, (.53 * s, 1.03, .03))
    for sd, s in (('L', 1), ('R', -1)):
        b('th' + sd, 'hips', (.1 * s, .96, 0)); b('sn' + sd, 'th' + sd, (.12 * s, .52, .02)); b('ft' + sd, 'sn' + sd, (.13 * s, .1, -.02))
    # torso
    m.ell((0, 1.38, 0), (.19, .17, .125), LE, 'chest', .06); m.cone((0, 1.25, 0), (0, 1.12, 0), .135, .125, LE, 'spine', .06); m.ell((0, 1.0, 0), (.155, .11, .12), CL2, 'hips', .05)
    m.ell((0, 1.4, .075), (.14, .11, .06), LE2, 'chest', .02)
    for i in range(3): # rib-like chest straps
        y = 1.45 - i * .075; m.tube([(-.16, y, .07), (0, y - .035, .142), (.16, y, .07)], [.014, .017, .014], BO, 'chest', .01, gloss=.5)
    m.tube([(.17, 1.52, .04), (.02, 1.3, .15), (-.14, 1.1, .1)], [.022, .024, .022], '#6a4327', 'chest', .008, gloss=.4)
    m.tube([(-.145, 1.07, .02), (-.1, 1.06, .11), (0, 1.055, .135), (.1, 1.06, .11), (.145, 1.07, .02), (.1, 1.06, -.1), (0, 1.06, -.13), (-.1, 1.06, -.1), (-.145, 1.07, .02)], [.026] * 9, '#5a3820', 'hips', .008, gloss=.5)
    m.ell((0, 1.055, .15), (.04, .035, .02), BO, 'hips', .006, gloss=.8); m.box((-.15, 1.0, .06), (.045, .055, .035), '#5a3820', 'hips', .01, r=.015); m.box((.155, 1.0, -.03), (.04, .06, .05), '#4d311d', 'hips', .01, r=.015)
    # coat skirts
    for i in range(12):
        a = i / 12 * 2 * np.pi + .26; x, z = np.sin(a), np.cos(a); L = .36 if abs(z) < .8 else .3
        bn = 'thL' if x > .25 else 'thR' if x < -.25 else 'hips'
        m.tube([(x * .135, 1.02, z * .11), (x * .18, .86, z * .155), (x * .215, 1.0 - L - .05 * (i % 2), z * .19)], [.045, .043, .018], CL if i % 2 else CL2, bn, .02, wind=.2)
    # neck, head, hood
    m.cone((0, 1.5, -.01), (0, 1.6, .01), .062, .055, SK, 'neck', .02)
    m.ell((0, 1.70, .025), (.082, .11, .095), SK, 'head', .02); m.ell((0, 1.635, .062), (.062, .055, .058), '#35231a', 'head', .02) # beard
    m.cone((0, 1.70, .11), (0, 1.675, .132), .014, .018, SK, 'head', .012)
    lr(lambda sd, s: m.ell((.032 * s, 1.712, .108), (.0165, .011, .012), '#ff5a48', 'head', .003, em=.9))
    H = Model(.03)
    m.ell((0, 1.745, -.015), (.125, .13, .135), CL, 'head', .03); m.ell((0, 1.70, .1), (.088, .115, .1), CL2, 'head', .025, cut=True)
    # put the face back after hollowing the hood
    m.ell((0, 1.70, .03), (.076, .1, .085), SK, 'head', .008); m.ell((0, 1.632, .066), (.058, .05, .052), '#35231a', 'head', .02); m.cone((0, 1.70, .108), (0, 1.678, .13), .012, .015, SK, 'head', .012)
    lr(lambda sd, s: m.ell((.032 * s, 1.714, .108), (.0175, .0115, .013), '#ff5a48', 'head', .003, em=1))
    m.cone((0, 1.82, .02), (0, 1.80, -.17), .075, .02, CL, 'head', .05); m.tube([(-.1, 1.74, .07), (-.075, 1.83, .1), (0, 1.865, .115), (.075, 1.83, .1), (.1, 1.74, .07)], [.02, .022, .024, .022, .02], CL, 'head', .015)
    m.ell((0, 1.555, -.01), (.155, .06, .125), CL, 'chest', .04); m.ell((0, 1.52, .06), (.13, .06, .09), CL2, 'chest', .03)
    # small antler crown on the hood
    lr(lambda sd, s: (m.tube([(.075 * s, 1.835, .03), (.14 * s, 1.93, -.01), (.165 * s, 2.03, .03)], [.017, .014, .003], BO, 'head', .01, gloss=.5), m.cone((.135 * s, 1.92, -.005), (.21 * s, 1.955, -.03), .011, .002, BO, 'head', .008, gloss=.5)))
    # arms
    def arm(sd, s):
        a, e, h = (.2 * s, 1.46, -.01), (.37 * s, 1.24, -.01), (.53 * s, 1.03, .03)
        m.cone((.07 * s, 1.46, -.01), a, .08, .078, LE, 'sh' + sd, .04); m.cone(a, e, .07, .05, CL, 'ua' + sd, .03); m.cone(e, h, .052, .038, LE, 'fa' + sd, .02)
        m.cone((.43 * s, 1.165, 0), (.505 * s, 1.065, .025), .058, .046, LE2, 'fa' + sd, .01, gloss=.4)
        m.ell((.555 * s, .995, .04), (.04, .05, .04), LE2, 'ha' + sd, .015); m.cone((.55 * s, .99, .06), (.575 * s, .94, .06), .024, .018, LE2, 'ha' + sd, .015)
    lr(arm)
    # right shoulder: bark plates. left arm: living thorns
    for i, (y, r) in enumerate([(1.535, .1), (1.475, .105), (1.41, .095)]): m.ell((-.215 - i * .03, y - .01, -.01), (r, .032, r * 1.05), '#5b4a34' if i % 2 else '#493a29', 'uaR' if i else 'shR', .012, R=rot(0, 0, .55), gloss=.3)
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

def blade():
    """grip at the origin, blade along +y, edge towards +z"""
    m = Model(.01)
    m.cone((0, -.09, 0), (0, .09, 0), .017, .017, '#3a2418', None); m.ell((0, -.11, 0), (.026, .03, .026), BO, None, gloss=.6)
    m.tube([(0, .1, -.07), (0, .085, 0), (0, .12, .09)], [.008, .022, .006], BO, None, .012, gloss=.6)
    P = [(0, .1 + .84 * t, .02 + .17 * t * t - .02 * np.sin(t * 3.1)) for t in np.linspace(0, 1, 9)]
    W = [.034, .04, .044, .045, .043, .038, .03, .018, .003]
    for i in range(8): # flat blade from flattened ellipsoids along the curve
        a, b = np.array(P[i]), np.array(P[i + 1]); c = (a + b) / 2; L = np.linalg.norm(b - a); th = np.arctan2(b[2] - a[2], b[1] - a[1]); w = (W[i] + W[i + 1]) / 2
        m.ell(tuple(c), (.0095, L * .85, w), '#59615f', None, .012, R=rot(th, 0, 0), gloss=1)
        m.ell(tuple(c + np.array([0, -np.sin(th), np.cos(th)]) * w * .72), (.006, L * .7, w * .34), TH, None, .006, R=rot(th, 0, 0), em=.85, gloss=1)
    for i in (2, 4, 6): c = np.array(P[i]); m.cone(tuple(c + [0, 0, -W[i] * .8]), tuple(c + [0, .07, -W[i] - .055]), .013, .002, '#59615f', None, .01, gloss=1)
    return m
