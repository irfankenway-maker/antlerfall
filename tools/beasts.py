"""The Antlered: bone wolf, bark stag, rot boar. All share one skeleton layout so they share animation code."""
import numpy as np
from sdf import Model, fbm, noise, rot, hexc

def quad(m, d):
    """d: joint positions. Legs are mirrored; F = front, B = back."""
    b = m.bone
    b('root', None, d['hips']); b('spine', 'root', d['spine']); b('chest', 'spine', d['chest']); b('neck', 'chest', d['neck']); b('head', 'neck', d['head']); b('jaw', 'head', d['jaw'])
    b('tail1', 'root', d['tail1']); b('tail2', 'tail1', d['tail2'])
    for leg, par in (('F', 'chest'), ('B', 'root')):
        for sd, sx in (('L', 1), ('R', -1)):
            u, l, f = d[leg]
            b(leg + sd + '1', par, (u[0] * sx, *u[1:])); b(leg + sd + '2', leg + sd + '1', (l[0] * sx, *l[1:])); b(leg + sd + '3', leg + sd + '2', (f[0] * sx, *f[1:]))

def lr(fn):
    for sd, s in (('L', 1), ('R', -1)): fn(sd, s)

BONE, BONE2 = '#d8cba6', '#a8946a'

def wolf():
    m = Model(.05); F1, F2, F3 = '#2b3038', '#3d434b', '#1a1d24'
    d = dict(hips=(0, .98, -.55), spine=(0, 1.02, -.1), chest=(0, 1.02, .32), neck=(0, 1.16, .62), head=(0, 1.34, .92), jaw=(0, 1.27, .98), tail1=(0, 1.02, -.78), tail2=(0, .86, -1.1),
             F=((.17, .92, .42), (.19, .56, .36), (.19, .13, .42)), B=((.16, .9, -.55), (.19, .56, -.42), (.18, .24, -.68)))
    quad(m, d)
    m.ell((0, 1.0, .34), (.25, .32, .36), F1, 'chest', .1); m.ell((0, 1.17, .3), (.19, .22, .36), F2, 'chest', .08)
    m.cone((0, 1.0, .1), (0, 1.0, -.25), .22, .165, F1, 'spine', .1); m.ell((0, .97, -.55), (.2, .22, .27), F1, 'root', .1)
    m.cone((0, 1.1, .5), (0, 1.3, .84), .21, .14, F2, 'neck', .1)
    # ragged mane
    for i, (z, y, h) in enumerate([(.72, 1.42, .16), (.55, 1.4, .22), (.36, 1.38, .24), (.16, 1.3, .2), (-.04, 1.24, .14)]):
        for x in (-.09, 0, .09): m.cone((x, y - .1, z), (x * 1.7, y + h * (.55 if x else .8), z - .22), .07, .008, F2 if i % 2 else F1, 'neck' if z > .5 else 'chest' if z > .1 else 'spine', .04, wind=.6)
    # skull mask, bone over fur
    m.ell((0, 1.36, .95), (.135, .125, .17), F1, 'head', .05)
    m.ell((0, 1.41, .98), (.12, .085, .15), BONE, 'head', .02, gloss=.5); m.cone((0, 1.375, 1.05), (0, 1.3, 1.36), .085, .05, BONE, 'head', .03, gloss=.5)
    lr(lambda sd, s: (m.ell((.062 * s, 1.4, 1.115), (.036, .034, .04), '#120808', 'head', .012, cut=True), m.ell((.055 * s, 1.392, 1.085), (.042, .038, .042), '#ff5a1c', 'head', .005, em=1),
                      m.cone((.09 * s, 1.45, .88), (.15 * s, 1.66, .8), .05, .008, F1, 'head', .02),
                      m.cone((.03 * s, 1.29, 1.33), (.034 * s, 1.18, 1.34), .018, .003, BONE, 'head', .008, gloss=.6)))
    m.cone((0, 1.26, 1.0), (0, 1.2, 1.3), .055, .03, F3, 'jaw', .02); lr(lambda sd, s: m.cone((.028 * s, 1.21, 1.27), (.03 * s, 1.29, 1.285), .014, .003, BONE, 'jaw', .006))
    # small young antlers
    lr(lambda sd, s: (m.tube([(.07 * s, 1.47, .92), (.17 * s, 1.66, .84), (.2 * s, 1.86, .9)], [.03, .024, .006], BONE2, 'head', .015), m.cone((.17 * s, 1.66, .84), (.29 * s, 1.75, .78), .02, .004, BONE2, 'head', .012)))
    # ribs showing on the flanks, spine knuckles
    for i, z in enumerate((.3, .16, .02, -.12)):
        lr(lambda sd, s: m.tube([(.12 * s, 1.24, z), (.245 * s, 1.08, z - .02), (.235 * s, .88, z + .03), (.12 * s, .76, z + .07)], [.02, .026, .022, .01], BONE, 'chest' if z > .1 else 'spine', .012, gloss=.45))
    for i in range(6): z = .1 - i * .13; m.cone((0, 1.2 - i * .012, z), (0, 1.31 - i * .02, z - .07), .035, .008, BONE, 'spine' if z > -.35 else 'root', .015, gloss=.45)
    def legs(sd, s):
        m.cone((.15 * s, .95, .4), (.19 * s, .56, .36), .115, .06, F1, 'F' + sd + '1', .06); m.cone((.19 * s, .56, .36), (.19 * s, .13, .42), .055, .035, F2, 'F' + sd + '2', .03); m.cone((.19 * s, .09, .42), (.19 * s, .05, .54), .05, .045, F1, 'F' + sd + '3', .03)
        m.cone((.13 * s, .95, -.55), (.19 * s, .58, -.42), .15, .08, F1, 'B' + sd + '1', .06); m.cone((.19 * s, .56, -.42), (.18 * s, .24, -.68), .07, .038, F2, 'B' + sd + '2', .03); m.tube([(.18 * s, .24, -.68), (.18 * s, .08, -.64), (.18 * s, .05, -.52)], [.036, .045, .045], F1, 'B' + sd + '3', .03)
        for x in (-.03, .0, .03):
            m.cone(((.19 * s + x), .05, .56), ((.19 * s + x * 1.3), .02, .64), .015, .003, BONE2, 'F' + sd + '3', .006); m.cone(((.18 * s + x), .05, -.5), ((.18 * s + x * 1.3), .02, -.42), .015, .003, BONE2, 'B' + sd + '3', .006)
    lr(legs)
    m.cone((0, 1.02, -.76), (0, .86, -1.1), .08, .085, F1, 'tail1', .05, wind=.4); m.cone((0, .86, -1.1), (0, .7, -1.45), .085, .012, F2, 'tail2', .04, wind=.8)
    m.disp = lambda P: .016 * noise(P * np.array([1, 1, .35], np.float32), 17) + .007 * noise(P * np.array([1, 1, .3], np.float32), 38)
    return m

