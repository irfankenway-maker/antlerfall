"""Maud, last Bellwarden of Lanternrest: broad, loud, copper-haired, with a cracked church bell on a chain. Same bones as the hunter."""
import numpy as np
from sdf import Model, noise, fbm, rot
from hero import skeleton, lr
OC, OC2, IR, IR2, BZ, BZ2, FU, FU2, HA, SK, LE, WX = '#6f5636', '#46382a', '#5d6462', '#3c4341', '#b9883c', '#7a5a2a', '#6a5a48', '#8f7c62', '#a8451a', '#d3a184', '#3f2a1b', '#ffc268'

def maud():
    m = Model(.02); skeleton(m); m.soft = .0035
    # a barrel of a body under a wadded coat
    m.ell((0, 1.36, .0), (.245, .19, .175), OC2, 'chest', .06); m.cone((0, 1.25, .005), (0, 1.1, .01), .2, .2, OC2, 'spine', .07); m.ell((0, 1.0, 0), (.215, .13, .175), LE, 'hips', .06)
    m.ell((0, 1.34, .07), (.168, .2, .088), OC, 'chest', .02, gloss=.25)
    for i in range(5): m.cone((-.17 + i * .085, 1.42, .12 - abs(i - 2) * .02), (-.15 + i * .075, 1.12, .145 - abs(i - 2) * .02), .013, .013, OC2, 'chest', .012)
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
    # arms like oars: iron on one shoulder
    def arm(sd, s):
        a, e, h = (.2 * s, 1.46, -.01), (.37 * s, 1.24, -.01), (.53 * s, 1.03, .03)
        m.cone((.08 * s, 1.45, -.01), a, .11, .115, OC2, 'sh' + sd, .04); m.cone(a, e, .105, .08, OC2, 'ua' + sd, .03); m.cone(e, h, .08, .058, SK, 'fa' + sd, .02); m.cone((.4 * s, 1.2, -.005), (.5 * s, 1.07, .022), .086, .07, LE, 'fa' + sd, .012, gloss=.45)
        for i in range(3): t = i / 2; m.ell(((.41 + .085 * t) * s, 1.19 - .11 * t, .0 + .02 * t), (.09 - .008 * i, .018, .09 - .008 * i), IR, 'fa' + sd, .006, R=rot(0, 0, .85 * s), gloss=.8)
        m.ell((.555 * s, .995, .042), (.04, .05, .044), SK, 'ha' + sd, .012)
        for q in range(4): y = 1.012 - q * .0235; m.tube([(.58 * s, y, .035), (.602 * s, y - .006, .07), (.578 * s, y - .01, .098), (.547 * s, y - .008, .088)], [.0145, .0145, .013, .0115], SK, 'ha' + sd, .003)
        m.tube([(.535 * s, 1.01, .06), (.528 * s, .995, .092), (.553 * s, .985, .108)], [.0165, .015, .012], SK, 'ha' + sd, .004)
    lr(arm)
    def leg(sd, s):
        h, k, a = (.1 * s, .96, 0), (.12 * s, .52, .02), (.13 * s, .1, -.02); m.cone(h, k, .13, .09, LE, 'th' + sd, .03); m.cone(k, a, .085, .07, LE, 'sn' + sd, .02); m.cone((.12 * s, .47, .02), (.13 * s, .14, -.015), .1, .082, IR2, 'sn' + sd, .012, gloss=.7)
        m.ell((.12 * s, .53, .07), (.075, .08, .05), IR, 'sn' + sd, .008, gloss=.85); m.cone((.13 * s, .075, -.055), (.135 * s, .068, .1), .062, .058, LE, 'ft' + sd, .02, gloss=.4); m.ell((.14 * s, .062, .15), (.056, .046, .072), LE, 'ft' + sd, .015, gloss=.4); m.box((.135 * s, .017, .05), (.056, .016, .155), IR2, 'ft' + sd, .008, r=.014, gloss=.5)
        for q in range(3): m.tube([(.135 * s + np.sin(a) * .066, .1 + q * .0 + .035 * np.cos(a) , .06 + q * .05) for a in np.linspace(-1.5, 1.5, 7)], [.0095] * 7, IR, 'ft' + sd, .004, gloss=.8)
        for q in range(11): a = q / 11 * 6.283; m.cone((np.sin(a) * .088 + .122 * s, .45, np.cos(a) * .088), (np.sin(a) * .108 + .127 * s, .385, np.cos(a) * .108), .026, .009, FU2 if q % 2 else FU, 'sn' + sd, .008)
    lr(leg)
    m.disp = lambda P: .004 * noise(P, 26) + .003 * noise(P * np.array([1, .25, 1], np.float32), 45); m.paint = lambda v, n, c, e, g, ao: (c * (.84 + .3 * fbm(v, 13)[:, None]), e, g); return m

