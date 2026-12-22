# Little Paws Cinema 17 — natural vibrissae and follicle contact
An original reusable Blender 3.6.23 revision. Ten original floating follicle
spheres and ten old whisker curves are retained hidden. Four new mesh objects
contain ten softly fading, shallow surface pigment patches and ten fine tapered
keratin whiskers with swept geometry. Each patch point is anchored to the actual
evaluated rest surface triangle; root offsets and patch geometry follow the
existing three manual muzzle expressions through shape-key drivers and Head
skinning. No new external assets or textures.

Reproduce with `blender -b Cinema16.blend --python refine_vibrissae.py -- Cinema17.blend`.

The 89 original object records are exact except for visibility on the 20
replaced components. 35 bones, four pose assets, 12 native grooms and original
actions/scene metadata retained; 19 private master scenes retained. A fresh
append and existing manual expression controls passed. Across 25 reusable
pose/expression cases and 57 sampled master frames, 820 root contacts were
tested, max root-to-surface separation 0.001020 BU and max pigment-patch
distance 0.000492 BU. No sampled shaft *centerline* intrusions after the first
two root rings. Not a continuous collision certification. QA and previews
compare neutral, smile and relaxed muzzle, both sides.
