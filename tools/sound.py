"""Every sound and both music layers, made from maths. Writes src/assets/audio/*.ogg and a small index."""
import numpy as np, json, subprocess, sys, wave
from scipy.signal import butter, sosfilt, fftconvolve
SR = 44100; R = np.random.default_rng(5); T = lambda d: np.arange(int(d * SR)) / SR
def bp(x, lo, hi, o=2): return sosfilt(butter(o, [lo, min(hi, SR * .47)], 'band', fs=SR, output='sos'), x)
def lp(x, f, o=2): return sosfilt(butter(o, f, 'low', fs=SR, output='sos'), x)
def hp(x, f, o=2): return sosfilt(butter(o, f, 'high', fs=SR, output='sos'), x)
nz = lambda d: R.standard_normal(int(d * SR)); env = lambda t, a, d: np.minimum(t / a, 1) * np.exp(-np.maximum(t - a, 0) / d)
def sweep(t, f0, f1, k): return np.sin(2 * np.pi * np.cumsum(f1 + (f0 - f1) * np.exp(-t / k)) / SR)
def movebp(x, f): # band-pass that slides
    y = np.zeros_like(x); lo = bd = 0.
    q = .5; g = 2 * np.sin(np.pi * np.minimum(f, 9000) / SR)
    for i in range(len(x)): lo += g[i] * bd; h = x[i] - lo - q * bd; bd += g[i] * h; y[i] = bd
    return y
def voice(d, f, forms, rough=.5, breath=.25, seed=0): # animal throat: buzzing source through mouth shapes
    t = T(d); r = np.random.default_rng(seed); jit = lp(r.standard_normal(len(t)), 40) * 6; ph = np.cumsum(f(t) * (1 + .05 * jit)) / SR; s = 2 * (ph % 1) - 1; sub = 2 * ((ph * .5) % 1) - 1; am = 1 - rough * (.5 + .5 * np.sin(2 * np.pi * np.cumsum(24 + 9 * jit) / SR)); s = (s * .7 + sub * .5 * rough) * am + breath * r.standard_normal(len(t))
    return sum(bp(s, c * .78, c * 1.25) * g for c, g in forms)
def pad(x, d): y = np.zeros(int(d * SR)); y[:min(len(x), len(y))] = x[:len(y)]; return y
def mix(*a): n = max(len(x) for x in a); return sum(np.pad(x, (0, n - len(x))) for x in a)
def at(x, s): return np.concatenate([np.zeros(int(s * SR)), x])
def verb(x, d=1.2, w=.25, tone=3500): ir = lp(nz(d) * np.exp(-T(d) * 5 / d), tone); ir /= np.sqrt((ir ** 2).sum()); return mix(x, fftconvolve(x, ir) * w)
sat = lambda x, k=2: np.tanh(x * k) / np.tanh(k)
def whoosh(d, f0, f1, pk=.45, v=1): t = T(d); f = f0 + (f1 - f0) * np.sin(np.pi * np.clip(t / d, 0, 1) ** .8); return movebp(nz(d), f) * np.exp(-((t / d - pk) / .2) ** 2) * v
def metal(d, fs, dec): t = T(d); return sum(np.sin(2 * np.pi * f * t + i) * np.exp(-t / (dec / (1 + i * .35))) / (1 + i * .5) for i, f in enumerate(fs))
def thump(d, f0, f1, k=.03, dec=.12): t = T(d); return sweep(t, f0, f1, k) * np.exp(-t / dec)
def flesh(d=.22, v=1): t = T(d); return (bp(nz(d), 350, 2600) * env(t, .001, .035) * 1.3 + bp(nz(d), 1800, 7000) * env(t, .001, .014) * .8 + thump(d, 190, 70, .02, .06) * .9) * v
def water(d, v=1): t = T(d); x = bp(nz(d), 500, 5200) * env(t, .012, d * .25) * .7; r = np.random.default_rng(int(d * 1e4)); 
def water(d, v=1, seed=1):
    t = T(d); r = np.random.default_rng(seed); x = bp(nz(d), 500, 5200) * env(t, .012, d * .25) * .7
    for i in range(int(16 * d * 2)): s = r.uniform(.02, d * .7); f = r.uniform(500, 1800); u = T(.05); x = mix(x, at(np.sin(2 * np.pi * (f * u + f * 5 * u * u)) * np.exp(-u / .014) * r.uniform(.1, .35), s))
    return x[:len(t)] * v
