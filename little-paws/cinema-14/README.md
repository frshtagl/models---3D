# Little Paws Cinema 14 — soft ear-edge transition

Blender 3.6.23. Both ears replace the original evenly spaced front-edge paths with 1,400 irregularly distributed fine fibers per side (2,800 combined), swept downward and posteriorly over a wider wrap along the pinna. The root/tip tube radii are reduced to 0.00061/0.000045 BU. The native anterior-facing groom length is smoothly tapered on 231 original vertices per ear; unchanged guide counts, density, seeds, settings, original skin vertices, morphs and bone weights. The warm rim pigment mask is broadened and softened. The change reduces the long, horizontal bristles that resembled a zipper edge in closeups.

Each strand is rebound to the original independent triangulated pinna proxy. All 89 character objects, 35 bones, 12 native grooms, 4 local poses, prior tail and body corrective upgrades and original 50 master actions remain. Six morph combinations and 12 animated master frames (36 ear-side cases) passed surface-nearness and exposed-eye clearance checks. Maximum root separation was 0.0010672 BU (~0.107 mm at 0.1 m/BU); no sampled exposed-eye intrusions. Both manual lid/ear controls and fresh append verified. This is a surface check, not a production certification.

Reproduce from Cinema 13:
```sh
blender -b Little_Paws_Cinema_13_Library.blend --python-exit-code 7 --python refine_ear_edge.py -- Little_Paws_Cinema_14_Library.blend
```
The standalone asset and original procedural source are supplied. Private garden scenes are not distributed here. No videos generated.
