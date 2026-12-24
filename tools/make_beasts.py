import sys; from sdf import pack; import beasts
out = {}
for n, step, tris in (('wolf', .0115, 5200), ('stag', .017, 5600), ('boar', .015, 4200)):
    m = getattr(beasts, n)(); out[n] = (m.build(step, tris), m.bones)
pack('src/assets/models/beasts.bin', out)