S = {}
for i in range(3): S[f'swing{i}'] = whoosh(.26 + .02 * i, 700 + 150 * i, 3600 + 500 * i, .42) + .05 * pad(metal(.3, [2900 + 170 * i, 4300, 6100], .1), .26 + .02 * i)[:int((.26 + .02 * i) * SR)]
S['heavy'] = whoosh(.42, 350, 2600, .55, 1.3)
for i in range(4): S[f'hit{i}'] = mix(flesh(.24), .16 * metal(.2, [1900 + i * 210, 3170 + i * 160, 5230], .05), .5 * at(bp(nz(.12), 500, 1800) * np.exp(-T(.12) / .04), .03))
S['crunch0'] = mix(flesh(.4, 1.3), thump(.4, 150, 45, .05, .16) * 1.2, *[at(bp(nz(.05), 900, 5000) * np.exp(-T(.05) / .009) * .9, s) for s in (.0, .035, .06, .1)])
S['slam'] = sat(mix(thump(.8, 130, 38, .07, .28) * 1.5, bp(nz(.6), 200, 1800) * np.exp(-T(.6) / .12), water(.7, .8)), 1.6)
S['step'] = mix(whoosh(.4, 500, 4200, .3, 1.2), .3 * whoosh(.5, 180, 700, .3), at(.18 * metal(.35, [1244, 1865, 2489], .12), .03))
S['spin'] = sum(np.pad(at(whoosh(.3, 500 + 60 * i, 3000 + 300 * i, .5, .9), .15 * i), (0, 0))[:int(.95 * SR)] if False else pad(at(whoosh(.3, 500 + 60 * i, 3000 + 300 * i, .5, .9), .15 * i), 1.05) for i in range(5))
t = T(.45); S['cast'] = whoosh(.45, 200, 1400, .8, 1.) + .12 * np.sin(2 * np.pi * np.cumsum(180 + 420 * t) / SR) * t / .45
def creak(d, f, seed): t = T(d); r = np.random.default_rng(seed); g = np.zeros(len(t)); p = 0
def creak(d, f, seed):
    r = np.random.default_rng(seed); g = np.zeros(int(d * SR)); s = 0.
    while s < d - .01: g[int(s * SR)] = r.uniform(.4, 1); s += r.uniform(.7, 1.4) / (f * (1 + 1.2 * np.sin(s / d * 3.1)))
    return bp(g, 350, 1100) * 7 + bp(g, 1400, 3200) * 5
