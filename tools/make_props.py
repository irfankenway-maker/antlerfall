from concurrent.futures import ProcessPoolExecutor
from sdf import pack; import props as p
A = (.1, .25, .6, 1.2)
L = [('tree1', lambda: p.tree(1), .09, 6500), ('tree2', lambda: p.tree(9, 12, 1.25), .1, 6500), ('rootarch', p.rootarch, .05, 4500), ('wall', p.wall, .05, 5000), ('gate', p.gate, .055, 7000), ('tower', p.tower, .075, 8000), ('boat', p.boat, .026, 3600), ('post', p.post, .02, 2200), ('rock1', lambda: p.rock(3), .035, 1500), ('rock2', lambda: p.rock(12), .035, 1500), ('stump', p.stump, .026, 3600),
     ('bell', p.bell, .04, 6500), ('lanterntree', p.lanterntree, .036, 7500), ('skull', p.skull, .045, 6000), ('statue', p.statue, .032, 7500), ('stair', p.stair, .045, 7000), ('stalls', p.stalls, .032, 8500), ('thorn', p.thorn, .017, 420)]
def one(i): n, f, s, t = L[i]; m = f(); return n, (m.build(s, t) if n == 'thorn' else m.build(s, t, ground=True, ao=A))
if __name__ == '__main__':
    with ProcessPoolExecutor(3) as P: o = {n: (b, []) for n, b in P.map(one, range(len(L)))}
    pack('src/assets/models/props.bin', o)
