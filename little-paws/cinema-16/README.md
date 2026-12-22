# Little Paws Cinema 16 — orbital clearance and eyelid continuity

Blender 3.6.23 reusable original asset revision from Cinema 15.

- Reduce the original golden head-guard groom's density and length in the orbital
  envelope using a symmetric smooth transition. No new fibers. Only 44 vertices
  per existing density and length group are changed; the other groups are exact.
- The upper eyelid skin uses 1,690 rest-coordinate attribute points per side,
  a matching non-displacing procedural texture and existing feather mask. The
  separate wet eye rims, morph keys, iris and waterline are unchanged.

Reproduce the asset from Cinema 15 by running
`refine_eye_clearance.py -- mask.blend 1.25` and then
`refine_lid_surface.py -- Cinema16.blend` with Blender's `-b` and `--python` flags.

Validated 89 original object records (only the two guard mask group values
differ), all 35 bones, four pose assets, 12 native grooms, manual morphs and
fresh append. In 15 neutral/pose/expression cases, 90 repeated inherited
exposed-globe parent-guide key intersections became zero. A further 57 master
scene/frame cases had zero sampled intrusions. This does not certify every
interpolated render child, continuous guide segment or animation frame;
see the QA summary. No video is included.
