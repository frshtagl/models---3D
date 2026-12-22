# Little Paws | Cinema look development 02

Open the editable **Little_Paws_Cinema_02_Library.blend** in Blender 3.6.23, or append the Little Paws asset collection. This is the reusable character at rest, with its rig and groom. It includes all shader changes from Cinema 01.

This edition adds procedural radial pigment and fibers for both irises, a darker pupil and limbus, a controlled dielectric highlight, subtle skin grain on the upper eyelids, and a glossier lower waterline. The iris field is defined per point in eye-local coordinates, with no image texture and no UV seam. All materials can be edited. No anatomy or existing animation was changed.

Apply this eye pass to either Cinema 01 .blend:
```sh
blender -b input.blend --python-exit-code 7 --python upgrade_eye_look.py -- output.blend
```

Validation: both project files reopened in Blender 3.6.23 with the same topology hashes, 35 bones, nine grooms, eyelid closure and sampled poses. Next: facial topology and expression controls.