def stag():
    m = Model(.06); K1, K2, K3, MOSS = '#4a3a2b', '#32281f', '#6b563c', '#4d6b35'
    d = dict(hips=(0, 1.5, -.75), spine=(0, 1.52, -.2), chest=(0, 1.5, .4), neck=(0, 1.72, .75), head=(0, 2.2, 1.1), jaw=(0, 2.1, 1.16), tail1=(0, 1.6, -1.05), tail2=(0, 1.45, -1.2),
             F=((.24, 1.35, .52), (.25, .78, .46), (.25, .2, .5)), B=((.22, 1.4, -.75), (.26, .85, -.55), (.25, .4, -.9)))
    quad(m, d)
    m.ell((0, 1.5, .42), (.36, .47, .5), K1, 'chest', .12); m.cone((0, 1.5, .1), (0, 1.52, -.4), .36, .29, K1, 'spine', .12); m.ell((0, 1.5, -.75), (.31, .35, .38), K1, 'root', .12)
    m.ell((0, 1.78, .3), (.24, .22, .4), K2, 'chest', .1)
    m.cone((0, 1.68, .66), (0, 2.12, 1.02), .27, .16, K1, 'neck', .1)
    for i in range(9): # beard of hanging roots
        a = i / 8 * 2 - 1; m.tube([(a * .16, 1.78 + .1 * abs(a), .9), (a * .2, 1.42, 1.02 - .1 * abs(a)), (a * .17 + .03 * np.sin(i * 7), 1.12 + .1 * (i % 3), .96)], [.045, .03, .006], K2 if i % 2 else MOSS, 'neck', .03, wind=.5)
    m.ell((0, 2.22, 1.1), (.15, .16, .2), K2, 'head', .05); m.cone((0, 2.25, 1.16), (0, 2.03, 1.58), .115, .07, BONE, 'head', .03, gloss=.5); m.ell((0, 2.31, 1.14), (.125, .08, .16), BONE, 'head', .03, gloss=.5)
    m.cone((0, 2.08, 1.16), (0, 1.93, 1.48), .06, .035, K2, 'jaw', .02)
    lr(lambda sd, s: (m.ell((.09 * s, 2.255, 1.3), (.045, .04, .05), '#100806', 'head', .012, cut=True), m.ell((.075 * s, 2.25, 1.27), (.05, .046, .05), '#ff6a20', 'head', .005, em=1), m.cone((.12 * s, 2.3, 1.02), (.33 * s, 2.34, .9), .05, .012, K1, 'head', .02)))
    def antler(sd, s):
        B = lambda x, y, z: (x * s, y, z)
        m.tube([B(.08, 2.36, 1.08), B(.3, 2.62, .92), B(.62, 2.82, .86), B(.82, 3.12, 1.0), B(.86, 3.42, 1.22)], [.062, .058, .05, .036, .008], K3, 'head', .03)
        for a, b, r in [((.3, 2.62, .92), (.3, 2.7, 1.36), .042), ((.5, 2.75, .87), (.5, 3.12, .72), .036), ((.62, 2.82, .86), (.78, 2.86, 1.34), .038), ((.76, 3.0, .94), (1.08, 3.2, .84), .034), ((.83, 3.15, 1.02), (.68, 3.4, .92), .028)]: m.cone(B(*a), B(*b), r, .006, BONE2, 'head', .02)
    lr(antler)
    # bark plates over the shoulders and back
    rng = np.random.default_rng(3)
    for i in range(22):
        z = .72 - i * .075; a = rng.uniform(-1.05, 1.05); r = .47 if z > 0 else .4; y = 1.5
        c = (np.sin(a) * r * .82, y + np.cos(a) * r, z); m.box(c, (.13, .035, .17), K3 if i % 3 else MOSS, 'chest' if z > .1 else 'spine' if z > -.5 else 'root', .02, R=rot(.25 + rng.uniform(-.15, .15), 0, 0) if False else rot(.3, 0, 0) @ rot(0, 0, -a), r=.02)
    def legs(sd, s):
        m.cone((.2 * s, 1.42, .48), (.25 * s, .78, .46), .19, .085, K1, 'F' + sd + '1', .08); m.cone((.25 * s, .78, .46), (.25 * s, .2, .5), .075, .05, K2, 'F' + sd + '2', .04); m.cone((.25 * s, .2, .5), (.25 * s, .05, .56), .06, .085, BONE2, 'F' + sd + '3', .02)
        m.cone((.18 * s, 1.45, -.75), (.26 * s, .87, -.55), .24, .11, K1, 'B' + sd + '1', .08); m.cone((.26 * s, .85, -.55), (.25 * s, .4, -.9), .095, .055, K2, 'B' + sd + '2', .04); m.tube([(.25 * s, .4, -.9), (.25 * s, .16, -.84), (.25 * s, .05, -.78)], [.052, .055, .085], BONE2, 'B' + sd + '3', .02)
    lr(legs)
    m.cone((0, 1.6, -1.02), (0, 1.45, -1.2), .08, .06, K1, 'tail1', .04); m.cone((0, 1.45, -1.2), (0, 1.2, -1.26), .06, .01, MOSS, 'tail2', .03, wind=.6)
    m.disp = lambda P: .026 * np.abs(noise(P * np.array([1.4, .5, .6], np.float32), 11)) + .01 * noise(P, 26) - .012
    def paint(v, n, c, e, g, ao):
        mo = np.clip((n[:, 1] - .35 + .7 * fbm(v, 3.2)) * 2.2, 0, 1)[:, None] * (g < .35)[:, None] * (e < .1)[:, None] * .75
        c = c * (1 - mo) + np.array(hexc('#53743a')) * mo
        return c * (.82 + .3 * noise(v, 13)[:, None]), e, g
    m.paint = paint
    return m

def boar():
    m = Model(.06); H1, H2, H3, ROT = '#453430', '#2d2324', '#6d4a40', '#c8e04a'
    d = dict(hips=(0, .95, -.6), spine=(0, 1.02, -.15), chest=(0, 1.02, .3), neck=(0, 1.0, .68), head=(0, .92, .95), jaw=(0, .78, 1.05), tail1=(0, 1.05, -.98), tail2=(0, .92, -1.1),
             F=((.26, .8, .42), (.27, .45, .4), (.27, .12, .42)), B=((.25, .8, -.6), (.27, .48, -.5), (.26, .2, -.68)))
    quad(m, d)
    m.ell((0, 1.03, .28), (.45, .5, .5), H1, 'chest', .14); m.ell((0, 1.0, -.18), (.46, .46, .5), H1, 'spine', .14); m.ell((0, .95, -.62), (.38, .4, .4), H1, 'root', .14)
    m.cone((0, 1.05, .6), (0, .98, .86), .36, .27, H2, 'neck', .1); m.ell((0, .93, .98), (.24, .24, .27), H2, 'head', .08); m.cone((0, .88, 1.1), (0, .76, 1.44), .17, .115, H3, 'head', .05); m.ell((0, .76, 1.5), (.12, .1, .05), '#8a5c50', 'head', .02, gloss=.7)
    m.cone((0, .74, 1.05), (0, .64, 1.32), .12, .07, H2, 'jaw', .04)
    def face(sd, s):
        m.ell((.15 * s, 1.02, 1.16), (.036, .034, .036), '#ffb040', 'head', .01, em=1); m.cone((.17 * s, 1.1, .92), (.33 * s, 1.24, .82), .08, .015, H2, 'head', .03)
        m.tube([(.12 * s, .72, 1.28), (.26 * s, .7, 1.42), (.32 * s, .88, 1.56), (.27 * s, 1.08, 1.58)], [.045, .045, .032, .005], BONE, 'jaw', .015, gloss=.6)
        m.tube([(.13 * s, .82, 1.2), (.27 * s, .86, 1.24), (.33 * s, 1.0, 1.24)], [.036, .03, .005], BONE, 'head', .015, gloss=.6)
        m.tube([(.12 * s, 1.14, .9), (.3 * s, 1.36, .8), (.36 * s, 1.58, .92)], [.045, .034, .006], BONE2, 'head', .02); m.cone((.3 * s, 1.36, .8), (.47 * s, 1.42, .74), .028, .005, BONE2, 'head', .015)
    lr(face)
    for i in range(10): # bristle ridge
        z = .78 - i * .16; y = 1.46 - .003 * i * i - (0.1 if i < 1 else 0)
        for x in (-.07, .07): m.cone((x, y - .08, z), (x * 1.8, y + .2, z - .16), .055, .006, H2, 'neck' if z > .6 else 'chest' if z > .05 else 'spine' if z > -.4 else 'root', .03, wind=.4)
    # glowing rot blisters: it bursts when killed
    rng = np.random.default_rng(11)
    for i in range(15):
        a = rng.uniform(.35, 1.75) * rng.choice([-1, 1]); z = rng.uniform(-.75, .45); r = rng.uniform(.06, .135); w = .43 if z > -.4 else .36
        m.ell((np.sin(a) * w, 1.0 + np.cos(a) * w * 1.02, z), (r, r, r), ROT, 'chest' if z > .05 else 'spine' if z > -.4 else 'root', .03, em=.75, gloss=.9)
    def legs(sd, s):
        m.cone((.24 * s, .88, .42), (.27 * s, .45, .4), .2, .11, H1, 'F' + sd + '1', .08); m.cone((.27 * s, .45, .4), (.27 * s, .12, .42), .1, .065, H2, 'F' + sd + '2', .04); m.cone((.27 * s, .12, .42), (.27 * s, .05, .48), .07, .08, BONE2, 'F' + sd + '3', .02)
        m.cone((.22 * s, .85, -.6), (.27 * s, .48, -.5), .23, .12, H1, 'B' + sd + '1', .08); m.cone((.27 * s, .48, -.5), (.26 * s, .2, -.68), .1, .065, H2, 'B' + sd + '2', .04); m.cone((.26 * s, .16, -.67), (.26 * s, .05, -.6), .065, .08, BONE2, 'B' + sd + '3', .02)
    lr(legs)
    m.cone((0, 1.05, -.96), (0, .92, -1.1), .04, .03, H3, 'tail1', .02); m.cone((0, .92, -1.1), (.03, .75, -1.12), .03, .012, H2, 'tail2', .02)
    m.disp = lambda P: .017 * noise(P * np.array([1, .8, .4], np.float32), 15) + .008 * noise(P, 34)
    return m