S['roots'] = sat(mix(thump(1, 110, 40, .1, .3) * 1.1, creak(1., 55, 1), .8 * creak(.9, 85, 2), *[at(bp(nz(.09), 700, 4200) * np.exp(-T(.09) / .015) * .8, s) for s in np.linspace(0, .22, 9)]), 1.4)
t = T(.36); S['draw'] = hp(whoosh(.36, 2500, 500, .85, .9), 200) + .15 * np.sin(2 * np.pi * np.cumsum(300 + 900 * (t / .36) ** 2) / SR) * (t / .36) ** 2
t = T(2.2); S['bloom'] = sat(verb(mix(thump(2.2, 170, 32, .12, .55) * 1.7, bp(nz(1.2), 250, 5200) * np.exp(-T(1.2) / .13) * 1.1, *[at(bp(nz(.08), 900, 6500) * np.exp(-T(.08) / .012), s) for s in np.cumsum(R.uniform(.012, .045, 16))], .22 * metal(2, [392, 587, 784, 1175, 1568], .7), creak(.6, 90, 4) * .7), 1.4, .3), 1.7)
S['fizzle'] = whoosh(.3, 900, 300, .2, .5)
for i in range(3): S[f'pop{i}'] = mix(thump(.3, 210 - 20 * i, 60, .03, .08), bp(nz(.2), 700 + 200 * i, 5000) * np.exp(-T(.2) / .03), .12 * metal(.3, [784 * 1.12 ** i, 1175 * 1.12 ** i], .1))
W = [(520, 1.), (1250, .8), (2600, .5)]; e = lambda d, a=.03, k=.5: (lambda t: np.minimum(t / a, 1) * np.clip((d - t) / (d * k), 0, 1))(T(d))
for i in range(3): S[f'snarl{i}'] = sat(voice(.42, lambda t, i=i: 125 + 20 * i + 70 * np.sin(t / .42 * 3.1), W, .75, .4, i) * e(.42) * 3, 1.5); S[f'yelp{i}'] = sat(voice(.34, lambda t, i=i: 620 + 90 * i - 900 * t, [(900, 1), (1900, .8), (3300, .3)], .25, .2, 10 + i) * e(.34, .012, .7) * 3, 1.3)
for i in range(2): S[f'growl{i}'] = sat(voice(.6, lambda t, i=i: 72 + 9 * i + 20 * np.sin(t * 6), [(330, 1), (760, .9), (1700, .5)], .85, .35, 20 + i) * e(.6) * 3.4, 1.7); S[f'groan{i}'] = sat(voice(.8, lambda t, i=i: 150 - 12 * i - 90 * t, [(380, 1), (900, .9), (1900, .45)], .6, .3, 30 + i) * e(.8, .02, .8) * 3, 1.4)
S['snort'] = mix(bp(nz(.32), 500, 2400) * env(T(.32), .03, .07) * 1.3, at(bp(nz(.3), 400, 2000) * env(T(.3), .03, .08), .26), .5 * voice(.6, lambda t: 80 + 0 * t, [(300, 1), (800, .6)], .8, .3, 41) * e(.6))
S['charge'] = mix(sat(voice(.9, lambda t: 210 + 160 * np.sin(t / .9 * 3.1), [(560, 1), (1350, .9), (2500, .4)], .45, .3, 42) * e(.9) * 2.4, 1.3), *[at(thump(.2, 120, 50, .03, .06) * .9 + pad(bp(nz(.1), 400, 2500) * np.exp(-T(.1) / .02), .2) * .6, s) for s in np.arange(0, .8, .115)])
S['roar'] = verb(sat(mix(voice(2.1, lambda t: 88 + 70 * np.sin(t / 2.1 * 3.1), [(300, 1), (720, 1), (1500, .8), (2700, .4)], .7, .5, 43) * e(2.1, .12) * 3, voice(2.1, lambda t: 175 + 130 * np.sin(t / 2.1 * 3.1), [(620, .7), (1900, .5)], .5, .3, 44) * e(2.1, .2) * 1.6), 2), 2, .4)
S['rot'] = sat(mix(thump(.8, 140, 42, .06, .2) * 1.3, bp(nz(.5), 300, 2600) * np.exp(-T(.5) / .08), water(.8, 1.1, 5), lp(voice(.5, lambda t: 50 + 60 * t, [(400, 1), (900, .8)], .9, .4, 45), 2500) * e(.5) * 1.2), 1.5)
S['thud0'] = mix(thump(.3, 120, 48, .03, .08), bp(nz(.2), 250, 1400) * np.exp(-T(.2) / .03) * .7); S['splash0'] = water(.55, 1., 2); S['splash1'] = water(.65, 1., 3); S['wade0'] = water(.24, .7, 4); S['wade1'] = water(.26, .7, 6)
for i in range(3): S[f'foot{i}'] = mix(bp(nz(.12), 300 + 80 * i, 2200) * np.exp(-T(.12) / .018), thump(.12, 110, 60, .02, .03) * .5)
S['ouch'] = mix(flesh(.3, 1.1), sat(voice(.3, lambda t: 150 - 110 * t, [(620, 1), (1150, .8), (2500, .3)], .3, .35, 50) * e(.3, .01, .7) * 2.2, 1.3)); S['fall'] = verb(mix(thump(1.5, 90, 34, .1, .5), at(flesh(.4, .8), .1), .2 * metal(1.5, [110, 164.8, 220, 261.6], .8)), 2, .5)
def bell(f, d=1.4, k=.5): return metal(d, [f, f * 2.01, f * 2.99, f * 4.2], k)
S['heal'] = mix(.5 * bell(587), at(.5 * bell(880), .07)); S['rare'] = verb(mix(*[at(.5 * bell(f, 2.2, .8), i * .11) for i, f in enumerate((293.7, 440, 587.3, 698.5, 880))], .4 * at(bp(nz(1.6), 3000, 9000) * env(T(1.6), .5, .4) * .3, 0)), 2, .5); S['take'] = verb(mix(thump(1, 150, 45, .08, .3), .5 * bell(440, 1.6, .7), .5 * bell(659, 1.6, .7)), 1.5, .4)
S['win'] = verb(mix(*[at(.45 * bell(f, 3, 1.2), i * .16) for i, f in enumerate((220, 293.7, 349.2, 440, 587.3, 880))], thump(1.5, 100, 36, .1, .5)), 2.5, .5); S['click'] = mix(bp(nz(.05), 900, 3500) * np.exp(-T(.05) / .006), .3 * thump(.06, 400, 200, .01, .015))
def horn(d, f): t = T(d); vib = 1 + .006 * np.sin(2 * np.pi * 4.6 * t) * np.clip(t - .4, 0, 1); g = np.minimum(t / .14, 1) * np.clip((d - t) / .5, 0, 1); ph = 2 * np.pi * np.cumsum(f * vib * (1 - .05 * np.exp(-t / .06))) / SR; return sum(np.sin(ph * k) / k ** .8 * np.exp(-(k - 1) * (.55 - .32 * g)) for k in range(1, 14)) * g
# 0.2.0: heavier blows, and the sounds of finding things
crack = lambda d, lo, hi, k: bp(nz(d), lo, hi) * np.exp(-T(d) / k)
for i in range(4): S[f'hit{i}'] = sat(mix(flesh(.26, 1.15), thump(.3, 230 - 12 * i, 48, .022, .1) * 1.5, crack(.05, 1400 + 200 * i, 7500, .006) * 1.5, .7 * at(crack(.14, 420, 1700, .04), .02), .12 * metal(.2, [1900 + i * 210, 3170 + i * 160], .04)), 2.2)
for i in range(2): S[f'crunch{i}'] = sat(mix(flesh(.45, 1.4), thump(.6, 180, 36, .045, .24) * 2.1, *[at(crack(.06, 800, 5600, .01) * r, s) for s, r in ((0, 1.3), (.028, .8), (.05 + .01 * i, 1.1), (.09, .7), (.14, .5))], .6 * at(water(.35, .6, 11 + i), .05)), 2.4)
S['slam'] = sat(mix(thump(1.0, 150, 30, .07, .36) * 2.2, crack(.6, 160, 2000, .11) * 1.2, crack(.08, 900, 6000, .01), water(.8, .9)), 2.2)
for i in range(3): S[f'gore{i}'] = sat(mix(water(.4, .9, 20 + i), bp(nz(.35), 260, 1500) * env(T(.35), .006, .07) * 1.5, *[at(crack(.05, 700, 3800, .009) * .9, s) for s in (.01, .045 + .012 * i, .1)], thump(.3, 130, 50, .03, .09)), 1.8)
for i in range(2): S[f'crit{i}'] = sat(mix(thump(.5, 260, 40, .03, .17) * 1.8, crack(.05, 2200, 9500, .007) * 2, .35 * metal(.5, [1480 + 160 * i, 2217, 3951], .12), flesh(.3, 1.2)), 2.4)
S['level'] = verb(mix(thump(1.6, 110, 34, .1, .5) * 1.2, .35 * horn(1.5, 146.8), .28 * at(horn(1.5, 220), .1), *[at(.4 * bell(f, 2.4, .9), .12 + i * .09) for i, f in enumerate((293.7, 440, 587.3, 740, 880, 1174.7))]), 2.4, .5)
S['pick'] = mix(.35 * bell(660, .5, .14), at(.3 * bell(990, .5, .16), .05), crack(.05, 1200, 4500, .012) * .5); S['drop'] = mix(.4 * metal(.5, [1310, 2093, 3322, 4710], .1), at(.25 * metal(.4, [1580, 2600, 3900], .08), .09), thump(.2, 170, 80, .02, .05) * .7)
S['glint'] = verb(mix(thump(1.8, 90, 30, .12, .6) * 1.2, *[at(.42 * bell(f, 2.6, 1.0), i * .07) for i, f in enumerate((220, 329.6, 440, 554.4, 659.3, 1108.7))], .3 * at(whoosh(1.0, 800, 6000, .3, .8), 0)), 2.6, .6)
S['drink'] = mix(*[at(np.sin(2 * np.pi * np.cumsum(260 + 60 * j + 900 * T(.09)) / SR) * np.hanning(len(T(.09))) * .8, .02 + j * .13) for j in range(3)], .35 * at(bell(523, 1, .4), .4), .5 * water(.5, .5, 31))
S['chest'] = sat(verb(mix(creak(.7, 38, 8) * 1.1, at(thump(.5, 120, 45, .04, .16) * 1.6, .6), at(crack(.1, 500, 3000, .02), .6), *[at(.3 * bell(f, 1.6, .5), .66 + i * .06) for i, f in enumerate((392, 587.3, 784, 1174.7))]), 1.6, .35), 1.3)
S['horn'] = verb(mix(.5 * horn(2.0, 110), .4 * horn(2.0, 164.8), .3 * at(horn(1.6, 220), .35)), 2.6, .55)
# 0.3.0: weather and the King
S['thunder'] = verb(sat(mix(lp(nz(3.2), 130) * env(T(3.2), .05, .9) * 9, bp(nz(2.4), 200, 1600) * env(T(2.4), .01, .16) * .9, *[at(lp(nz(.7), 200) * env(T(.7), .03, .16) * 6, s) for s in (.3, .75, 1.2)]), 1.4), 2.6, .5)
S['toll'] = verb(mix(.6 * metal(3.6, [98, 196.8, 235, 293, 392, 523], 1.7), .12 * metal(1.4, [1174, 1568, 2350], .3), thump(.5, 140, 60, .03, .1)), 3, .5)
S['quill'] = mix(whoosh(.22, 1200, 5200, .3, .9), *[at(crack(.03, 1600, 7000, .005) * .7, i * .03) for i in range(3)])
S['wave'] = mix(movebp(nz(2.4), 300 + 1500 * np.sin(np.pi * T(2.4) / 2.4) ** 2) * np.sin(np.pi * T(2.4) / 2.4) ** 1.5 * 1.2, lp(nz(2.4), 220) * np.sin(np.pi * T(2.4) / 2.4) ** 2 * 4, water(1.6, .6, 40))
S['grow'] = mix(creak(.5, 120, 9) * .8, .4 * at(bell(523, .9, .3), .12), .3 * at(bell(784, .9, .3), .2)); S['wither'] = mix(creak(.4, 70, 12) * .7, thump(.2, 200, 90, .03, .05) * .5)
S['clink0'] = mix(.8 * metal(.7, [1720, 2790, 4480, 6100], .16), crack(.03, 2500, 9000, .004) * 1.2, thump(.12, 300, 120, .01, .03)); S['clink1'] = mix(.8 * metal(.7, [1830, 2960, 4720, 6400], .14), crack(.03, 2500, 9000, .004) * 1.2, thump(.12, 300, 120, .01, .03))
S['amber'] = mix(.3 * bell(1174.7, .7, .2), at(.3 * bell(1568, .7, .2), .06), at(.25 * bell(2093, .7, .2), .12))
S['lamp0'] = verb(mix(whoosh(.35, 700, 2400, .2, .7) * .5, .3 * bell(659.3, 1.5, .6)), 1.4, .4); S['lamp1'] = verb(mix(whoosh(.35, 700, 2400, .2, .7) * .5, .3 * bell(784, 1.5, .6)), 1.4, .4); S['lamp2'] = verb(mix(whoosh(.35, 700, 2400, .2, .7) * .5, .3 * bell(987.8, 1.5, .6)), 1.4, .4)
# 0.6.0: the Caller, the stair and the old stones
def hum(d, f, dv=.012): t = T(d); ph = 2 * np.pi * np.cumsum(f * (1 + dv * np.sin(2 * np.pi * 5.1 * t) * np.clip(t - .3, 0, 1))) / SR; g = np.sin(np.pi * np.clip(t / d, 0, 1)) ** .6; return g * sum(np.sin(ph * k) * a for k, a in ((1, 1), (2, .5), (3, .34), (4, .1), (5, .12)))
S['song'] = verb(mix(.5 * hum(1.5, 440), at(.5 * hum(1.7, 523.3), 1.0), at(.45 * hum(1.4, 392), 2.1), .3 * hum(3.2, 220), .12 * bp(nz(3.2), 1200, 4200) * np.sin(np.pi * T(3.2) / 3.2)), 2.4, .6)
S['door'] = verb(sat(mix(creak(1.6, 26, 14) * .9, lp(nz(1.9), 260) * env(T(1.9), .3, .7) * 4, bp(nz(1.8), 300, 1500) * env(T(1.8), .4, .6) * .7, at(thump(1.1, 110, 30, .07, .4) * 2, 1.35), at(crack(.2, 300, 2200, .04) * 1.2, 1.35)), 1.5), 2.6, .55)
S['bless'] = verb(mix(thump(1.4, 90, 34, .1, .5), *[at(.4 * bell(f, 2.4, .9), i * .06) for i, f in enumerate((293.7, 440, 659.3, 880))], .35 * hum(1.6, 293.7), .3 * whoosh(.9, 500, 3800, .3, .8)), 2.4, .55)
def loud(x): # how loud on a phone speaker: nothing under 450 Hz counts
    y = hp(x, 450, 4); w = int(.05 * SR); e = np.sqrt(np.convolve(y ** 2, np.ones(w) / w, 'same').max()); return 20 * np.log10(e + 1e-9)
