from concurrent.futures import ProcessPoolExecutor
from sdf import pack; import friend as h
L = [('maud', h.maud, (), .0082, 12500), ('haft', h.haft, (), .006, 900), ('link', h.link, (), .0045, 260)] + [(f'head{t}', h.head, (t,), .0052, (7000, 7000, 7400, 7800)[t]) for t in range(4)] + [(f'mantle{t}', h.mantle, (t,), .0068, (4600, 4800, 5600, 6200)[t]) for t in range(4)] + [(f'bell{t}', h.bell, (t,), .008, (3600, 3600, 4200, 4200)[t]) for t in range(4)]
def one(i): n, f, a, s, t = L[i]; m = f(*a); return n, m.build(s, t), m.bones
if __name__ == '__main__':
    with ProcessPoolExecutor(4) as P: pack('src/assets/models/friend.bin', {n: (b, bones) for n, b, bones in P.map(one, range(len(L)))})
