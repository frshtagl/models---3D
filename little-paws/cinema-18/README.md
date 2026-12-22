# Little Paws Cinema 18 — damp organic rhinarium
Original procedural Blender 3.6.23 revision of the outer nose material only.
Deformation-stable generated coordinates are scaled by original nose bounds;
small noise warp breaks the regular cell pattern. More finely spaced,
smoothly eased shallow lobule relief, fine pore noise, warm charcoal pigment
and correlated roughness/moisture-film variation replace the coarse angular
normal highlights. This is normal-only shading: no displacement, no geometry,
no external texture dependencies.

Reproduce with `blender -b Cinema17.blend --python refine_nose_material.py -- Cinema18.blend`.
All 93 prior object records, original model geometry (3,956 nose vertices,
3,896 faces), material assignments, cavity lining node records, 35 bones,
12 native grooms, morphs and scene/action records match the prior version.
Only the original outer nose material changes. Fresh append and manual
controls passed; 25 pose/expression cases, 250 whisker roots passed the
previous contact regression. Three paired front/side/portrait stills
visually verify softened highlights under the same lighting.
