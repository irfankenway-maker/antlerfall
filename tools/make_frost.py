from concurrent.futures import ProcessPoolExecutor
from sdf import pack; import beasts
SIZES = (('stoat', .0115, 5200), ('mother', .0175, 17000))
def one(a): n, step, tris = a; m = getattr(beasts, n)(); return n, m.build(step, tris), m.bones
if __name__ == '__main__':
    with ProcessPoolExecutor(2) as P: pack('src/assets/models/frost.bin', {n: (b, bones) for n, b, bones in P.map(one, SIZES)})
