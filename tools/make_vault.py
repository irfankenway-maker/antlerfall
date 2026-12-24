from concurrent.futures import ProcessPoolExecutor
from sdf import pack; import vault as p
A = (.08, .2, .5, 1.0)
L = [('pillar', p.pillar, .045, 3000), ('snapped', lambda: p.pillar(5, 2.4, True), .035, 2000), ('bay', p.bay, .045, 5200), ('kerb', p.kerb, .035, 900), ('tomb', p.tomb, .026, 3200), ('brazier', p.brazier, .018, 2600), ('way', p.way, .042, 9000), ('shrine', p.shrine, .026, 5000)]
def one(i): n, f, s, t = L[i]; return n, f().build(s, t, ground=n != 'way', ao=A)
if __name__ == '__main__':
    with ProcessPoolExecutor(4) as P: o = {n: (b, []) for n, b in P.map(one, range(len(L)))}
    pack('src/assets/models/vault.bin', o)