SK2, LIP, HA2, GL = '#c98f70', '#96604c', '#6e2a10', '#7ff0dc'
def rough(m): m.disp = lambda P: .0025 * noise(P, 34) + .0018 * noise(P * np.array([1, .25, 1], np.float32), 60); m.paint = lambda v, n, c, e, g, ao: (c * (.84 + .3 * fbm(v, 15)[:, None]), e, g); return m
def head(t):
    """her face, her braids, and four kinds of thing to keep the rain off"""
    m = Model(.0085); skeleton(m); m.soft = .0025; w = Model(.0095); skeleton(w); w.soft = .0012; HAC = '#7d3414'
    m.cone((0, 1.48, 0), (0, 1.63, .008), .08, .074, SK, 'neck', .02); m.ell((0, 1.72, .005), (.103, .122, .108), SK, 'head', .02); m.ell((0, 1.662, .048), (.079, .058, .064), SK, 'head', .03); m.ell((0, 1.632, .078), (.036, .026, .03), SK, 'head', .02) # skull, jaw, chin
    m.cone((0, 1.752, .1), (0, 1.706, .131), .0125, .0155, SK, 'head', .01); m.ell((0, 1.703, .134), (.0185, .0145, .0155), SK2, 'head', .008); m.cone((-.07, 1.757, .085), (.07, 1.757, .085), .02, .02, SK, 'head', .02) # nose, brow
    lr(lambda sd, s: (m.ell((.0165 * s, 1.7, .125), (.0095, .0085, .0105), SK2, 'head', .005), m.ell((.055 * s, 1.692, .083), (.03, .024, .024), SK2, 'head', .02), m.ell((.106 * s, 1.715, 0), (.014, .03, .02), SK2, 'head', .006),
        w.ell((.041 * s, 1.7325, .1035), (.0245, .0165, .0105), '#8a5641', 'head', .002), w.ell((.041 * s, 1.732, .108), (.0195, .013, .0105), '#e4dac8', 'head', .0012), w.ell((.0415 * s, 1.7325, .1165), (.0092, .0112, .005), '#1f4a3c', 'head', .0008), w.ell((.0415 * s, 1.7325, .1205), (.005, .006, .003), '#050a08', 'head', .0005, gloss=1),
        w.cone((.02 * s, 1.7475, .1175), (.063 * s, 1.745, .1), .0048, .0045, '#7a4634', 'head', .002), w.cone((.015 * s, 1.763, .1105), (.045 * s, 1.774, .1065), .0065, .0068, HA2, 'head', .003), w.cone((.045 * s, 1.774, .1065), (.074 * s, 1.763, .087), .0068, .0035, HA2, 'head', .003)))
    w.cone((-.027, 1.669, .1105), (.0, 1.6665, .1165), .0062, .0075, LIP, 'head', .004); w.cone((.0, 1.6665, .1165), (.029, 1.6715, .1095), .0075, .006, LIP, 'head', .004); w.ell((0, 1.6565, .1115), (.019, .007, .008), LIP, 'head', .005); w.cone((-.03, 1.6635, .1145), (.029, 1.665, .1135), .0026, .0026, '#3a1510', 'head', .001)
    m.cone((.062, 1.722, .093), (.048, 1.672, .098), .0028, .002, '#e6b79a', 'head', .002) # an old scar
    for i in range(15): # hair drawn back in ropes
        a = (i - 7) / 7 * 1.45; x, z = np.sin(a), np.cos(a); m.tube([(x * .088, 1.803 + .012 * z, z * .088 - .004), (x * .108, 1.842, z * .045 - .03), (x * .1, 1.8, -.095), (x * .062, 1.7, -.108)], [.0165, .0215, .023, .018], HAC if i % 2 else '#682a10', 'head', .006)
    m.ell((0, 1.765, -.04), (.112, .1, .098), HA2, 'head', .01)
    def braid(sd, s):
        P = np.array([(.1 * s, 1.765, -.012), (.128 * s, 1.69, .0), (.143 * s, 1.61, .035), (.15 * s, 1.53, .1), (.148 * s, 1.44, .165), (.142 * s, 1.35, .195), (.138 * s, 1.275, .2)]); n = 15
        for i in range(n): # three strands, one over the other
            f = 1 - .3 * i / n
            for side in (1, -1):
                u = min(i + (.5 if side < 0 else 0), n - 1) / (n - 1) * (len(P) - 1); k = min(int(u), len(P) - 2); q = P[k] + (P[k + 1] - P[k]) * (u - k); d = P[k + 1] - P[k]; d = d / np.linalg.norm(d); o = np.cross(d, (0, 0, 1)); o = o / (np.linalg.norm(o) + 1e-6)
                m.cone(tuple(q + o * side * .0215 * f - d * .014), tuple(q + d * .02 + np.array([0, 0, .006])), .0215 * f, .0155 * f, HAC if side > 0 else '#8f4119', 'head' if i < 3 else 'chest', .003)
        m.cone((.138 * s, 1.283, .2), (.138 * s, 1.258, .2), .021, .023, BZ, 'chest', .003, gloss=.9); m.cone((.138 * s, 1.255, .2), (.136 * s, 1.2, .2), .017, .006, HAC, 'chest', .005)
    lr(braid); ring = lambda r, y, c, w=.012, z=1.03, **k: m.tube([(np.sin(a) * r, y + .01 * np.cos(a), np.cos(a) * r * z - .008) for a in np.linspace(0, 6.283, 21)], [w] * 21, c, 'head', .004, **k)
    if t == 0: ring(.1135, 1.795, IR, .0115, gloss=.8); m.ell((0, 1.805, .117), (.017, .021, .009), WX, 'head', .003, em=.6)
    if t == 1: # a kettle hat, dented
        m.ell((0, 1.83, -.008), (.122, .085, .126), IR, 'head', .004, gloss=.85); m.ell((0, 1.8, -.008), (.186, .017, .186), IR2, 'head', .008, gloss=.8); ring(.186, 1.797, IR, .009, gloss=.9); ring(.127, 1.812, '#2f8f80', .009); lr(lambda sd, s: m.cone((.112 * s, 1.79, .01), (.075 * s, 1.655, .03), .007, .007, LE, 'head', .003))
    if t == 2: # bronze, cast like a bell
        m.ell((0, 1.825, -.008), (.12, .105, .124), BZ, 'head', .006, gloss=1); m.ell((0, 1.803, -.01), (.14, .02, .14), BZ, 'head', .015, gloss=1); ring(.143, 1.8, BZ2, .012, gloss=1); ring(.122, 1.845, BZ2, .006, gloss=1); m.tube([(0, 1.925 + np.cos(a) * .028, -.01 + np.sin(a) * .028) for a in np.linspace(0, 6.283, 9)], [.0095] * 9, IR, 'head', .004, gloss=.8); m.cone((0, 1.795, .135), (0, 1.727, .142), .0095, .0065, BZ, 'head', .004, gloss=1)
        for i in range(7): a = (i - 3) * .52 + 3.14; m.cone((np.sin(a) * .115, 1.78, np.cos(a) * .115), (np.sin(a) * .15, 1.7, np.cos(a) * .15), .03, .008, FU, 'head', .012)
    if t == 3: # a crown of candles, lit for the forty
        ring(.119, 1.8, '#2b2f30', .0155, gloss=.9); ring(.126, 1.815, '#a8232f', .0055, em=.9)
        for i in range(9): a = (i - 4) * .4; x, z = np.sin(a) * .121, np.cos(a) * .124 - .008; L = .055 + .022 * ((i * 7) % 3); m.cone((x, 1.81, z), (x * 1.04, 1.82 + L, z), .0115, .0095, '#e8dcc0', 'head', .003); m.ell((x * 1.04, 1.842 + L, z), (.0085, .0185, .0085), WX, 'head', .001, em=1)
        lr(lambda sd, s: (m.tube([(.115 * s, 1.81, -.04), (.19 * s, 1.86, -.07), (.225 * s, 1.95, -.06), (.2 * s, 2.03, -.03)], [.018, .016, .012, .004], '#cbbf9f', 'head', .004), m.cone((.2 * s, 1.875, -.07), (.265 * s, 1.93, -.04), .012, .004, '#cbbf9f', 'head', .006)))
    return rough(m), w