def _tower(m, c, r, h, R, lit, seed, broken=False):
    """a little castle tower, stone by stone; c = foot, R = lean"""
    rng = np.random.default_rng(seed); c = np.array(c, np.float32); S1, S2 = '#b7c0b8', '#8a9693'
    at = lambda x, y, z: tuple(c + R @ np.array([x, y, z], np.float32)); rows = int(h / .1)
    m.cone(at(0, -.05, 0), at(0, h * .9, 0), r * .82, r * .78, '#2b3132', 'head', .01)
    for k in range(rows):
        for i in range(9):
            a = (i + .5 * (k % 2)) / 9 * 6.283
            if broken and k * .1 > h * (.62 + .3 * np.sin(a * 1 + seed)): continue
            m.box(at(np.cos(a) * r, k * .1, np.sin(a) * r), (.055, .044, r * .32), S1 if rng.random() < .55 else S2, 'head', .006, R=R @ rot(0, -a, 0), r=.012)
    if not broken:
        for i in range(7): a = i / 7 * 6.283; m.box(at(np.cos(a) * r * 1.22, h + .06, np.sin(a) * r * 1.22), (.07, .1, .07), S1, 'head', .01, R=R @ rot(0, -a, 0), r=.015)
        m.cone(at(0, h - .06, 0), at(0, h + .02, 0), r * 1.32, r * 1.32, S2, 'head', .01)
        H = r * 3.1; m.cone(at(0, h + .06, 0), at(0, h + .06 + H, 0), r * 1.08, .012, '#3f7480', 'head', .006); m.cone(at(0, h + .03, 0), at(0, h + .1, 0), r * 1.16, r * 1.04, '#8f6a33', 'head', .006, gloss=.8)
        for i in range(8): a = i / 8 * 6.283; m.cone(at(np.cos(a) * r * 1.06, h + .1, np.sin(a) * r * 1.06), at(0, h + .04 + H, 0), .022, .008, '#9cc4c4', 'head', .004)
        m.cone(at(0, h + H * .98, 0), at(0, h + H + .3, 0), .02, .006, '#d9a64a', 'head', .004, gloss=.9); m.ell(at(0, h + H + .08, 0), (.045, .045, .045), '#d9a64a', 'head', .004, gloss=.9)
    for a, y in lit: m.ell(at(np.cos(a) * r * 1.12, h * y, np.sin(a) * r * 1.12), (.05, .085, .05), '#ffb24a', 'head', .006, em=1)

