"""Maud, last Bellwarden of Lanternrest: broad, loud, copper-haired, with a cracked church bell on a chain. Same bones as the hunter."""
import numpy as np
from sdf import Model, noise, fbm, rot
from hero import skeleton, lr
OC, OC2, IR, IR2, BZ, BZ2, FU, FU2, HA, SK, LE, WX = '#a37a3c', '#6d5230', '#5d6462', '#3c4341', '#b9883c', '#7a5a2a', '#6a5a48', '#8f7c62', '#c2521c', '#dcaa8c', '#3f2a1b', '#ffc268'

def maud():
    m = Model(.035); skeleton(m)
    # a barrel of a body under a wadded coat
    m.ell((0, 1.36, .0), (.245, .19, .175), OC2, 'chest', .06); m.cone((0, 1.25, .005), (0, 1.1, .01), .2, .2, OC2, 'spine', .07); m.ell((0, 1.0, 0), (.215, .13, .175), LE, 'hips', .06)
    m.ell((0, 1.37, .085), (.18, .14, .1), IR, 'chest', .012, gloss=.75) # breastplate
    for i in range(3): m.ell((0, 1.23 - i * .06, .115 + .008 * i), (.17 - .012 * i, .032, .085), IR if i % 2 else IR2, 'spine', .008, gloss=.75)
    m.ell((0, 1.385, .185), (.05, .055, .02), BZ, 'chest', .006, gloss=.9, em=.0); m.ell((0, 1.335, .188), (.066, .016, .02), BZ, 'chest', .006, gloss=.9); m.ell((0, 1.315, .19), (.016, .016, .014), WX, 'chest', .003, em=.8) # the sign of the bell
    # belt with a lantern and keys
    m.tube([(np.sin(a) * .222, 1.06, np.cos(a) * .185) for a in np.linspace(0, 6.283, 15)], [.034] * 15, LE, 'hips', .01, gloss=.5); m.ell((0, 1.06, .2), (.055, .045, .022), BZ, 'hips', .006, gloss=.9)
    m.cone((-.25, .98, .07), (-.25, .87, .07), .042, .046, WX, 'hips', .004, em=1); m.ell((-.25, 1.0, .07), (.056, .02, .056), IR2, 'hips', .006, gloss=.7); m.ell((-.25, .85, .07), (.06, .018, .06), IR2, 'hips', .006, gloss=.7)
    for i in range(4): a = i * 1.571 + .5; m.cone((-.25 + np.sin(a) * .05, .99, .07 + np.cos(a) * .05), (-.25 + np.sin(a) * .053, .86, .07 + np.cos(a) * .053), .008, .008, IR2, 'hips', .003, gloss=.7)
    m.box((.24, .97, .04), (.05, .07, .06), LE, 'hips', .01, r=.02)
    # skirts of the coat, ochre and heavy
    n = 13
    for i in range(n):
        a = i / n * 6.283 + .24; x, z = np.sin(a), np.cos(a); L = .5 if abs(z) < .85 else .42; bn = 'thL' if x > .3 else 'thR' if x < -.3 else 'hips'
        for k in range(3): t0, t1 = k / 3, (k + 1.12) / 3; r = lambda t: .2 + .1 * t ** .8 + .012 * (i % 2); t = (t0 + t1) / 2; m.box((x * r(t), 1.05 - (L + .02) * t, z * r(t) * .86), (.062 + .012 * t, (L + .02) * (t1 - t0) / 2, .016), OC if i % 2 else OC2, bn, .012, R=rot(0, a, 0) @ rot(-.2, 0, 0), r=.012, wind=.12)
        m.box((x * .315, 1.045 - L, z * .27), (.072, .016, .02), BZ, bn, .006, R=rot(0, a, 0) @ rot(-.2, 0, 0), r=.008, gloss=.7, wind=.12)
    # a fur mantle
    for i in range(16):
        a = i / 16 * 6.283; x, z = np.sin(a), np.cos(a); r = 1 + .1 * (i % 2)
        if z > .6: continue
        m.cone((x * .13, 1.525, z * .1 - .01), (x * .265 * r, 1.44 - .03 * abs(z), z * .2 * r - .015), .062, .03, FU if i % 2 else FU2, 'chest', .025)
        m.cone((x * .2, 1.5, z * .15 - .01), (x * .31 * r, 1.385, z * .235 * r - .015), .032, .006, FU2 if i % 2 else FU, 'chest', .015)
    # head: round, broad, red braids; eyebrows like thatch
    m.cone((0, 1.5, 0), (0, 1.62, .01), .082, .08, SK, 'neck', .02); m.ell((0, 1.71, .015), (.108, .125, .112), SK, 'head', .02); m.ell((0, 1.655, .055), (.08, .06, .068), SK, 'head', .025)
    m.ell((0, 1.705, .13), (.021, .024, .022), '#d08d70', 'head', .012); lr(lambda sd, s: (m.ell((.055 * s, 1.68, .1), (.03, .026, .022), '#cf7f63', 'head', .012), m.ell((.043 * s, 1.727, .112), (.024, .015, .013), '#5a3526', 'head', .004), m.ell((.043 * s, 1.726, .12), (.0145, .011, .0095), '#f3ead8', 'head', .002), m.ell((.041 * s, 1.726, .1275), (.0075, .0095, .005), '#0f1a16', 'head', .001), m.cone((.016 * s, 1.749, .128), (.078 * s, 1.763, .1), .0145, .010, '#8f3510', 'head', .003)))
    m.cone((-.036, 1.65, .116), (.038, 1.654, .115), .0105, .009, '#6e2418', 'head', .003)
    m.ell((0, 1.765, -.035), (.122, .108, .118), HA, 'head', .008)
    lr(lambda sd, s: (m.tube([(.108 * s, 1.77, -.02), (.135 * s, 1.68, -.015), (.15 * s, 1.58, .03), (.158 * s, 1.5, .115), (.155 * s, 1.4, .185), (.15 * s, 1.3, .2)], [.028, .034, .036, .034, .032, .024], HA, 'chest', .012), m.ell((.15 * s, 1.275, .202), (.026, .02, .026), BZ, 'chest', .004, gloss=.9)))
    lr(lambda sd, s: [m.ell((.156 * s, 1.56 - i * .058, .06 + i * .034), (.043, .024, .04), '#e06a28' if i % 2 else HA, 'chest', .008) for i in range(5)])
    m.tube([(np.sin(a) * .118, 1.79 + .012 * np.cos(a), np.cos(a) * .118 - .012) for a in np.linspace(0, 6.283, 13)], [.017] * 13, IR, 'head', .005, gloss=.8); m.ell((0, 1.80, .112), (.022, .026, .014), WX, 'head', .003, em=.6)
    # arms like oars: iron on one shoulder
    def arm(sd, s):
        a, e, h = (.2 * s, 1.46, -.01), (.37 * s, 1.24, -.01), (.53 * s, 1.03, .03)
        m.cone((.08 * s, 1.45, -.01), a, .11, .115, OC2, 'sh' + sd, .04); m.cone(a, e, .105, .08, OC2, 'ua' + sd, .03); m.cone(e, h, .08, .058, SK, 'fa' + sd, .02); m.cone((.4 * s, 1.2, -.005), (.5 * s, 1.07, .022), .086, .07, LE, 'fa' + sd, .012, gloss=.45)
        for i in range(3): t = i / 2; m.ell(((.41 + .085 * t) * s, 1.19 - .11 * t, .0 + .02 * t), (.09 - .008 * i, .018, .09 - .008 * i), IR, 'fa' + sd, .006, R=rot(0, 0, .85 * s), gloss=.8)
        m.ell((.56 * s, .99, .045), (.055, .062, .054), SK, 'ha' + sd, .015); m.cone((.555 * s, .985, .075), (.58 * s, .935, .07), .03, .024, SK, 'ha' + sd, .015)
    lr(arm)
    for i, (y, r) in enumerate([(1.565, .145), (1.49, .15), (1.41, .135)]): m.ell((-(.215 + i * .036), y - .01, -.01), (r, .036, r * 1.02), IR if i % 2 == 0 else IR2, ('ua' if i else 'sh') + 'R', .008, R=rot(0, 0, .5), gloss=.85); m.ell((-(.215 + i * .036) - .07, y - .075, -.01), (.035, .012, .1), BZ, ('ua' if i else 'sh') + 'R', .006, gloss=.9)
    def leg(sd, s):
        h, k, a = (.1 * s, .96, 0), (.12 * s, .52, .02), (.13 * s, .1, -.02); m.cone(h, k, .13, .09, LE, 'th' + sd, .03); m.cone(k, a, .085, .07, LE, 'sn' + sd, .02); m.cone((.12 * s, .47, .02), (.13 * s, .14, -.015), .1, .082, IR2, 'sn' + sd, .012, gloss=.7)
        m.ell((.12 * s, .53, .07), (.075, .08, .05), IR, 'sn' + sd, .008, gloss=.85); m.cone((.13 * s, .062, -.05), (.14 * s, .058, .15), .07, .062, LE, 'ft' + sd, .03, gloss=.4); m.ell((.14 * s, .07, .175), (.055, .045, .045), IR, 'ft' + sd, .01, gloss=.8)
        m.tube([(np.sin(q) * .1 + .125 * s, .42, np.cos(q) * .1) for q in np.linspace(0, 6.283, 9)], [.026] * 9, FU2, 'sn' + sd, .012)
    lr(leg)
    m.disp = lambda P: .004 * noise(P, 26) + .003 * noise(P * np.array([1, .25, 1], np.float32), 45); m.paint = lambda v, n, c, e, g, ao: (c * (.84 + .3 * fbm(v, 13)[:, None]), e, g); return m

