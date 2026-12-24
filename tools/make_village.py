from concurrent.futures import ProcessPoolExecutor
from sdf import pack; import village as v
A = (.05, .15, .35, .7)
L = [('house1', lambda: v.house(1), .034, 11000), ('house2', lambda: v.house(2), .034, 11000), ('glass1', lambda: v.glass(1), .02, 160), ('glass2', lambda: v.glass(2), .02, 200), ('belfry', v.belfry, .038, 9500), ('bigbell', v.bigbell, .022, 2600), ('plank0', lambda: v.plank(0), .013, 90), ('plank1', lambda: v.plank(1), .013, 90), ('pile', v.pile, .022, 420), ('mast', v.mast, .022, 420), ('forge', v.forge, .022, 6500), ('stand', v.stand, .022, 7500), ('kettle', v.kettle, .017, 6000), ('crates', v.crates, .017, 2600), ('lampion', v.lampion, .009, 300), ('float', v.float_, .01, 620), ('cage', v.cage, .026, 2600)]
def one(i): n, f, s, t = L[i]; return n, f().build(s, t, ao=A)
if __name__ == '__main__':
    with ProcessPoolExecutor(3) as P: pack('src/assets/models/village.bin', {n: (b, []) for n, b in P.map(one, range(len(L)))})