S['gale'] = mix(movebp(nz(3.0), 420 + 900 * np.sin(np.pi * T(3.0) / 3.0) ** 2 + 260 * np.sin(2 * np.pi * 2.3 * T(3.0) + 2 * np.sin(5 * T(3.0)))) * np.sin(np.pi * T(3.0) / 3.0) ** .6 * 1.3, lp(nz(3.0), 160) * np.sin(np.pi * T(3.0) / 3.0) * 4, .35 * voice(3.0, lambda t: 74 + 16 * np.sin(np.pi * t / 3), ((260, 1), (520, .6), (1100, .25)), .5, .6, 9) * np.sin(np.pi * T(3.0) / 3.0))
for i in (1, 2): S[f'ice{i}'] = verb(mix(bp(nz(.7), 1800, 9000) * np.exp(-T(.7) / .03) * 1.5, *[at((bp(nz(.12), 2200, 8000) * np.exp(-T(.12) / .012) + .5 * np.sin(2 * np.pi * R.uniform(1500, 4200) * T(.12)) * np.exp(-T(.12) / .02)) * R.uniform(.3, 1), R.uniform(.02, .4)) for _ in range(12)], .8 * sweep(T(.8), 900, 130, .09) * np.exp(-T(.8) / .16), thump(.5, 160, 50, .04, .1)), .9, .22)
TG = dict(gale=-15, ice=-17, song=-19, door=-17, bless=-17, clink=-24, amber=-25, lamp=-23, thunder=-15, toll=-17, quill=-21, wave=-15, grow=-20, wither=-23, gore=-17, crit=-13, level=-15, pick=-24, drop=-22, glint=-14, drink=-20, chest=-17, foot=-30, wade=-28, splash=-23, thud=-25, swing=-22, click=-24, fizzle=-26, heal=-20, bloom=-12, slam=-13, crunch=-11.5, roar=-13, hit=-18, horn=-18, win=-17, rare=-18, take=-17, roots=-15, rot=-15)
spr = []; idx = {}; pos = 0
for n, x in S.items():
    x = np.asarray(x, float); f = int(.004 * SR); x[-f * 3:] *= np.linspace(1, 0, f * 3); x = hp(x, 28); b = n.rstrip('0123456789'); g = 10 ** ((TG.get(b, -19) - loud(x)) / 20); x = x * g; pk = np.abs(x).max(); x = np.tanh(x * 1.0) if pk > .9 else x
    idx.setdefault(b, []).append([round(pos / SR, 4), round(len(x) / SR, 4)]); spr.append(x); spr.append(np.zeros(int(.06 * SR))); pos += len(x) + int(.06 * SR)
