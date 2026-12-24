from concurrent.futures import ProcessPoolExecutor
from sdf import pack; import friend as h
L = [('maud', h.maud, .0092, 13500), ('haft', h.haft, .006, 900), ('link', h.link, .0045, 260), ('bell', h.bell, .008, 3600)]
def one(i): n, f, s, t = L[i]; m = f(); return n, m.build(s, t), m.bones
if __name__ == '__main__':
    with ProcessPoolExecutor(4) as P: pack('src/assets/models/friend.bin', {n: (b, bones) for n, b, bones in P.map(one, range(len(L)))})
