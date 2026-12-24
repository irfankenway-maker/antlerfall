"""The people of Lanternrest: one body, dressed seven ways. Same bones as the hunter."""
import numpy as np
from sdf import Model, noise, fbm, rot, hexc
from hero import skeleton, lr
IR, BZ, LE, WD, FU = '#5d6462', '#b9883c', '#3f2a1b', '#5a4028', '#8f7c62'
WHO = {
    'smith': dict(skin='#b9805c', hair='#2a1d18', coat='#5b3a2a', coat2='#3b2a22', trim='#a8642c', w=1.16, bare=1, apron='#4a3222', bun=1, brow='#22150f', lip='#7a3426'),
    'nan': dict(skin='#e0b294', hair='#cfc6b4', coat='#35606a', coat2='#24464f', trim='#c9a24a', w=1.12, skirt=1, scarf='#b1402e', shawl='#8a6a3a', brow='#a89a86', lip='#8f3b30'),
    'healer': dict(skin='#8a5a40', hair='#d9d6cc', coat='#4c5a37', coat2='#36422a', trim='#c9b46a', w=.94, skirt=1, hood='#3d4a2e', shawl='#6d7a48', brow='#cfcabc', lip='#6d2f28'),
    'tam': dict(skin='#d29a78', hair='#8c4a22', coat='#7a6a3c', coat2='#54492c', trim='#2f5560', w=1.0, hat='#4a4a30', beard=1, brow='#6e3a1a', lip='#7e3a2c'),
    'pip': dict(skin='#e6b698', hair='#b5652a', coat='#a03c2c', coat2='#7a2c24', trim='#e0b050', w=.9, child=1, scarf2='#d8b25a', brow='#7a3f18', lip='#a04a3a'),
    'guard': dict(skin='#c99676', hair='#3a2a20', coat='#4a5560', coat2='#323a44', trim='#9fb0b4', w=1.06, helm=1, mail=1, beard=1, brow='#2c1f18', lip='#743226'),
    'baker': dict(skin='#d8a384', hair='#6b4a2c', coat='#cfc4aa', coat2='#a99c80', trim='#8a3b2a', w=1.2, apron='#e6dfcf', cap='#ece6d8', tash=1, brow='#4e3420', lip='#8a4334'),
    'midwife': dict(skin='#b98462', hair='#a49e92', coat='#566b4e', coat2='#3f5039', trim='#e0d6c0', w=1.04, skirt=1, scarf='#e4dccb', scarf_='#c9bda2', towel=1, brow='#8d8676', lip='#843f33'),
    'weaver': dict(skin='#8e5c3e', hair='#17120f', coat='#3d7068', coat2='#2a5049', trim='#e0b050', w=.95, skirt=.6, loose=1, net=1, brow='#120e0c', lip='#7d3428'),
    'sentry': dict(skin='#a97a5c', hair='#77736c', coat='#5a4038', coat2='#3f2c27', trim='#9fb0b4', w=1.12, mail=1, beard=1, bald=1, scar=1, cloak='#4a2a28', brow='#5e5a54', lip='#6f3226'),
    'lad': dict(skin='#dba888', hair='#2f2018', coat='#35506e', coat2='#263a52', trim='#c9a24a', w=.95, tousle=1, scarf2='#a8402f', brow='#241812', lip='#94483a'),
    'fisher': dict(skin='#a87150', hair='#1f1a18', coat='#5a4a6a', coat2='#3f3550', trim='#c98a3a', w=.98, skirt=.6, braid=1, brow='#1a1412', lip='#86382c'),
}
def ring(m, y, rx, rz, r, col, bone, k=.008, x0=0, z0=0, n=13, **kw): m.tube([(x0 + np.sin(a) * rx, y, z0 + np.cos(a) * rz) for a in np.linspace(0, 6.283, n)], [r] * n, col, bone, k, **kw)
def person(kind):
    d = WHO[kind]; g = d.get; m = Model(.03); skeleton(m); w = g('w'); C, C2, TR, SK, HA = d['coat'], d['coat2'], d['trim'], d['skin'], d['hair']; ch = g('child'); hs = 1.24 if ch else 1.0
    m.ell((0, 1.37, 0), (.205 * w, .16, .145 * w), C, 'chest', .06); m.cone((0, 1.27, .0), (0, 1.1, .005), .165 * w, .155 * w, C, 'spine', .06); m.ell((0, 1.0, 0), (.18 * w, .12, .15 * w), C2, 'hips', .05)
    ring(m, 1.075, .172 * w, .16 * w, .026, LE, 'hips', gloss=.5); m.box((0, 1.075, .165 * w), (.04, .034, .014), BZ, 'hips', .005, gloss=.9)
    if g('mail'):
        for i in range(4): ring(m, 1.42 - i * .075, (.2 - .012 * i) * w, (.15 - .003 * i) * w, .03, IR if i % 2 else '#79827f', 'chest' if i < 2 else 'spine', .006, gloss=.85)
        m.box((0, 1.33, .155 * w), (.075, .1, .012), TR, 'chest', .01); m.box((0, 1.33, .168 * w), (.012, .07, .01), BZ, 'chest', .004, gloss=.9); m.box((0, 1.36, .168 * w), (.045, .012, .01), BZ, 'chest', .004, gloss=.9)
    # skirts: long for some, a short coat for the rest
    sk = g('skirt') or 0; n = 15; L = .82 if sk == 1 else .6 if sk else .34; bot = .33 if sk == 1 else .28
    for i in range(n):
        a = i / n * 6.283 + .2; x, z = np.sin(a), np.cos(a); bn = 'thL' if x > .34 and not sk == 1 else 'thR' if x < -.34 and not sk == 1 else 'hips'
        if g('apron') and z > .75: continue
        k = 4 if L > .5 else 2
        for j in range(k): t = (j + .5) / k; r = .165 * w + (bot - .165) * t ** .8 + .009 * (i % 2); m.box((x * r, 1.06 - L * t, z * r * .92), (.052 + .022 * t, L / k * .56, .013), C if i % 2 else C2, bn, .012, R=rot(0, a, 0) @ rot(-.18, 0, 0), r=.01, wind=.1 * t)
        r = bot + .012; m.box((x * r, 1.065 - L, z * r * .92), (.075, .016, .017), TR, bn, .006, R=rot(0, a, 0) @ rot(-.18, 0, 0), r=.008, wind=.1)
    if g('apron'):
        m.box((0, 1.3, .15 * w), (.115, .14, .014), g('apron'), 'chest', .012, R=rot(-.05, 0, 0), gloss=.45); m.box((0, .84, .19), (.17, .25, .014), g('apron'), 'hips', .015, R=rot(-.1, 0, 0), gloss=.45, wind=.04); m.box((.07, .9, .215), (.06, .05, .012), LE, 'hips', .008, R=rot(-.1, 0, 0), gloss=.5)
        lr(lambda sd, s: m.cone((.1 * s, 1.43, .13 * w), (.1 * s, 1.53, .02), .014, .014, LE, 'chest', .006, gloss=.5)); m.cone((-.17, 1.05, .1), (-.19, .82, .12), .016, .02, IR, 'hips', .004, gloss=.8)
    else: # something at the belt
        m.box((.17 * w, .99, .08), (.045, .06, .045), LE, 'hips', .01, r=.02, gloss=.4)
        for i in range(3): m.cone((-.15 * w - .02 * i, 1.04, .1 - .04 * i), (-.17 * w - .02 * i, .9 - .03 * (i % 2), .11 - .04 * i), .011, .015, (TR, BZ, FU)[i], 'hips', .004, gloss=.5)
    # neck and head, faces with brows and eyes
    c = lambda x, y, z: (x * hs, 1.60 + (y - 1.60) * hs, z * hs); q = lambda *r: tuple(v * hs for v in r)
    m.cone((0, 1.48, 0), c(0, 1.62, .01), .062, .06 * hs, SK, 'neck', .02); m.ell(c(0, 1.715, .012), q(.095, .122, .105), SK, 'head', .02); m.ell(c(0, 1.65, .05), q(.066 * (1.1 if w > 1.1 else 1), .052, .062), SK, 'head', .025); dk = '#%02x%02x%02x' % tuple(int(v * 215) for v in hexc(SK)); m.cone(c(0, 1.735, .108), c(0, 1.69, .13), .012 * hs, (.017 if not ch else .012) * hs, dk, 'head', .012)
    lr(lambda sd, s: (m.ell(c(.05 * s, 1.68, .088), q(.027, .024, .02), dk, 'head', .014), m.ell(c(.098 * s, 1.712, .0), q(.018, .03, .02), SK, 'head', .01)))
    m.ell(c(0, 1.655, .098), q(.04, .02, .018), SK, 'head', .014); lr(lambda sd, s: m.ell(c(.056 * s, 1.694, .082), q(.026, .02, .018), '#%02x%02x%02x' % tuple(int(255 * min(1, v * k)) for v, k in zip(hexc(SK), (1.06, .84, .8))), 'head', .014))
    face = Model(.002); face.bones = m.bones; face.soft = .0016; ek = 1.12 if ch else 1.0; iris = d.get('iris', '#33452a')
    def eye(sd, s):
        X = .0405 * s; E = lambda dx, dy, dz: c(X + dx * ek, 1.7285 + dy * ek, dz); Q = lambda *r: q(*(v * ek for v in r))
        face.ell(E(0, 0, .1015), Q(.0205, .0128, .0125), '#efe6d6', 'head', .001); face.ell(E(-.0015 * s, .0005, .1116), Q(.0096, .0102, .0036), iris, 'head', .0004, gloss=.9); face.ell(E(-.0015 * s, .0005, .1141), Q(.0056, .006, .0026), '#0d0b0a', 'head', .0004, gloss=1); face.ell(E(.0012, .0045, .1158), Q(.0017, .0017, .0012), '#ffffff', 'head', .0002, em=.25)
        lid = lambda y, a, col, r: face.tube([E(t * .0225, y * (1 - t * t) - .001 + a * t * s, .1125 - .0115 * t * t) for t in np.linspace(-1, 1, 7)], [r * hs * v for v in (.7, 1, 1.1, 1.1, 1.1, 1, .7)], col, 'head', .001)
        lid(.0118, .001, dk, .0042); lid(-.0112, .001, SK, .0032); lid(.0085, .001, '#2a1a14', .0017)
        face.tube([c((.041 + t * .027) * s, 1.757 + .006 * (1 - t * t) - .003 * t, .112 - .013 * (t + .4) ** 2) for t in np.linspace(-1, 1, 6)], [.0045 * hs, .0066 * hs, .007 * hs, .0064 * hs, .005 * hs, .0025 * hs], d['brow'], 'head', .001)
    lr(eye); sm = lambda y, r, col, z: face.tube([c(t * .029, y + .0045 * t * t, z - .013 * t * t) for t in np.linspace(-1, 1, 8)], [r * hs * v for v in (.35, .8, 1, 1.05, 1.05, 1, .8, .35)], col, 'head', .0008)
    sm(1.6525, .0046, d['lip'], .1165); sm(1.6448, .0056, '#%02x%02x%02x' % tuple(int(255 * min(1, v * 1.22)) for v in hexc(d['lip'])), .116); sm(1.6488, .0014, '#2a100d', .1208)
    if g('scar'): face.tube([c(-.062, 1.775, .098), c(-.052, 1.735, .108), c(-.058, 1.69, .102)], [.002, .003, .002], '#e0b6a2', 'head', .001)
    m.face = face
    # hair, hats, beards
    if not g('bald'): m.ell(c(0, 1.76, -.03), q(.108, .098, .108), HA, 'head', .008)
    lr(lambda sd, s: m.ell(c(.088 * s, 1.74, -.005), q(.022, .055, .05), HA, 'head', .012))
    if g('beard'):
        for i in range(7): a = (i - 3) * .36; m.cone(c(np.sin(a) * .075, 1.672, .03 + np.cos(a) * .07), c(np.sin(a) * .06, 1.57 - .03 * np.cos(a * 1.4), .06 + np.cos(a) * .07), .027 * hs, .012, HA, 'head', .012)
        lr(lambda sd, s: m.cone(c(.006 * s, 1.672, .12), c(.05 * s, 1.655, .1), .013, .008, HA, 'head', .005))
    if g('tash'): lr(lambda sd, s: m.cone(c(.006 * s, 1.667, .122), c(.06 * s, 1.652, .1), .013, .006, HA, 'head', .004))
    if g('cap'): ring(m, 1.80, .112, .116, .024, d['cap'], 'head', .012, z0=-.016); m.ell(c(0, 1.865, -.03), q(.14, .07, .14), d['cap'], 'head', .02); [m.ell(c(.07 * np.sin(a), 1.89, -.03 + .07 * np.cos(a)), q(.06, .045, .06), d['cap'], 'head', .012) for a in (0, 1.3, 2.5, 3.8, 5)]
    if g('loose'):
        for i in range(9): a = 1.35 + i * .43; m.tube([c(np.sin(a) * .1, 1.78, -.03 + np.cos(a) * .1), c(np.sin(a) * .125, 1.68, -.03 + np.cos(a) * .115), (np.sin(a) * .13, 1.53 - .04 * (i % 2), -.04 + np.cos(a) * .12)], [.034, .034, .014], HA, 'head', .014)
        ring(m, 1.79, .107, .107, .012, TR, 'head', z0=-.025)
    if g('tousle'):
        for i in range(11): a = i * .58; m.cone(c(np.sin(a) * .06, 1.82, -.03 + np.cos(a) * .06), c(np.sin(a + .3) * .115, 1.845 - .03 * (i % 3), -.02 + np.cos(a + .3) * .115), .036, .008, HA, 'head', .014)
    if g('net'):
        for i in range(7): t = i / 6; m.tube([(-.2 + .09 * t, 1.5, .06 - .1 * t), (-.06 + .1 * t, 1.34, .165 - .02 * t), (.1 + .08 * t, 1.12 - .04 * t, .16 - .06 * t)], [.007] * 3, '#cdb88a', 'chest', .002)
        for i in range(6): t = i / 5; m.cone((-.2 + .33 * t, 1.5 - .35 * t, .07 + .1 * min(1, t * 2.5)), (-.11 + .3 * t, 1.5 - .36 * t, -.03 + .15 * min(1, t * 2.5)), .006, .006, '#cdb88a', 'chest', .002)
        for i in range(4): m.ell((-.13 + .09 * i, 1.43 - .1 * i, .14 + .012 * i), (.02, .02, .02), '#b1402e', 'chest', .003)
    if g('cloak'):
        for i in range(9): a = 1.75 + i * .35; x, z = np.sin(a), np.cos(a); m.cone((x * .16, 1.5, z * .13), (x * .3, .55, z * .27), .05, .045, d['cloak'], 'chest', .03, wind=.12)
        ring(m, 1.5, .15, .13, .035, FU, 'chest', .012)
    if g('bun'): m.ell(c(0, 1.86, -.06), q(.055, .05, .055), HA, 'head', .012); ring(m, 1.79, .108, .108, .013, TR, 'head', z0=-.02); m.ell(c(.0, 1.80, .085), q(.03, .012, .01), TR, 'head')
    if g('braid'): m.tube([c(.0, 1.76, -.12), (.03, 1.6, -.16), (.05, 1.44, -.17), (.04, 1.3, -.17)], [.04, .038, .034, .018], HA, 'chest', .01); m.ell((.045, 1.31, -.17), (.026, .022, .026), BZ, 'chest', .004, gloss=.9); ring(m, 1.785, .1, .1, .012, TR, 'head', z0=-.02)
    if g('scarf'): m.ell(c(0, 1.775, -.025), q(.125, .105, .122), d['scarf'], 'head', .006); ring(m, 1.768, .12, .12, .016, d.get('scarf_', '#d9843a'), 'head', z0=-.02); m.cone(c(0, 1.72, -.13), c(.05, 1.6, -.17), .04, .014, d['scarf'], 'head', .02, wind=.1); m.cone(c(0, 1.72, -.13), c(-.05, 1.62, -.18), .036, .014, d['scarf'], 'head', .02, wind=.1); m.cone(c(.02, 1.84, .07), c(.05, 1.81, .09), .03, .02, HA, 'head', .01)
    if g('hood'):
        m.ell(c(0, 1.76, -.045), q(.142, .135, .13), d['hood'], 'head', .012); m.tube([c(np.sin(a) * .118, 1.73 + np.cos(a) * .132, .052 - .03 * abs(np.sin(a))) for a in np.linspace(-2.5, 2.5, 12)], [.026] * 12, d['hood'], 'head', .01); m.cone(c(0, 1.66, -.07), (0, 1.5, -.05), .115, .15, d['hood'], 'neck', .03)
        lr(lambda sd, s: m.tube([c(.085 * s, 1.74, .05), (.11 * s, 1.6, .1), (.1 * s, 1.42, .165)], [.014, .017, .009], HA, 'chest', .008))
    if g('hat'): m.cone(c(0, 1.815, -.01), c(0, 1.9, -.03), .118, .075, d['hat'], 'head', .02); ring(m, 1.80, .155, .16, .024, d['hat'], 'head', .03); ring(m, 1.80, .125, .13, .03, d['hat'], 'head', .03); ring(m, 1.835, .113, .113, .014, TR, 'head', z0=-.01); m.cone((.11, 1.84, -.02), (.17, 1.97, -.08), .012, .003, '#d8cfb4', 'head', .004)
    if g('helm'): m.ell((0, 1.79, -.02), (.125, .125, .13), IR, 'head', .006, gloss=.85); ring(m, 1.775, .125, .128, .016, '#79827f', 'head', z0=-.016, gloss=.85); m.box((0, 1.735, .118), (.011, .045, .01), '#79827f', 'head', .004, gloss=.85); m.cone((0, 1.9, -.02), (0, 1.99, -.02), .014, .004, BZ, 'head', .006, gloss=.9); m.cone((0, 1.68, -.04), (0, 1.52, -.02), .11, .14, IR, 'neck', .02, gloss=.7)
    if ch:
        for i in range(9): a = i * .7; m.cone(c(np.sin(a) * .07, 1.82, -.03 + np.cos(a) * .07), c(np.sin(a) * .13, 1.86 - .05 * (i % 2), -.03 + np.cos(a) * .125), .034, .006, HA, 'head', .012)
    if g('scarf2'): ring(m, 1.54, .095, .09, .04, d['scarf2'], 'neck', .012); m.cone((.06, 1.52, .09), (.09, 1.26, .16), .036, .028, d['scarf2'], 'chest', .01, wind=.15)
    if g('shawl'):
        for i in range(14):
            a = i / 14 * 6.283; x, z = np.sin(a), np.cos(a); m.cone((x * .09, 1.53, z * .08), (x * .25 * w, 1.33 - .05 * abs(z), z * .19 * w), .045, .034, d['shawl'] if i % 2 else TR if g('hood') else '#a8854a', 'chest', .016)
            m.cone((x * .25 * w, 1.33 - .05 * abs(z), z * .19 * w), (x * .262 * w, 1.27 - .05 * abs(z), z * .2 * w), .012, .005, '#d9c79a', 'chest', .004)
        m.ell((0, 1.47, .125), (.026, .026, .014), BZ, 'chest', .004, gloss=.9)
    def arm(sd, s):
        a, e, h = (.2 * s, 1.46, -.01), (.37 * s, 1.24, -.01), (.53 * s, 1.03, .03); k = w ** 1.5
        m.cone((.06 * s, 1.45, -.01), a, .08 * k, .085 * k, C, 'sh' + sd, .04); m.cone(a, e, .076 * k, .064 * k, C, 'ua' + sd, .03)
        if g('bare'): m.cone(e, h, .066 * k, .045 * k, SK, 'fa' + sd, .02); m.tube([e, (.385 * s, 1.22, -.01)], [.078 * k] * 2, C2, 'ua' + sd, .01); m.cone((.47 * s, 1.108, .016), (.505 * s, 1.064, .024), .06, .054, LE, 'fa' + sd, .008, gloss=.5)
        else: m.cone(e, h, .062 * k, .06 * k, C if not g('mail') else '#79827f', 'fa' + sd, .02, gloss=.2 if not g('mail') else .8); m.cone((.505 * s, 1.062, .024), (.52 * s, 1.043, .028), .07, .07, TR, 'fa' + sd, .008)
        hk = .92 if g('skirt') or ch else 1.08; m.ell((.55 * s, 1.0, .036), (.036 * hk, .043 * hk, .042 * hk), SK, 'ha' + sd, .012)
        for i in range(4): z = .066 - .0215 * i; l = (.94, 1.06, 1.0, .82)[i]; m.tube([(.566 * s, .975, z), (.588 * s, .975 - .036 * l, z + .002), (.578 * s, .975 - .062 * l, z + .004)], [.0135 * hk, .0128 * hk, .0105 * hk], SK, 'ha' + sd, .003)
        m.tube([(.542 * s, .995, .07), (.546 * s, .968, .094), (.556 * s, .943, .1)], [.0165 * hk, .0145 * hk, .011 * hk], SK, 'ha' + sd, .005)
        if g('towel') and s > 0: [m.cone((.36 * s, 1.2 - .0 * i, -.06 + .035 * i), (.44 * s, .86 - .03 * (i % 2), -.05 + .035 * i), .05, .042, '#e9e2d4' if i % 2 else '#cfc6b2', 'fa' + sd, .012) for i in range(4)]
        if g('mail'): m.ell((.21 * s, 1.5, -.01), (.115, .06, .11), IR, 'sh' + sd, .008, R=rot(0, 0, -.4 * s), gloss=.85)
    lr(arm)
    def leg(sd, s):
        h, k, a = (.1 * s, .96, 0), (.12 * s, .52, .02), (.13 * s, .1, -.02); m.cone(h, k, .095 * w, .068, LE if not g('skirt') else C2, 'th' + sd, .03); m.cone(k, a, .064, .052, LE, 'sn' + sd, .02); m.cone((.123 * s, .4, .01), (.13 * s, .12, -.015), .076, .066, '#5a3c26', 'sn' + sd, .012, gloss=.4); ring(m, .41, .076, .076, .018, FU, 'sn' + sd, x0=.123 * s, z0=.01); m.cone((.13 * s, .055, -.04), (.14 * s, .05, .13), .056, .05, '#5a3c26', 'ft' + sd, .03, gloss=.4)
    lr(leg)
    m.disp = lambda P: .003 * noise(P, 28) + .003 * noise(P * np.array([1, .25, 1], np.float32), 45); m.paint = lambda v, n, c, e, g, ao: (c * (.86 + .28 * fbm(v, 14)[:, None]), e, g); return m