def save(n, x, q='4'):
    x = np.atleast_2d(np.clip(x, -1, 1)); x = x if x.shape[0] < 3 else x.T; d = (x.T * 32767).astype('<i2').tobytes(); subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 's16le', '-ar', str(SR), '-ac', str(x.shape[0]), '-i', '-', '-c:a', 'libvorbis', '-q:a', q, f'src/assets/audio/{n}.ogg'], input=d, check=True)
if 'sfx' in sys.argv or len(sys.argv) == 1: save('fx', np.concatenate(spr)); json.dump(idx, open('src/sprite.json', 'w')); print('sounds', len(S), round(pos / SR, 1), 's')
if 'music' in sys.argv or len(sys.argv) == 1:
    BPM = 96; b = 60 / BPM; bars = 16; L = bars * 4 * b; N = int(L * SR); tail = int(4 * SR)
    def put(buf, x, s, g=1, pan=0): i = int(s * SR); n = min(len(x), buf.shape[1] - i); buf[0, i:i + n] += x[:n] * g * np.sqrt(.5 - pan / 2) * 1.41; buf[1, i:i + n] += x[:n] * g * np.sqrt(.5 + pan / 2) * 1.41
    def wrap(buf): out = buf[:, :N].copy(); out[:, :tail] += buf[:, N:N + tail]; return out
    def drum(f, d=1.1, h=1): t = T(d); return sat((sweep(t, f * 2.3, f, .035) * np.exp(-t / (.32 * h)) + .4 * sweep(t, f * 3.9, f * 1.6, .03) * np.exp(-t / .12) + bp(nz(d), 300, 2800) * np.exp(-t / .02) * .8), 1.5)
    def bow(f, d, br=1.0, seed=0): # low strings, several players slightly apart
        t = T(d); r = np.random.default_rng(seed); y = 0; g = np.minimum(t / min(.5, d * .3), 1) * np.clip((d - t) / min(.7, d * .4), 0, 1)
        for i in range(5): ph = np.cumsum(f * (1 + r.uniform(-.004, .004) + .003 * np.sin(2 * np.pi * r.uniform(4.4, 5.8) * t + r.uniform(0, 6)))) / SR + r.uniform(); y = y + (2 * (ph % 1) - 1)
        return lp(y, 900 * br + 500, 2) * g / 5 + .05 * bp(nz(d), 1500, 4000) * g
    n2 = lambda m: 440 * 2 ** ((m - 69) / 12); prog = [38, 38, 34, 36, 38, 38, 41, 33, 38, 38, 34, 36, 31, 34, 33, 33]
    calm = np.zeros((2, N + tail)); war = np.zeros((2, N + tail)); mel = [(0, 62, 3), (3, 65, 1), (4, 64, 4), (8, 62, 3), (11, 58, 1), (12, 60, 4), (16, 69, 3), (19, 67, 1), (20, 65, 4), (24, 65, 2), (26, 64, 2), (28, 61, 4), (32, 62, 3), (35, 65, 1), (36, 69, 4), (40, 70, 3), (43, 69, 1), (44, 67, 4), (48, 67, 2), (50, 65, 2), (52, 62, 4), (56, 64, 4), (60, 61, 4)]
    for i, m in enumerate(prog):
        s = i * 4 * b; put(calm, bow(n2(m), 4.3 * b, .6, i), s, .30, -.25); put(calm, bow(n2(m + 12), 4.3 * b, .8, 50 + i), s, .16, .3); put(calm, bow(n2(m + 19), 4.3 * b, .8, 90 + i), s, .10, .1)
        if i % 2 == 0: put(calm, drum(52, 1.6, 1.5), s, .40)
    for s, m, d in mel: put(calm, bow(n2(m), d * b * 1.05, 1.3, m), s * b, .11, .15); put(war, bow(n2(m), d * b * 1.03, 2.6, m + 7), s * b, .20, .25); put(war, horn(d * b * 1.02 + .1, n2(m - 12)), s * b, .085, -.3)
    pat = [1, 0, 0, .5, 0, .6, .9, 0, 1, 0, .5, .5, 0, .7, .6, .8]
    for i, m in enumerate(prog):
        for q in range(16):
            s = i * 4 * b + q * b / 4; put(war, bow(n2(m + (12 if q % 4 == 2 else 0)), b / 4 * 1.15, 1.8, q), s, .30 * (1 if q % 4 == 0 else .72), -.15)
            if pat[q]: put(war, drum(58 if q % 8 == 0 else 78, .9), s + R.uniform(0, .006), .55 * pat[q], -.1 if q % 2 else .1)
            if q % 2 == 0 or i % 4 == 3: put(war, bp(nz(.09), 2500, 9000) * np.exp(-T(.09) / .018), s, .10 * (1.5 if q % 4 == 0 else .8), .45)
            if q in (4, 12): put(war, sat(drum(130, .5, .5) + pad(bp(nz(.2), 900, 6000) * np.exp(-T(.2) / .035), .5) * .9, 1.4), s, .38, .2)
        if i % 4 == 3:
            for q in range(6): put(war, drum(95 - 7 * q, .7), i * 4 * b + (3 + q / 6) * b, .35 + .05 * q, (q - 3) * .15)
    for n, m in (('calm', calm), ('war', war)): m = wrap(np.stack([verb(c, 2.4, .32, 4200)[:N + tail] for c in m])); m = np.tanh(m / np.abs(m).max() * 1.5) * .8; save(n, m, '3'); print(n, round(L, 1), 's rms', round(20 * np.log10(np.sqrt((m ** 2).mean())), 1), 'phone', round(loud(m[0]), 1))
    d = 24; t = T(d + 2); r = lambda: lp(nz(d + 2), 1); amb = np.stack([bp(nz(d + 2), 180, 700) * (.5 + 9 * np.abs(r())) * .10 + bp(nz(d + 2), 900, 3500) * (.4 + 8 * np.abs(r())) * .035 for _ in range(2)])
    for i in range(26): # frogs, drips and crickets far away
        s = R.uniform(0, d - .5); p = R.uniform(.2, .8); k = i % 3; x = (sum(at(np.sin(2 * np.pi * 480 * T(.05)) * np.hanning(int(.05 * SR) if len(T(.05)) == int(.05 * SR) else len(T(.05))) * .1, j * .075) if False else pad(at(np.sin(2 * np.pi * (430 + 25 * i % 90) * T(.05)) * np.hanning(len(T(.05))) * .09, j * .075), .5) for j in range(5)) if k == 0 else pad(np.sin(2 * np.pi * (1100 * T(.06) + 9000 * T(.06) ** 2)) * np.exp(-T(.06) / .015) * .12, .5) if k == 1 else pad(np.sin(2 * np.pi * 4300 * T(.4)) * (np.sin(2 * np.pi * 28 * T(.4)) > 0) * np.hanning(len(T(.4))) * .022, .5)); put(amb, x, s, 1, p * 2 - 1)
    n = int(d * SR); f = int(2 * SR); o = amb[:, :n].copy(); w = np.linspace(0, 1, f); o[:, :f] = o[:, :f] * w + amb[:, n:n + f] * (1 - w); save('wood', o * .9, '2')