def king():
    """The Drowned Stag King: a stag the size of a hall, a sunken castle caught in his antlers."""
    m = Model(.06); K1, K2, K3, WEED, PALE = '#36403f', '#232b2d', '#5f665a', '#4b7a4a', '#c9ccb4'
    d = dict(hips=(0, 1.5, -.75), spine=(0, 1.52, -.2), chest=(0, 1.5, .4), neck=(0, 1.72, .75), head=(0, 2.2, 1.1), jaw=(0, 2.1, 1.16), tail1=(0, 1.6, -1.05), tail2=(0, 1.45, -1.2),
             F=((.3, 1.35, .52), (.31, .78, .46), (.31, .2, .5)), B=((.26, 1.4, -.75), (.3, .85, -.55), (.29, .4, -.9)))
    quad(m, d)
    m.ell((0, 1.52, .42), (.46, .56, .56), K1, 'chest', .12); m.cone((0, 1.5, .1), (0, 1.52, -.4), .42, .32, K1, 'spine', .12); m.ell((0, 1.5, -.75), (.36, .4, .42), K1, 'root', .12)
    m.ell((0, 1.9, .3), (.3, .26, .46), K2, 'chest', .1); m.cone((0, 1.72, .66), (0, 2.14, 1.0), .33, .2, K1, 'neck', .1)
    # the drowned lights inside his ribs
    lr(lambda sd, s: m.ell((.3 * s, 1.36, .12), (.17, .27, .34), '#0c1416', 'chest', .04, cut=True)); m.ell((0, 1.36, .1), (.2, .24, .32), '#37e0c8', 'chest', .02, em=.8)
    for i, z in enumerate((.42, .28, .14, 0, -.14)): lr(lambda sd, s: m.tube([(.16 * s, 1.78, z), (.42 * s, 1.56, z - .02), (.41 * s, 1.24, z + .02), (.2 * s, 1.04, z + .06)], [.03, .042, .036, .018], PALE, 'chest' if z > .05 else 'spine', .012, gloss=.55))
    # weed and chains hanging from neck, chest and flanks
    for i in range(15):
        a = i / 14 * 2 - 1; L = .55 + .35 * (1 - abs(a)) + .12 * (i % 3); m.tube([(a * .24, 1.86 + .1 * abs(a), .86 - .2 * abs(a)), (a * .3, 1.86 - L * .55, 1.0 - .22 * abs(a)), (a * .26 + .04 * np.sin(i * 7), 1.86 - L * 1.25, .92 - .1 * abs(a))], [.05, .034, .007], WEED if i % 2 else K2, 'neck', .03, wind=.7)
    for i in range(12):
        z = .5 - i * .1; s = 1 if i % 2 else -1; b = 'chest' if z > .1 else 'spine' if z > -.4 else 'root'; m.tube([(.2 * s, 1.93 - .012 * i, z), (.44 * s, 1.62, z - .02), (.46 * s, 1.1 - .1 * (i % 3), z - .05)], [.05, .032, .007], WEED if i % 3 else K3, b, .03, wind=.6)
    m.ell((0, 2.24, 1.1), (.18, .18, .22), K2, 'head', .05); m.cone((0, 2.27, 1.16), (0, 2.0, 1.66), .135, .08, PALE, 'head', .03, gloss=.5); m.ell((0, 2.34, 1.14), (.15, .09, .18), PALE, 'head', .03, gloss=.5)
    m.cone((0, 2.08, 1.16), (0, 1.9, 1.54), .07, .04, K2, 'jaw', .02)
    # an iron crown sunk into the skull
    for i in range(9): a = i / 9 * 6.283; m.cone((np.cos(a) * .17, 2.41, 1.08 + np.sin(a) * .17), (np.cos(a) * .2, 2.6 + .05 * (i % 2), 1.08 + np.sin(a) * .2), .032, .008, '#c79a45', 'head', .008, gloss=.9)
    m.tube([(np.cos(a) * .175, 2.41, 1.08 + np.sin(a) * .175) for a in np.linspace(0, 6.283, 13)], [.034] * 13, '#a87c34', 'head', .008, gloss=.9)
    lr(lambda sd, s: (m.ell((.105 * s, 2.27, 1.32), (.052, .046, .058), '#04100f', 'head', .012, cut=True), m.ell((.088 * s, 2.265, 1.29), (.058, .052, .058), '#5affe0', 'head', .005, em=1), m.cone((.14 * s, 2.3, 1.02), (.38 * s, 2.3, .88), .055, .012, K1, 'head', .02)))
    def antler(sd, s):
        B = lambda x, y, z: (x * s, y, z)
        m.tube([B(.1, 2.42, 1.05), B(.38, 2.66, .9), B(.8, 2.8, .84), B(1.16, 3.14, .92), B(1.34, 3.66, 1.12), B(1.26, 4.1, 1.3)], [.1, .095, .085, .07, .045, .008], K3, 'head', .03)
        for a, b, r in [((.38, 2.66, .9), (.44, 2.76, 1.5), .06), ((.44, 2.76, 1.5), (.38, 3.02, 1.74), .036), ((.62, 2.74, .86), (.55, 3.3, .62), .056), ((.8, 2.8, .84), (1.08, 2.84, 1.44), .055), ((1.0, 2.97, .87), (1.52, 3.08, .74), .052), ((1.52, 3.08, .74), (1.72, 3.42, .82), .034), ((1.2, 3.24, .95), (.9, 3.72, .82), .046), ((1.29, 3.5, 1.05), (1.66, 3.84, 1.0), .036)]: m.cone(B(*a), B(*b), r, r * .4 if r > .05 else .008, '#8b8a70', 'head', .02)
        for i in range(6): t = i / 5; x, y = .4 + .8 * t, 2.62 + .5 * t; m.tube([B(x, y, .88), B(x + .03, y - .3, .9), B(x, y - .55 - .12 * (i % 3), .86)], [.028, .02, .005], WEED, 'head', .02, wind=.9)
    lr(antler)
    _tower(m, (.86, 2.86, .86), .19, 1.02, rot(-.1, 0, -.14), [(1.5, .3), (1.1, .62), (2.2, .75), (.3, .5), (3.4, .4), (4.6, .7), (5.4, .35)], 3); _tower(m, (-.94, 2.9, .84), .22, .74, rot(-.06, 0, .24), [(1.6, .34), (2.3, .5), (4.4, .3), (5.5, .5)], 5, True); _tower(m, (.42, 2.7, .84), .12, .56, rot(.05, 0, .1), [(1.5, .55)], 7); _tower(m, (-.46, 2.7, .8), .13, .86, rot(0, 0, .02), [(1.4, .7), (1.8, .4)], 9)
    for i in range(7): x = -.8 + i * .1; m.box((x, 2.94 + .05 * np.sin(i * 3), .98), (.05, .1 + .03 * (i % 2), .04), '#69716f', 'head', .01, r=.012) # a stretch of wall
    for x, z, h, w in ((-.2, 1.0, .5, .1), (.16, .98, .62, .12), (.62, 1.06, .44, .09)): # torn banners of the drowned house
        for q in range(4): m.tube([(x + (q - 1.5) * w * .5, 2.96, z), (x + (q - 1.5) * w * .52, 2.96 - h * .5, z + .05), (x + (q - 1.5) * w * .5, 2.96 - h * (.8 + .2 * ((q * 7) % 3) / 2), z + .02)], [w * .3, w * .32, w * .08], '#a3283a' if q % 3 else '#d9a64a', 'head', .008, wind=.8)
    # a drowned bell on a chain below the left antler
    m.tube([(1.44, 3.06, .76), (1.45, 2.8, .78), (1.44, 2.62, .78)], [.016, .016, .016], '#8a7440', 'head', .006, gloss=.8); m.cone((1.44, 2.6, .78), (1.44, 2.4, .78), .05, .12, '#a2782f', 'head', .02, gloss=.95); m.cone((1.44, 2.4, .78), (1.44, 2.36, .78), .125, .15, '#a2782f', 'head', .01, gloss=.95)
    rng = np.random.default_rng(3)
    for i in range(30): # broken masonry and shells grown into the back
        z = .74 - i * .056; a = rng.uniform(-1.05, 1.05); r = .52 if z > 0 else .44
        m.box((np.sin(a) * r * .82, 1.53 + np.cos(a) * r, z), (.12, .05, .13), ('#69716f', '#7f8a84', K3, WEED)[i % 4], 'chest' if z > .1 else 'spine' if z > -.5 else 'root', .02, R=rot(.3, 0, 0) @ rot(0, 0, -a), r=.02)
    def legs(sd, s):
        m.cone((.24 * s, 1.42, .48), (.31 * s, .78, .46), .23, .1, K1, 'F' + sd + '1', .08); m.cone((.31 * s, .78, .46), (.31 * s, .2, .5), .09, .062, K2, 'F' + sd + '2', .04); m.cone((.31 * s, .2, .5), (.31 * s, .05, .57), .075, .11, PALE, 'F' + sd + '3', .02)
        m.cone((.2 * s, 1.45, -.75), (.3 * s, .87, -.55), .28, .13, K1, 'B' + sd + '1', .08); m.cone((.3 * s, .85, -.55), (.29 * s, .4, -.9), .11, .066, K2, 'B' + sd + '2', .04); m.tube([(.29 * s, .4, -.9), (.29 * s, .16, -.84), (.29 * s, .05, -.77)], [.062, .066, .105], PALE, 'B' + sd + '3', .02)
        for i in range(4): a = i * 1.6; m.tube([(.31 * s + .1 * np.cos(a), .9, .46 + .1 * np.sin(a)), (.31 * s + .11 * np.cos(a), .5, .48 + .1 * np.sin(a))], [.03, .006], WEED, 'F' + sd + '2', .02, wind=.4)
    lr(legs)
    m.cone((0, 1.6, -1.02), (0, 1.45, -1.2), .1, .07, K1, 'tail1', .04); m.cone((0, 1.45, -1.2), (0, .95, -1.28), .075, .01, WEED, 'tail2', .03, wind=.8)
    m.disp = lambda P: (P[:, 1] < 2.5) * (.028 * np.abs(noise(P * np.array([1.4, .5, .6], np.float32), 11)) + .011 * noise(P, 26) - .012)
    def paint(v, n, c, e, g, ao):
        mo = np.clip((n[:, 1] - .4 + .7 * fbm(v, 3.2)) * 2.2, 0, 1)[:, None] * (g < .35)[:, None] * (e < .1)[:, None] * .6; c = c * (1 - mo) + np.array(hexc('#4c7355')) * mo
        return c * (.82 + .3 * noise(v, 13)[:, None]), e, np.clip(g + .12, 0, 1)
    m.paint = paint
    return m

