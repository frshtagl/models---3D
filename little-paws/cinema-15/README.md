# Little Paws — Cinema 15
A non-displacing shader-only revision to the warm-gold cranium material.
The original bare facial skin now uses deformation-stable procedural directional
grain, subtle normal-only follicle texture and a soft symmetrical orbital pigment
transition. It is a surface approximation of extremely short coat, not a new groom.
No new geometry or third-party textures.

## Use
In Blender 3.6.23 append the marked Little Paws collection from the Library blend,
or open the studio included in the file. Four appendable pose actions, 35 bones,
12 native grooms, 38 paw components, ear rim fibers and tail-tip fibers are preserved.
Run `refine_face_surface.py` on the Cinema 14 Library blend to reproduce the shader.

## Validation
The 89 object records, original topology, weights, morphs, grooms and original
actions remain unchanged; the private master still has 19 scenes and 50 actions.
Fresh append and manual expression controls passed. Open, blink and squint
checks compared 35,000 native facial guide key positions per expression; largest
difference was below 0.000001 Blender units. There were no additional guide-key
intrusions. Six **pre-existing** key samples (5 left, 1 right) met the conservative
exposed-globe intrusion test, which does not classify render children. These
inherited points deserve targeted cleanup in a future pass. No claim of zero
overall eye intersections is made.