def mantle(t):
    """what she wears over the coat: fur, plate, and the sign of the bell"""
    m = Model(.012); skeleton(m); m.soft = .003; A, B = [(FU, FU2), (FU, FU2), ('#4b3c30', '#77624a'), ('#1d1b1c', '#3a3334')][t]; P1, P2 = [(LE, '#5a3c26'), (IR, IR2), (BZ, BZ2), ('#34302f', '#1e1c1d')][t]; g = [.4, .85, 1, .9][t]
    for ring_, (r0, r1, y0, y1, w0, w1, n) in enumerate([(.13, .275, 1.525, 1.435, .05, .02, 19), (.17, .31, 1.495, 1.38, .036, .007, 23), (.12, .22, 1.545, 1.49, .034, .008, 17)]):
        for i in range(n):
            a = (i + ring_ * .37) / n * 6.283; x, z = np.sin(a), np.cos(a); r = 1 + .09 * ((i * 5) % 3 - 1)
            if z > (.62 if ring_ < 2 else .8) or ring_ == 1 and abs(x) > .7: continue
            m.cone((x * r0, y0, z * r0 * .78 - .01), (x * r1 * r, y1 - .03 * abs(z), z * r1 * .8 * r - .015), w0, w1, (A, B, A)[ring_] if i % 2 else (B, A, B)[ring_], 'chest', .012)
    m.ell((0, 1.375, .093), (.176, .135, .098), P1, 'chest', .008, gloss=g) # breastplate
    for i in range(3): m.ell((0, 1.235 - i * .055, .14 + .008 * i), (.15 - .012 * i, .032, .085), P1 if i % 2 else P2, 'spine', .005, gloss=g)
    if t: m.cone((0, 1.49, .15), (0, 1.27, .192), .008, .008, P2, 'chest', .006, gloss=g); lr(lambda sd, s: [m.ell((.13 * s, 1.43 - .1 * i, .165 - .02 * i), (.011, .011, .008), BZ, 'chest', .003, gloss=1) for i in range(2)])
    c = (GL if t == 3 else BZ); e = 1 if t == 3 else 0; m.cone((0, 1.415, .185), (0, 1.36, .192), .021, .04, c, 'chest', .008, gloss=.9, em=e); m.cone((-.052, 1.352, .19), (.052, 1.352, .19), .0095, .0095, c, 'chest', .004, gloss=.9, em=e); m.ell((0, 1.335, .195), (.0115, .0125, .0095), WX, 'chest', .002, em=.8)
    m.tube([(np.sin(a) * .1, 1.5 + .012 * np.cos(a), np.cos(a) * .098 + .004) for a in np.linspace(0, 6.283, 17)], [.021] * 17, P2, 'chest', .008, gloss=g)
    def plates(s, sd, L, big=1):
        for i, (y, r) in enumerate(L): cx = -(.215 + i * .036) * s; m.ell((cx, y - .012, -.01), (r * big, .034, r * 1.02 * big), P1 if i % 2 == 0 else P2, ('ua' if i else 'sh') + sd, .006, R=rot(0, 0, .5 * s), gloss=g); m.tube([(cx + (np.sin(a) * r * .97 * big) * np.cos(.5) + .008 * s, y - .02 + np.sin(a) * r * .97 * big * np.sin(.5) * s, np.cos(a) * r * big - .01) for a in np.linspace(0, 6.283, 17)], [.008] * 17, BZ, ('ua' if i else 'sh') + sd, .003, gloss=.9)
    S3 = [(1.565, .143), (1.49, .15), (1.41, .135)]
    plates(1, 'R', S3 if t else S3[:2]);
    if t > 1: plates(-1, 'L', S3 if t == 3 else S3[:2])
    if t == 3: # candles on the high shoulder, and thorns
        for i, (x, z, L) in enumerate([(-.2, .03, .07), (-.255, .0, .1), (-.215, -.05, .055)]): m.cone((x, 1.59, z), (x, 1.6 + L, z), .015, .012, '#e8dcc0', 'shR', .003); m.ell((x, 1.624 + L, z), (.01, .021, .01), WX, 'shR', .001, em=1)
        for i in range(4): a = -.9 + i * .6; m.cone((.24, 1.56, np.sin(a) * .1), (.3 + .03 * np.cos(a), 1.67, np.sin(a) * .16), .02, .003, '#a8232f', 'shL', .004, gloss=.6)
    return rough(m)