if 'wind' in sys.argv or len(sys.argv) == 1: # the frozen sea: long gusts, and the ice settling far away
    d = 26; N2 = int(d * SR); f = int(2 * SR); t = T(d + 2); slow = lambda k: .5 + .5 * np.sin(2 * np.pi * k * t / (d + 2) + R.uniform(0, 6)); o = []
    for c in range(2): g = slow(3) * .6 + slow(5) * .4; o.append(bp(nz(d + 2), 140, 520) * (.25 + g) * .5 + movebp(nz(d + 2), 520 + 520 * slow(4) + 120 * slow(11)) * g ** 2 * .28)
    o = np.stack(o)
    for i in range(7): s = R.uniform(0, d - 3); x = verb(sweep(T(1.2), R.uniform(500, 900), 70, .12) * np.exp(-T(1.2) / .3), 2.4, .8, 1800) * .10; k = int(s * SR); n = min(len(x), o.shape[1] - k); o[i % 2, k:k + n] += x[:n]; o[1 - i % 2, k:k + n] += x[:n] * .5
    q = o[:, :N2].copy(); w = np.linspace(0, 1, f); q[:, :f] = q[:, :f] * w + o[:, N2:N2 + f] * (1 - w); save('wind', q / np.abs(q).max() * .5, '2'); print('wind', d, 's')
