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