def haft():
    """grip at the origin, up along +y; the chain hangs from the eye at .5"""
    m = Model(.01); m.cone((0, -.2, 0), (0, .42, 0), .024, .028, '#4a2f1c', None); m.ell((0, -.21, 0), (.042, .04, .042), IR, None, gloss=.8)
    for y in (-.06, .08, .22, .36): m.ell((0, y, 0), (.038, .014, .038), BZ, None, .005, gloss=.9)
    m.ell((0, .43, 0), (.044, .045, .044), IR, None, .01, gloss=.8); m.tube([(np.sin(a) * .036, .5 + np.cos(a) * .036, 0) for a in np.linspace(0, 6.283, 9)], [.013] * 9, IR, None, .004, gloss=.8); return m
def link(): m = Model(.006); m.tube([(np.sin(a) * .036, np.cos(a) * .062, 0) for a in np.linspace(0, 6.283, 9)], [.0165] * 9, '#747c79', None, .004, gloss=.9); return m
def bell(t=0):
    """crown loop at the origin, mouth down -y; a crack runs up one side and the old light shows through"""
    BZ, BZ2 = [('#b9883c', '#7a5a2a'), ('#7f8f86', '#46554f'), ('#d8a23e', '#8a5f22'), ('#3b3433', '#231f20')][t]; GL = '#ff5a5a' if t == 3 else '#7ff0dc'; m = Model(.012); m.tube([(np.sin(a) * .05, -.05 + np.cos(a) * .05, 0) for a in np.linspace(0, 6.283, 9)], [.02] * 9, IR, None, .008, gloss=.8); m.ell((0, -.13, 0), (.13, .06, .13), BZ, None, .03, gloss=.95)
    P = [(-.13, .125), (-.2, .165), (-.3, .185), (-.4, .205), (-.48, .245), (-.53, .29)]
    for (y0, r0), (y1, r1) in zip(P, P[1:]): m.cone((0, y0, 0), (0, y1, 0), r0, r1, BZ, None, .03, gloss=.95)
    m.ell((0, -.62, 0), (.262, .13, .262), BZ2, None, .012, cut=True); m.ell((0, -.62, 0), (.25, .08, .25), BZ2, None, .01, cut=True); m.box((0, -.75, 0), (.4, .16, .4), BZ2, None, .01, cut=True)
    for y, r in ((-.2, .178), (-.235, .186), (-.44, .235), (-.525, .298)): m.tube([(np.sin(a) * r, y, np.cos(a) * r) for a in np.linspace(0, 6.283, 17)], [.013 if y > -.5 else .024] * 17, BZ, None, .006, gloss=1)
    for i in range(8): a = i * .785; m.cone((np.sin(a) * .19, -.27, np.cos(a) * .19), (np.sin(a) * .212, -.39, np.cos(a) * .212), .014, .017, BZ2, None, .006, gloss=.8)
    for x0, y0, x1, y1 in ((.0, -.55, .05, -.46), (.05, -.46, -.02, -.38), (-.02, -.38, .04, -.29), (.04, -.29, .01, -.2)): r0, r1 = np.interp(-y0, [.13, .3, .4, .55], [.13, .188, .21, .3]), np.interp(-y1, [.13, .3, .4, .55], [.13, .188, .21, .3]); m.cone((x0, y0, r0), (x1, y1, r1), .021, .017, GL, None, .003, em=1)
    if t > 1:
        for i in range(10 if t == 3 else 12): a = i / (10 if t == 3 else 12) * 6.283; x, z = np.sin(a), np.cos(a); m.cone((x * .285, -.51, z * .285), (x * (.4 if t == 3 else .335), -.5 + (.05 if t == 3 else 0), z * (.4 if t == 3 else .335)), .024, .003 if t == 3 else .014, '#cbbf9f' if t == 3 else BZ2, None, .006, gloss=.8)
    m.cone((0, -.3, 0), (.04, -.54, .02), .02, .024, IR2, None, .008); m.ell((.045, -.57, .02), (.055, .055, .055), IR, None, .008, gloss=.8)
    m.paint = lambda v, n, c, e, g, ao: (c * (.75 + .5 * fbm(v, 7)[:, None]) * (1 - .35 * np.clip(fbm(v, 4, seed=3) * 2, 0, 1))[:, None] + np.array([.02, .1, .08]) * np.clip(fbm(v, 5, seed=9) * 2.4 - .3, 0, 1)[:, None], e, g); return m
