from sdf import pack; import props as p
A = (.1, .25, .6, 1.2); o = {}
for n, m, s, t in [('tree1', p.tree(1), .09, 6500), ('tree2', p.tree(9, 12, 1.25), .1, 6500), ('rootarch', p.rootarch(), .05, 4500), ('wall', p.wall(), .05, 5000), ('gate', p.gate(), .055, 7000), ('tower', p.tower(), .075, 8000), ('boat', p.boat(), .026, 3600), ('post', p.post(), .02, 2200), ('rock1', p.rock(3), .035, 1500), ('rock2', p.rock(12), .035, 1500), ('stump', p.stump(), .026, 3600)]: o[n] = (m.build(s, t, ground=True, ao=A), [])
o['thorn'] = (p.thorn().build(.017, 420), [])
pack('src/assets/models/props.bin', o)
