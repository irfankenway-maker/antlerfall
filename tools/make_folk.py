from concurrent.futures import ProcessPoolExecutor
from sdf import pack; import folk as f
L = [(k, k, .0088, 6200) for k in f.WHO] + [(k, getattr(f, k), .0055, 500) for k in ('hammer', 'pole', 'ladle', 'spear', 'handlamp', 'fish', 'loaf')]
def one(i):
    n, a, s, t = L[i]
    if isinstance(a, str): b, bones = f.build(a); return n, b, bones
    m = a(); return n, m.build(s, t), m.bones
if __name__ == '__main__':
    with ProcessPoolExecutor(4) as P: pack('src/assets/models/folk.bin', {n: (b, bones) for n, b, bones in P.map(one, range(len(L)))})
