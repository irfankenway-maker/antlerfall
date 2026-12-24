from sdf import pack; import hero
h, b = hero.hero(), hero.blade(); pack('src/assets/models/hero.bin', {'hero': (h.build(.0078, 15000), h.bones), 'blade': (b.build(.0045, 1500), [])})