# things they hold: grip at the origin, up along +y
def hammer(): m = Model(.01); m.cone((0, -.12, 0), (0, .36, 0), .019, .022, WD, None); m.box((0, .38, 0), (.055, .055, .1), IR, None, .01, r=.015, gloss=.85); m.box((0, .38, .1), (.045, .045, .012), '#9aa3a0', None, .004, r=.008, gloss=.95); return m
def pole(): m = Model(.012); m.tube([(0, -1.0, 0), (.01, .2, 0), (0, 1.35, 0)], [.021, .025, .019], WD, None); m.tube([(0, 1.3, 0), (.08, 1.42, 0), (.2, 1.4, 0), (.24, 1.32, 0)], [.018, .016, .013, .01], IR, None, .006, gloss=.8); lamp(m, 0.24, .98); return m
def lamp(m, x, y, z=0, s=1.0): m.cone((x, y + .33 * s, z), (x, y + .24 * s, z), .006, .006, '#2a2320', None, .002); m.cone((x, y + .02 * s, z), (x, y + .18 * s, z), .06 * s, .052 * s, '#ffc268', None, .004, em=1); m.cone((x, y + .2 * s, z), (x, y + .26 * s, z), .075 * s, .02 * s, IR, None, .006, gloss=.7); m.ell((x, y, z), (.07 * s, .022 * s, .07 * s), IR, None, .006, gloss=.7)
def ladle(): m = Model(.008); m.cone((0, -.1, 0), (0, .34, 0), .012, .013, WD, None); m.ell((0, .37, .03), (.045, .035, .045), IR, None, .008, gloss=.8); return m
def spear(): m = Model(.012); m.cone((0, -.95, 0), (0, 1.05, 0), .02, .018, WD, None); m.cone((0, 1.02, 0), (0, 1.1, 0), .032, .028, BZ, None, .006, gloss=.9); m.cone((0, 1.1, 0), (0, 1.38, 0), .034, .004, '#9aa3a0', None, .008, gloss=.95); m.box((0, .8, .14), (.004, .16, .13), '#7e2c26', None, .01, wind=.2); return m
def handlamp(): m = Model(.008); m.cone((0, 0, 0), (0, -.05, 0), .008, .008, IR, None, .003); lamp(m, 0, -.38, 0, 1.0); return m
def fish(): m = Model(.012); m.curve([(0, .06, 0), (.02, -.08, .01), (-.02, -.24, 0), (.02, -.42, .01), (0, -.52, 0)], [.02, .034, .034, .024, .006], '#6d7f84', None, .01, gloss=.95); m.ell((.012, .02, .03), (.007, .007, .007), '#f0e0a0', None, .002); return m
def loaf(): m = Model(.012); m.box((0, .02, .2), (.2, .012, .15), WD, None, .006, r=.01); [m.ell((-.1 + .1 * i, .065, .17 + .06 * (i % 2)), (.05, .042, .085), '#c98a45' if i % 2 else '#b5732f', None, .006) for i in range(3)]; return m
# a head, its hands and its eyes are built finer than the clothes, then all are joined into one
def build(kind):
    m = person(kind); fine = [q for q in m.p if q.bone in ('head', 'haL', 'haR')]; H = Model(m.k); H.bones = m.bones; H.p = fine; H.disp = lambda P: .0012 * noise(P, 38); H.paint = m.paint; H.soft = .004
    m.p = [q for q in m.p if q.bone not in ('head', 'haL', 'haR')]; big = kind in ('smith', 'nan', 'healer'); parts = [m.build(.0088, 4600 if big else 3500), H.build(.0046, 4400 if big else 2500), m.face.build(.0017, 1500 if big else 800)]; o = {}; n = 0; F = []
    for b in parts: F.append(np.asarray(b['f']) + n); n += len(b['v'])
    for k in parts[0]: o[k] = np.concatenate(F) if k == 'f' else np.concatenate([b[k] for b in parts])
    return o, m.bones
