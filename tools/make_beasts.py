import sys; from concurrent.futures import ProcessPoolExecutor
from sdf import pack; import beasts
SIZES = (('wolf', .0115, 5200), ('stag', .017, 5600), ('boar', .015, 4200), ('quill', .0115, 4600), ('bear', .0165, 7000), ('caller', .0125, 6500), ('king', .0165, 15000))
def one(a): n, step, tris = a; m = getattr(beasts, n)(); return n, m.build(step, tris), m.bones
if __name__ == '__main__':
    with ProcessPoolExecutor(3) as P: out = {n: (b, bones) for n, b, bones in P.map(one, SIZES)}
    pack('src/assets/models/beasts.bin', out)
