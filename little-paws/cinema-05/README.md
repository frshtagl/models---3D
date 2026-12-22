# Little Paws | Cinema 05 — macro paws and horn claws

This additive Blender 3.6.23 edition keeps the Cinema 04 skinning, original pose rig, facial controls, and nine strand grooms intact. The character's four paws retain all twenty digital/metapodial cushions and both front carpal pads.

**Paw leather:** two independently editable procedural shaders use paw-local coordinates (1 BU = 100 mm), gently warped ~0.45 mm cells, fine micro-relief, mottled deep cocoa/blush pigments, and variable satin/dry roughness. This is shader bump only; the support mesh is not displaced.

**Claws:** all sixteen short horn nails now have 992 vertices each (31 rings × 32 sides, versus the original 108 vertices). Smoothly interpolated cross-sections inside the original local geometric envelope retain each claw origin and its single named paw-bone binding. Each has softly graded keratin root-to-tip pigmentation, fine lengthwise texture, and variable roughness.

**Verification:** both files reopened in Blender 3.6.23. Every cushion and claw is closed (two faces per edge); the rig and all previous facial keys remain functional. All 22 pad rest positions and every deformed pad vertex in 62 sampled animation frames are bit-for-bit identical to Cinema 04. Original body mesh, all fur systems, and 19 animated scenes remain unchanged. Only the sixteen claw geometry hashes have changed. All textures are original node-based resources, no external images.

Use the library file directly or append its marked Little Paws asset collection. To reproduce the update on a Cinema 04 Blender file:

```sh
blender -b Little_Paws_Cinema_04_Library.blend --python-exit-code 7 --python upgrade_paws.py -- Little_Paws_Cinema_05_Library.blend
```

The animated master is not distributed in this repository. The source also upgrades the original Cinema 04 master when available.