def quill():
    """Quillback: a low, badger-shouldered beast with a fan of long bone quills. It keeps away and shoots them."""
    m = Model(.05); Q1, Q2, Q3 = '#3c4238', '#262b26', '#5a5a44'
    d = dict(hips=(0, .62, -.42), spine=(0, .68, -.1), chest=(0, .66, .22), neck=(0, .66, .46), head=(0, .66, .68), jaw=(0, .57, .74), tail1=(0, .66, -.68), tail2=(0, .56, -.86),
             F=((.2, .54, .3), (.22, .3, .28), (.22, .09, .3)), B=((.2, .54, -.42), (.22, .32, -.34), (.21, .14, -.48)))
    quad(m, d)
    m.ell((0, .68, .2), (.31, .31, .34), Q1, 'chest', .1); m.ell((0, .7, -.1), (.32, .3, .36), Q1, 'spine', .1); m.ell((0, .63, -.42), (.27, .28, .3), Q1, 'root', .1)
    m.cone((0, .7, .4), (0, .66, .62), .23, .16, Q2, 'neck', .08); m.ell((0, .69, .7), (.14, .13, .16), Q2, 'head', .05); m.cone((0, .69, .76), (0, .57, 1.08), .1, .045, BONE, 'head', .03, gloss=.5); m.ell((0, .74, .72), (.115, .07, .13), BONE, 'head', .03, gloss=.5)
    m.cone((0, .57, .76), (0, .5, .98), .06, .03, Q2, 'jaw', .02)
    lr(lambda sd, s: (m.ell((.066 * s, .71, .86), (.036, .034, .04), '#0c0a14', 'head', .01, cut=True), m.ell((.056 * s, .706, .84), (.042, .04, .042), '#c07bff', 'head', .005, em=1), m.tube([(.07 * s, .8, .66), (.16 * s, .92, .58), (.17 * s, 1.06, .62)], [.028, .02, .005], BONE2, 'head', .012)))
    rng = np.random.default_rng(21)
    for i in range(46): # the quills, longest over the shoulders, with a lit tip
        z = .32 - (i % 12) * .072; a = rng.uniform(-1.15, 1.15); L = (.62 - .32 * abs(z - .08)) * rng.uniform(.8, 1.15); b = 'chest' if z > .05 else 'spine' if z > -.28 else 'root'; o = np.array([np.sin(a) * .27, .7 + np.cos(a) * .25, z]); dr = np.array([np.sin(a) * .85, np.cos(a) * .95, -.62]); dr /= np.linalg.norm(dr); e = o + dr * L
        m.cone(tuple(o), tuple(e), .026, .009, BONE if i % 3 else '#8d7a55', b, .012, gloss=.55, wind=.12); m.cone(tuple(o + dr * L * .8), tuple(e + dr * .05), .02, .003, '#b56bff', b, .006, em=.8)
    def legs(sd, s):
        m.cone((.17 * s, .58, .3), (.22 * s, .3, .28), .13, .075, Q1, 'F' + sd + '1', .06); m.cone((.22 * s, .3, .28), (.22 * s, .09, .3), .07, .05, Q2, 'F' + sd + '2', .03); m.cone((.22 * s, .07, .3), (.22 * s, .045, .42), .058, .05, Q3, 'F' + sd + '3', .03)
        m.cone((.15 * s, .58, -.42), (.22 * s, .32, -.34), .16, .085, Q1, 'B' + sd + '1', .06); m.cone((.22 * s, .32, -.34), (.21 * s, .14, -.48), .07, .045, Q2, 'B' + sd + '2', .03); m.cone((.21 * s, .1, -.46), (.21 * s, .045, -.34), .05, .05, Q3, 'B' + sd + '3', .03)
        for x in (-.03, 0, .03): m.cone((.22 * s + x, .045, .44), (.22 * s + x * 1.3, .015, .54), .016, .003, BONE, 'F' + sd + '3', .006)
    lr(legs)
    m.cone((0, .64, -.66), (0, .56, -.86), .1, .07, Q1, 'tail1', .04); m.cone((0, .56, -.86), (0, .42, -1.12), .07, .012, Q2, 'tail2', .03, wind=.5)
    m.disp = lambda P: .013 * noise(P * np.array([1, 1, .4], np.float32), 18) + .006 * noise(P, 36)
    return m

def bear():
    """Moss bear: a hill that walks. Moss, stones and a young tree have grown on its back; its face is an old skull."""
    m = Model(.07); H1, H2, H3, M1, M2 = '#3b3027', '#271f1b', '#59483a', '#4f7434', '#6d9440'
    d = dict(hips=(0, 1.12, -.8), spine=(0, 1.28, -.2), chest=(0, 1.32, .42), neck=(0, 1.3, .86), head=(0, 1.22, 1.2), jaw=(0, 1.06, 1.28), tail1=(0, 1.2, -1.26), tail2=(0, 1.08, -1.38),
             F=((.42, 1.05, .52), (.47, .58, .5), (.47, .16, .54)), B=((.36, .95, -.8), (.42, .56, -.66), (.41, .2, -.84)))
    quad(m, d)
    m.ell((0, 1.38, .4), (.62, .66, .62), H1, 'chest', .16); m.ell((0, 1.3, -.2), (.58, .58, .66), H1, 'spine', .16); m.ell((0, 1.14, -.8), (.52, .54, .54), H1, 'root', .16); m.ell((0, 1.72, .32), (.42, .34, .46), H2, 'chest', .14)
    m.cone((0, 1.42, .76), (0, 1.27, 1.12), .43, .31, H2, 'neck', .12); m.ell((0, 1.25, 1.22), (.29, .28, .3), H2, 'head', .08)
    m.ell((0, 1.36, 1.26), (.26, .15, .27), BONE, 'head', .03, gloss=.45); m.cone((0, 1.27, 1.36), (0, 1.13, 1.7), .19, .12, BONE, 'head', .05, gloss=.45); m.ell((0, 1.17, 1.78), (.08, .06, .05), '#120c0a', 'head', .02, gloss=.7)
    m.cone((0, 1.06, 1.26), (0, .96, 1.62), .15, .09, H2, 'jaw', .04)
    lr(lambda sd, s: (m.ell((.135 * s, 1.34, 1.46), (.062, .056, .07), '#0e0806', 'head', .012, cut=True), m.ell((.12 * s, 1.335, 1.425), (.062, .056, .062), '#9dff4a', 'head', .005, em=1), m.ell((.25 * s, 1.52, 1.08), (.1, .1, .05), H1, 'head', .04),
                      m.cone((.09 * s, 1.1, 1.66), (.1 * s, .93, 1.68), .035, .005, BONE, 'head', .008, gloss=.6), m.cone((.085 * s, 1.0, 1.58), (.1 * s, 1.14, 1.6), .028, .004, BONE, 'jaw', .008, gloss=.6)))
    # one antler whole, one snapped long ago
    m.tube([(.2, 1.46, 1.12), (.46, 1.72, 1.0), (.62, 2.02, 1.08), (.58, 2.34, 1.24)], [.075, .066, .05, .01], BONE2, 'head', .02)
    for a, b, r in [((.46, 1.72, 1.0), (.52, 1.8, 1.4), .048), ((.58, 1.92, 1.05), (.88, 2.1, .98), .042)]: m.cone(a, b, r, .007, BONE2, 'head', .02)
    m.tube([(-.2, 1.46, 1.12), (-.44, 1.7, 1.0), (-.52, 1.84, 1.03)], [.075, .066, .06], BONE2, 'head', .02)
    # shag hanging off chest, flanks and forearms
    rng = np.random.default_rng(8)
    for i in range(46):
        z = .74 - (i % 12) * .14; s = 1 if i % 2 else -1; b = 'chest' if z > .1 else 'spine' if z > -.5 else 'root'; w = .58 if z > -.5 else .48; y = 1.12 + rng.uniform(-.1, .22)
        m.cone((w * s, y, z), ((w + .05) * s, y - rng.uniform(.3, .5), z - .1), .1, .012, (H1, H2, H3, M1)[i % 4], b, .04, wind=.4)
    for i in range(9): a = i / 8 * 2 - 1; m.cone((a * .3, 1.16, .98), (a * .32, .7 + .1 * abs(a), .98), .1, .012, M1 if i % 3 == 0 else H2, 'neck', .04, wind=.5)
    # what grew on it: stones, caps that glow, and a sapling
    for i in range(20):
        z = .62 - i * .075; a = rng.uniform(-.95, .95); r = .62; y = 1.36 if z > -.5 else 1.14
        m.ell((np.sin(a) * r * .9, y + np.cos(a) * r * .98, z), (.15, .06, .16), M1 if i % 2 else M2, 'chest' if z > .1 else 'spine' if z > -.5 else 'root', .05, R=rot(0, 0, -a), wind=.1)
    for c, r, b in [((.3, 1.9, .1), (.17, .13, .15), 'chest'), ((-.34, 1.84, -.16), (.2, .15, .17), 'spine'), ((.16, 1.68, -.7), (.17, .12, .15), 'root'), ((-.18, 2.03, .46), (.13, .1, .14), 'chest')]: m.box(c, r, '#767d78', b, .03, R=rot(.3, rng.uniform(0, 3), .2), r=.05)
    for x, y, z, h, r, b in [(.44, 1.72, .36, .16, .085, 'chest'), (.52, 1.6, .24, .11, .06, 'chest'), (-.42, 1.68, -.34, .17, .09, 'spine'), (-.3, 1.74, -.46, .12, .065, 'spine'), (.34, 1.52, -.66, .15, .08, 'root'), (.1, 1.98, .2, .13, .07, 'chest')]:
        m.cone((x, y, z), (x * 1.08, y + h, z), .03, .022, '#d8d2b0', b, .01); m.ell((x * 1.08, y + h, z), (r, r * .55, r), '#b8ff6a', b, .01, em=.7, gloss=.6)
    m.tube([(-.05, 1.9, -.05), (-.1, 2.3, -.1), (-.04, 2.66, -.16)], [.06, .042, .018], '#4a3a2b', 'spine', .02, wind=.2)
    for i in range(11): a = i * 2.4; h = 2.25 + .05 * i; r = .3 - .016 * i; m.ell((-.07 + np.cos(a) * r, h, -.12 + np.sin(a) * r), (.15, .085, .15), M2 if i % 2 else '#86a84a', 'spine', .05, wind=.7)
    def legs(sd, s):
        m.cone((.38 * s, 1.15, .5), (.47 * s, .58, .5), .29, .2, H1, 'F' + sd + '1', .1); m.cone((.47 * s, .58, .5), (.47 * s, .16, .54), .2, .16, H2, 'F' + sd + '2', .05); m.ell((.47 * s, .11, .62), (.19, .12, .24), H2, 'F' + sd + '3', .04)
        m.cone((.32 * s, 1.02, -.8), (.42 * s, .56, -.66), .32, .19, H1, 'B' + sd + '1', .1); m.cone((.42 * s, .56, -.66), (.41 * s, .2, -.84), .18, .14, H2, 'B' + sd + '2', .05); m.ell((.41 * s, .1, -.74), (.17, .11, .23), H2, 'B' + sd + '3', .04)
        for i in range(5): a = i * 1.26; m.cone((.47 * s + .17 * np.cos(a), .56, .51 + .17 * np.sin(a)), (.47 * s + .2 * np.cos(a), .24, .52 + .2 * np.sin(a)), .07, .01, H3 if i % 2 else M1, 'F' + sd + '2', .03, wind=.3)
        for x in (-.11, -.04, .04, .11): m.cone((.47 * s + x, .09, .8), (.47 * s + x * 1.15, .02, 1.0), .034, .005, BONE, 'F' + sd + '3', .008, gloss=.6); m.cone((.41 * s + x, .08, -.56), (.41 * s + x * 1.1, .02, -.42), .028, .005, BONE, 'B' + sd + '3', .008, gloss=.6)
    lr(legs)
    m.cone((0, 1.2, -1.24), (0, 1.08, -1.38), .13, .1, H1, 'tail1', .04); m.cone((0, 1.08, -1.38), (0, .96, -1.46), .1, .03, M1, 'tail2', .03)
    m.disp = lambda P: .026 * noise(P * np.array([1, .6, .45], np.float32), 11) + .012 * noise(P, 27)
    def paint(v, n, c, e, g, ao):
        mo = np.clip((n[:, 1] - .3 + .8 * fbm(v, 2.6)) * 2.4, 0, 1)[:, None] * (g < .35)[:, None] * (e < .1)[:, None] * .9
        c = c * (1 - mo) + (np.array(hexc('#5b8436')) * (.75 + .5 * noise(v, 9)[:, None])) * mo; return c * (.82 + .32 * noise(v, 14)[:, None]), e, g
    m.paint = paint
    return m