def haft():
    """grip at the origin, up along +y; the chain hangs from the eye at .5"""
    m = Model(.01); m.cone((0, -.2, 0), (0, .42, 0), .024, .028, '#4a2f1c', None); m.ell((0, -.21, 0), (.042, .04, .042), IR, None, gloss=.8)
    for y in (-.06, .08, .22, .36): m.ell((0, y, 0), (.038, .014, .038), BZ, None, .005, gloss=.9)
    m.ell((0, .43, 0), (.044, .045, .044), IR, None, .01, gloss=.8); m.tube([(np.sin(a) * .036, .5 + np.cos(a) * .036, 0) for a in np.linspace(0, 6.283, 9)], [.013] * 9, IR, None, .004, gloss=.8); return m
def link(): m = Model(.006); m.tube([(np.sin(a) * .036, np.cos(a) * .062, 0) for a in np.linspace(0, 6.283, 9)], [.0165] * 9, '#747c79', None, .004, gloss=.9); return m
def bell():
    """crown loop at the origin, mouth down -y; a crack runs up one side and the old light shows through"""
    m = Model(.012); m.tube([(np.sin(a) * .05, -.05 + np.cos(a) * .05, 0) for a in np.linspace(0, 6.283, 9)], [.02] * 9, IR, None, .008, gloss=.8); m.ell((0, -.13, 0), (.13, .06, .13), BZ, None, .03, gloss=.95)
    P = [(-.13, .125), (-.2, .165), (-.3, .185), (-.4, .205), (-.48, .245), (-.53, .29)]
    for (y0, r0), (y1, r1) in zip(P, P[1:]): m.cone((0, y0, 0), (0, y1, 0), r0, r1, BZ, None, .03, gloss=.95)
    m.ell((0, -.62, 0), (.262, .13, .262), BZ2, None, .012, cut=True); m.ell((0, -.62, 0), (.25, .08, .25), BZ2, None, .01, cut=True); m.box((0, -.75, 0), (.4, .16, .4), BZ2, None, .01, cut=True)
    for y, r in ((-.2, .178), (-.235, .186), (-.44, .235), (-.525, .298)): m.tube([(np.sin(a) * r, y, np.cos(a) * r) for a in np.linspace(0, 6.283, 17)], [.013 if y > -.5 else .024] * 17, BZ, None, .006, gloss=1)
    for i in range(8): a = i * .785; m.cone((np.sin(a) * .19, -.27, np.cos(a) * .19), (np.sin(a) * .212, -.39, np.cos(a) * .212), .014, .017, BZ2, None, .006, gloss=.8)
    for x0, y0, x1, y1 in ((.0, -.55, .05, -.46), (.05, -.46, -.02, -.38), (-.02, -.38, .04, -.29), (.04, -.29, .01, -.2)): r0, r1 = np.interp(-y0, [.13, .3, .4, .55], [.13, .188, .21, .3]), np.interp(-y1, [.13, .3, .4, .55], [.13, .188, .21, .3]); m.cone((x0, y0, r0), (x1, y1, r1), .021, .017, '#7ff0dc', None, .003, em=1)
    m.cone((0, -.3, 0), (.04, -.54, .02), .02, .024, IR2, None, .008); m.ell((.045, -.57, .02), (.055, .055, .055), IR, None, .008, gloss=.8)
    m.paint = lambda v, n, c, e, g, ao: (c * (.75 + .5 * fbm(v, 7)[:, None]) * (1 - .35 * np.clip(fbm(v, 4, seed=3) * 2, 0, 1))[:, None] + np.array([.02, .1, .08]) * np.clip(fbm(v, 5, seed=9) * 2.4 - .3, 0, 1)[:, None], e, g); return m
