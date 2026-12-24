from concurrent.futures import ProcessPoolExecutor
from sdf import pack; import ice as p
A = (.1, .25, .6, 1.2)
L = [('spire1', lambda: p.spire(1), .06, 2600), ('pine', p.pine, .05, 5600), ('spine', p.spine, .045, 5000), ('ribs', p.ribs, .045, 3200), ('sword', p.sword, .05, 5200), ('tuskgate', p.tuskgate, .05, 7500), ('icerock', p.icerock, .025, 1500), ('hand', p.hand, .038, 7000), ('helm', p.helm, .036, 7500), ('ship', p.ship, .042, 9500), ('cairn', p.cairn, .028, 6500), ('beacon', p.beacon, .03, 6000), ('shield', p.shield, .036, 7500)]
def one(i): n, f, s, t = L[i]; return n, f().build(s, t, ground=True, ao=A)
if __name__ == '__main__':
    with ProcessPoolExecutor(4) as P: o = {n: (b, []) for n, b in P.map(one, range(len(L)))}
    pack('src/assets/models/ice.bin', o)