def caller():
    """Caller: a pale hart, thin as a ghost, with candles burning in antlers far too wide for it. It never fights. It sings."""
    m = Model(.05); P1, P2, P3, VEIL = '#cfc8b8', '#a59c8e', '#8d8272', '#5d6f86'
    d = dict(hips=(0, 1.42, -.52), spine=(0, 1.46, -.14), chest=(0, 1.44, .26), neck=(0, 1.62, .48), head=(0, 2.3, .7), jaw=(0, 2.22, .76), tail1=(0, 1.48, -.76), tail2=(0, 1.34, -.86),
             F=((.15, 1.28, .32), (.16, .74, .28), (.16, .18, .32)), B=((.14, 1.3, -.52), (.16, .8, -.38), (.16, .38, -.66)))
    quad(m, d)
    m.ell((0, 1.44, .26), (.21, .31, .33), P1, 'chest', .1); m.cone((0, 1.46, .1), (0, 1.48, -.3), .2, .15, P1, 'spine', .1); m.ell((0, 1.43, -.52), (.18, .22, .26), P1, 'root', .1)
    m.cone((0, 1.58, .42), (0, 2.22, .66), .16, .085, P1, 'neck', .08); m.ell((0, 2.32, .7), (.1, .11, .13), P1, 'head', .04); m.cone((0, 2.32, .76), (0, 2.18, 1.04), .075, .042, P2, 'head', .03); m.cone((0, 2.22, .76), (0, 2.12, .96), .04, .025, P2, 'jaw', .015)
    lr(lambda sd, s: (m.ell((.07 * s, 2.35, .82), (.032, .034, .04), '#fff2c0', 'head', .006, em=1), m.cone((.09 * s, 2.38, .64), (.28 * s, 2.42, .54), .04, .01, P1, 'head', .015)))
    lr(lambda sd, s: m.tube([(.1 * s, 1.66, .16), (.22 * s, 1.46, .14), (.2 * s, 1.24, .2)], [.014, .02, .012], P3, 'chest', .01))
    def candle(x, y, z, h=.16):
        m.cone((x, y, z), (x, y + h, z), .035, .032, '#efe3c0', 'head', .008, gloss=.6); m.ell((x, y + h + .055, z), (.034, .07, .034), '#ffe9a0', 'head', .004, em=1); m.tube([(x + .03, y + h * .8, z), (x + .034, y - .04, z)], [.012, .01], '#efe3c0', 'head', .006)
    def antler(sd, s):
        B = lambda x, y, z: (x * s, y, z)
        m.tube([B(.05, 2.42, .68), B(.26, 2.62, .56), B(.62, 2.72, .5), B(.96, 2.94, .54), B(1.12, 3.28, .66)], [.05, .046, .042, .034, .012], P3, 'head', .02)
        for a, b, r in [((.26, 2.62, .56), (.3, 2.98, .44), .034), ((.44, 2.67, .53), (.46, 2.72, .92), .032), ((.62, 2.72, .5), (.64, 3.16, .4), .034), ((.8, 2.83, .52), (.92, 2.84, .92), .03), ((.96, 2.94, .54), (1.3, 3.02, .5), .03), ((1.02, 3.06, .57), (.88, 3.36, .52), .026)]: m.cone(B(*a), B(*b), r, .014, P3, 'head', .016)
        for c in [(.3, 2.96, .44), (.46, 2.72, .9), (.64, 3.14, .4), (.92, 2.84, .9), (1.3, 3.0, .5), (1.12, 3.26, .66), (.88, 3.34, .52)]: candle(c[0] * s, c[1], c[2], .1 + .06 * ((c[0] * 7) % 1))
        for i in range(5): t = i / 4; x, y = .3 + .7 * t, 2.62 + .28 * t; m.tube([B(x, y, .54), B(x + .02, y - .28, .56), B(x, y - .5 - .14 * (i % 2), .52)], [.02, .022, .004], VEIL, 'head', .012, wind=1)
    lr(antler)
    # a mourner's veil over neck and back
    for i in range(15): a = i / 14 * 2 - 1; m.tube([(a * .14, 1.86 - .1 * abs(a), .5 - .1 * abs(a)), (a * .24, 1.5, .5 - .22 * abs(a)), (a * .27, 1.0 + .14 * (i % 3), .46 - .2 * abs(a))], [.05, .044, .006], VEIL if i % 2 else '#475469', 'neck', .025, wind=.7)
    for i in range(18): z = .24 - (i % 9) * .1; s = 1 if i > 8 else -1; m.tube([(.05 * s, 1.68, z), (.21 * s, 1.5, z - .01), (.25 * s, 1.0 + .16 * (i % 3), z - .05)], [.05, .042, .006], VEIL if i % 2 else '#475469', 'chest' if z > .1 else 'spine' if z > -.35 else 'root', .025, wind=.6)
    def legs(sd, s):
        m.cone((.12 * s, 1.36, .32), (.16 * s, .74, .28), .11, .046, P1, 'F' + sd + '1', .05); m.cone((.16 * s, .74, .28), (.16 * s, .18, .32), .044, .03, P2, 'F' + sd + '2', .02); m.cone((.16 * s, .18, .32), (.16 * s, .04, .37), .034, .05, '#3a322c', 'F' + sd + '3', .01)
        m.cone((.11 * s, 1.36, -.52), (.16 * s, .82, -.38), .15, .06, P1, 'B' + sd + '1', .05); m.cone((.16 * s, .8, -.38), (.16 * s, .38, -.66), .054, .032, P2, 'B' + sd + '2', .02); m.tube([(.16 * s, .38, -.66), (.16 * s, .14, -.6), (.16 * s, .04, -.55)], [.03, .032, .05], '#5d5146', 'B' + sd + '3', .01)
    lr(legs)
    m.cone((0, 1.48, -.74), (0, 1.34, -.86), .05, .035, P1, 'tail1', .03); m.cone((0, 1.34, -.86), (0, .9, -.92), .04, .006, VEIL, 'tail2', .02, wind=.8)
    m.disp = lambda P: .009 * noise(P * np.array([1.2, .5, .7], np.float32), 15) + .005 * noise(P, 34)
    return m

