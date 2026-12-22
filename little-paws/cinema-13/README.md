# Little Paws Cinema 13 — graduated tail-tip feathering

Blender 3.6.23 asset pass. The blunt, brush-like fringe in Cinema 12 is replaced by 1,680 individual finer tapered fibers with variable sweep, length and pigment, graduated to a softer terminal point. Roots are projected onto the actual subdivided rest emitter, including the terminal cap. Bone weights are sampled from the corresponding original cage. The previous 640-fiber fringe remains editable but hidden, allowing comparison and rollback.

Only the existing native guard groom's distal length mask changes: 308 of 1,008 tail vertices, with a smooth gradual reduction to 21% of the previous length value on the terminal ring. Original proximal mask, density, guide counts, settings, seeds, native feather groom, cage and deform weights remain unchanged. All 12 native grooms, 35 rig bones, 4 local pose assets and body joint correction are retained.

Root-to-evaluated-skin distance for all 1,680 new fibers was checked at neutral, 4 local poses and 12 animated master frames. Worst sampled distance was 0.003148 BU (0.315 mm at 0.1 m/BU). This is a surface-nearness measure, not a physical simulation. Fresh append passed all four local pose tests. Three matched detailed still pairs visually confirm smoother tapering (neutral, sniff and bound).

Reproduce from Cinema 12:
```sh
blender -b Little_Paws_Cinema_12_Library.blend --python-exit-code 7 --python refine_tail_tip.py -- Little_Paws_Cinema_13_Library.blend
```
The reusable library is standalone. The private garden and animation master is not published here. No video generated.
