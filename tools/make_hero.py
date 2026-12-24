from concurrent.futures import ProcessPoolExecutor
from sdf import pack; import hero as h
L = [('hero', h.hero, (), .0078, 11500)] + [(f'hood{t}', h.hood, (t,), .0062, (2200, 2800, 3600, 4600)[t]) for t in range(4)] + [(f'coat{t}', h.coat, (t,), .0072, (3000, 3600, 5000, 5600)[t]) for t in range(4)] + [(f'blade{t}', h.blade, (t,), .0042, (1100, 1500, 2000, 2600)[t]) for t in range(4)]
def one(i): n, f, a, s, t = L[i]; m = f(*a); return n, m.build(s, t), m.bones
if __name__ == '__main__':
    with ProcessPoolExecutor(4) as P: pack('src/assets/models/hero.bin', {n: (b, bones) for n, b, bones in P.map(one, range(len(L)))})