def stoat():
    """Drift stoat: long, white and hungry. It swims under the snow and comes up beneath your feet."""
    m = Model(.045); W1, W2, W3, IC = '#dfe6ea', '#b4c2cc', '#20242c', '#8fd2ee'
    d = dict(hips=(0, .6, -.72), spine=(0, .66, -.22), chest=(0, .62, .36), neck=(0, .76, .66), head=(0, .98, .92), jaw=(0, .9, .98), tail1=(0, .62, -1.0), tail2=(0, .62, -1.42),
             F=((.17, .5, .42), (.21, .28, .38), (.21, .08, .44)), B=((.17, .5, -.7), (.22, .3, -.58), (.21, .12, -.74)))
    quad(m, d)
    m.ell((0, .62, .36), (.21, .23, .32), W1, 'chest', .1); m.cone((0, .64, .16), (0, .68, -.3), .19, .18, W1, 'spine', .1); m.ell((0, .62, -.7), (.2, .22, .34), W1, 'root', .1); m.cone((0, .68, .56), (0, .96, .86), .185, .13, W1, 'neck', .08)
    m.ell((0, 1.0, .93), (.145, .125, .18), W1, 'head', .04); m.cone((0, 1.03, .98), (0, .94, 1.27), .1, .045, BONE, 'head', .03, gloss=.5); m.ell((0, 1.07, .96), (.11, .06, .13), BONE, 'head', .03, gloss=.5); m.ell((0, .95, 1.31), (.028, .024, .02), '#15161a', 'head', .01); m.cone((0, .91, 1.0), (0, .85, 1.22), .06, .03, W3, 'jaw', .02)
    lr(lambda sd, s: (m.ell((.068 * s, 1.045, 1.09), (.036, .033, .04), '#070a10', 'head', .01, cut=True), m.ell((.058 * s, 1.04, 1.068), (.042, .038, .042), '#4fd8ff', 'head', .005, em=1), m.ell((.115 * s, 1.12, .84), (.05, .055, .025), W2, 'head', .02), m.tube([(.06 * s, 1.1, .9), (.17 * s, 1.27, .8), (.21 * s, 1.46, .86)], [.03, .023, .005], BONE2, 'head', .012), m.cone((.17 * s, 1.27, .8), (.29 * s, 1.34, .74), .02, .004, BONE2, 'head', .01), m.cone((.03 * s, .92, 1.24), (.034 * s, .8, 1.25), .018, .003, BONE, 'head', .006, gloss=.6)))
    rng = np.random.default_rng(5)
    for i in range(24): # a comb of ice down the back
        z = .62 - i * .066; h = .26 * np.sin((i + 2) / 27 * np.pi) + .06; b = 'neck' if z > .52 else 'chest' if z > .1 else 'spine' if z > -.45 else 'root'; x = rng.uniform(-.05, .05); m.cone((x, .8, z), (x * 2.4, .84 + h, z - .13), .036, .004, IC, b, .012, gloss=.95)
    for i in range(26):
        z = .5 - (i % 13) * .1; s = 1 if i % 2 else -1; b = 'chest' if z > .1 else 'spine' if z > -.45 else 'root'; m.cone((.17 * s, .58, z), (.2 * s, .4 - .04 * (i % 3), z - .08), .06, .008, W2 if i % 3 else W1, b, .03, wind=.4)
    def legs(sd, s):
        m.cone((.14 * s, .54, .42), (.21 * s, .28, .38), .1, .062, W1, 'F' + sd + '1', .05); m.cone((.21 * s, .28, .38), (.21 * s, .08, .44), .058, .05, W2, 'F' + sd + '2', .03); m.cone((.21 * s, .06, .44), (.21 * s, .045, .56), .062, .055, W3, 'F' + sd + '3', .03)
        m.cone((.14 * s, .56, -.7), (.22 * s, .3, -.58), .13, .07, W1, 'B' + sd + '1', .05); m.cone((.22 * s, .3, -.58), (.21 * s, .12, -.74), .062, .045, W2, 'B' + sd + '2', .03); m.cone((.21 * s, .08, -.72), (.21 * s, .045, -.58), .05, .055, W3, 'B' + sd + '3', .03)
        for x in (-.035, 0, .035): m.cone((.21 * s + x, .05, .58), (.21 * s + x * 1.5, .015, .72), .017, .003, IC, 'F' + sd + '3', .005, gloss=.95)
    lr(legs)
    m.cone((0, .64, -.96), (0, .62, -1.42), .1, .085, W1, 'tail1', .05, wind=.3); m.cone((0, .62, -1.42), (0, .66, -1.9), .1, .02, W3, 'tail2', .04, wind=.7)
    m.disp = lambda P: .011 * noise(P * np.array([1, 1, .35], np.float32), 19) + .005 * noise(P, 38); return m

def mother():
    """The Hoarmother: the giants' last beast. She carries their barrow on her back, and its candles have never gone out."""
    m = Model(.07); H1, H2, H3, SN, IR = '#6a5648', '#4a3b34', '#8a7666', '#c3d0d8', '#474d58'
    d = dict(hips=(0, 1.5, -.95), spine=(0, 1.62, -.3), chest=(0, 1.66, .42), neck=(0, 1.86, .92), head=(0, 1.96, 1.3), jaw=(0, 1.62, 1.42), tail1=(0, 1.56, -1.45), tail2=(0, 1.2, -1.56),
             F=((.46, 1.35, .56), (.5, .75, .54), (.5, .2, .56)), B=((.42, 1.3, -.95), (.47, .75, -.84), (.47, .22, -.96)))
    quad(m, d)
    m.ell((0, 1.72, .4), (.7, .78, .72), H1, 'chest', .16); m.ell((0, 1.6, -.3), (.68, .68, .8), H1, 'spine', .16); m.ell((0, 1.42, -.98), (.6, .62, .6), H1, 'root', .16); m.cone((0, 1.86, .85), (0, 1.98, 1.2), .5, .42, H2, 'neck', .12)
    m.ell((0, 2.08, 1.34), (.42, .46, .4), H2, 'head', .1); m.ell((0, 2.38, 1.3), (.3, .24, .3), H3, 'head', .1); m.ell((0, 2.02, 1.62), (.3, .34, .14), BONE, 'head', .05, gloss=.45)
    m.tube([(0, 1.86, 1.66), (0, 1.45, 1.9), (0, .98, 1.94), (0, .62, 1.86), (0, .42, 2.0)], [.21, .165, .13, .1, .075], H2, 'jaw', .06); [m.cone((0, 1.6 - .16 * i, 1.83 + .02 * i), (0, 1.57 - .16 * i, 1.83 + .02 * i), .19 - .013 * i, .19 - .013 * i, H1, 'jaw', .02) for i in range(6)]
    lr(lambda sd, s: (m.ell((.23 * s, 2.12, 1.64), (.075, .065, .08), '#06080c', 'head', .015, cut=True), m.ell((.225 * s, 2.115, 1.62), (.072, .06, .06), '#7fe6ff', 'head', .005, em=1), m.ell((.5 * s, 2.0, 1.14), (.09, .34, .24), H1, 'head', .05, wind=.3),
                      m.tube([(.24 * s, 1.72, 1.6), (.44 * s, 1.28, 2.0), (.56 * s, 1.06, 2.5), (.44 * s, 1.24, 2.96), (.2 * s, 1.62, 3.1)], [.13, .125, .105, .075, .015], BONE, 'head', .03, gloss=.6),
                      m.cone((.38 * s, 1.42, 1.86), (.42 * s, 1.34, 1.94), .16, .155, IR, 'head', .02, gloss=.7), m.cone((.52 * s, 1.13, 2.3), (.535 * s, 1.1, 2.38), .135, .13, '#b98a3c', 'head', .02, gloss=.8),
                      m.tube([(.22 * s, 2.46, 1.24), (.62 * s, 2.8, 1.0), (.95 * s, 2.98, 1.15), (1.05 * s, 3.36, 1.3)], [.1, .085, .06, .01], BONE2, 'head', .03), m.cone((.62 * s, 2.8, 1.0), (.74 * s, 3.24, .78), .06, .01, BONE2, 'head', .02), m.cone((.86 * s, 2.93, 1.1), (.92 * s, 2.98, 1.6), .055, .01, BONE2, 'head', .02)))
    rng = np.random.default_rng(12)
    for i in range(76): # the long coat, stiff with frost at the ends
        z = 1.0 - (i % 19) * .125; s = 1 if i % 2 else -1; b = 'neck' if z > .82 else 'chest' if z > .05 else 'spine' if z > -.65 else 'root'; w = (.66 if z > -.6 else .56) * (.8 if z > .8 else 1); y = 1.4 + rng.uniform(-.12, .3); L = rng.uniform(.5, .85); m.cone((w * s, y, z), ((w + .04) * s, y - L, z - .06), .115, .02, (H1, H2, H3, H1)[i % 4], b, .04, wind=.35); m.cone(((w + .035) * s, y - L * .85, z - .05), ((w + .045) * s, y - L * 1.12, z - .07), .045, .005, SN, b, .02, gloss=.8, wind=.35)
    for i in range(11): a = i / 10 * 2 - 1; m.cone((a * .42, 1.5, 1.02), (a * .42, .72 + .15 * abs(a), 1.02), .115, .015, H2 if i % 2 else H3, 'neck', .04, wind=.4)
    # the barrow: a hill of turf and stone, a doorway with light in it, standing stones, spears and candles
    m.ell((0, 2.34, -.22), (.6, .42, .78), '#50584e', 'spine', .12); m.ell((0, 2.5, -.2), (.44, .4, .56), SN, 'spine', .08)
    for i in range(13): a = i / 13 * 6.283; m.box((np.cos(a) * .56, 2.36, -.22 + np.sin(a) * .74), (.1, .2 + .06 * (i % 3), .06), '#5d6670', 'spine', .02, R=rot(0, -a + 1.57, 0), r=.03)
    for s in (-1, 1): m.box((.2 * s, 2.62, .36), (.07, .28, .09), '#737c84', 'spine', .02, r=.03)
    m.box((0, 2.92, .36), (.34, .07, .12), '#737c84', 'spine', .02, r=.03); m.box((0, 2.62, .33), (.13, .24, .06), '#7fe6ff', 'spine', .01, r=.02, em=.95)
    for x, z, h, rx, rz in ((-.3, -.5, 1.3, -.2, .2), (.24, -.62, 1.55, -.25, -.16), (.42, -.1, 1.15, .06, -.36), (-.44, .02, 1.05, .1, .4)): e = np.array([x, 2.55, z]) + rot(rx, 0, rz) @ np.array([0, h, 0]); m.cone((x, 2.3, z), tuple(e), .028, .024, '#4a3626', 'spine', .01); m.cone(tuple(e), tuple(e + (e - [x, 2.3, z]) * .16), .065, .004, IR, 'spine', .01, gloss=.8); q = np.array([x, 2.3, z]) * .25 + e * .75; [m.tube([tuple(q + [.0, -.07 * j, 0]), tuple(q + [.06, -.1 - .07 * j, -.24]), tuple(q + [.02, -.16 - .07 * j, -.46 + .05 * j])], [.04, .042, .01], '#8f3030' if j % 2 else '#b7ab90', 'spine', .01, wind=.9) for j in range(4)]
    for i in range(12): a = i * .55; x, z = np.cos(a) * (.3 + .06 * (i % 3)), -.2 + np.sin(a) * .46; y = 2.74 - .03 * (i % 3); m.cone((x, y - .1, z), (x, y + .1, z), .032, .028, '#d8cfb4', 'spine', .006); m.ell((x, y + .16, z), (.024, .06, .024), '#ffc46a', 'spine', .003, em=1)
    for s in (-1, 1): m.tube([(.6 * s, 2.3, .2), (.72 * s, 1.75, .3), (.62 * s, 1.1, .36)], [.04, .04, .04], IR, 'chest', .015, gloss=.7); m.tube([(.6 * s, 2.2, -.6), (.68 * s, 1.6, -.62), (.58 * s, 1.0, -.6)], [.04, .04, .04], IR, 'spine', .015, gloss=.7); m.box((.73 * s, 1.72, .32), (.03, .15, .13), '#b98a3c', 'chest', .01, r=.02, gloss=.8)
    def legs(sd, s):
        m.cone((.42 * s, 1.45, .54), (.5 * s, .75, .54), .33, .24, H1, 'F' + sd + '1', .1); m.cone((.5 * s, .75, .54), (.5 * s, .2, .56), .235, .22, H2, 'F' + sd + '2', .06); m.cone((.5 * s, .2, .57), (.5 * s, .06, .58), .24, .27, H3, 'F' + sd + '3', .03)
        m.cone((.38 * s, 1.36, -.95), (.47 * s, .75, -.84), .36, .24, H1, 'B' + sd + '1', .1); m.cone((.47 * s, .75, -.84), (.47 * s, .22, -.96), .23, .21, H2, 'B' + sd + '2', .06); m.cone((.47 * s, .2, -.94), (.47 * s, .06, -.92), .23, .26, H3, 'B' + sd + '3', .03)
        for i in range(7): a = i * .9; m.cone((.5 * s + .2 * np.cos(a), .8, .54 + .2 * np.sin(a)), (.5 * s + .25 * np.cos(a), .32, .55 + .25 * np.sin(a)), .08, .01, H2 if i % 2 else SN, 'F' + sd + '2', .03, wind=.2); m.cone((.47 * s + .2 * np.cos(a), .8, -.86 + .2 * np.sin(a)), (.47 * s + .25 * np.cos(a), .34, -.92 + .25 * np.sin(a)), .08, .01, H2 if i % 2 else SN, 'B' + sd + '2', .03, wind=.2)
        for x in (-.12, 0, .12): m.ell((.5 * s + x, .07, .82), (.055, .06, .05), BONE2, 'F' + sd + '3', .02, gloss=.5)
    lr(legs)
    m.cone((0, 1.56, -1.45), (0, 1.2, -1.58), .1, .07, H1, 'tail1', .04); m.cone((0, 1.2, -1.58), (0, .8, -1.6), .07, .09, H2, 'tail2', .03, wind=.6)
    m.disp = lambda P: (P[:, 1] < 2.25) * (.022 * np.abs(noise(P * np.array([1.3, .35, 1.3], np.float32), 10)) + .008 * noise(P * np.array([1, .3, 1], np.float32), 24) - .008)
    def paint(v, n, c, e, g, ao):
        k = np.clip((n[:, 1] - .45 + .6 * fbm(v, 2.6)) * 2.2, 0, 1)[:, None] * (e < .1)[:, None] * (g < .45)[:, None] * .75; return c * (1 - k) + np.array(hexc(SN)) * k, e, g
    m.paint = paint; return m
