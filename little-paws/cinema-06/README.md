# Little Paws | Cinema 06 — soft ear and tail feathers

Blender 3.6.23 additive edition of Cinema 05. A finer, warmer feather look and fuller ear/tail silhouettes preserve the original body, face, 35-bone rig, 38 paw details, 19 garden scenes and their animation.

- Both pinnae receive a small, symmetrical lower-lobe contour correction (maximum displacement ~4.02 mm), added identically to Basis, Flop_Tip, and Rim_Flutter. Existing morph deltas, rig weights, attachment rows, and animation curves are unchanged.
- The tail receives a fuller middle envelope (maximum displacement ~1.69 mm), without modifying the skeletal length, root orientation, or end coordinates.
- Ear and tail strand systems retain their original guide counts, seeds, density and length groups. Rendered children increase from 12 to 16 on each ear, 11 to 15 on the tail guard, and 10 to 14 on the underside feathers. Each fiber has finer root/tip radii, a slightly smoother spline, less clumping, controlled waviness and more natural shaft color variation. Materials combine root-to-tip direct coloration with directional keratin scattering; all are original and procedural. Surface texture and coat color gradients remain independent of pose.
- A small editable set of 640 tapered mesh fibers is rooted on the distal tail surface, weighted from the same emitter's tail bones and swept toward its tip. It fills the previously bare terminal area without a new particle system. It is separate from the nine original strand grooms.

**Checks:** mesh connectivity and shape-action hashes unchanged, morph deltas and original deform groups preserved. Three weight-diffusion trials were rejected because they did not consistently reduce upper-tail edge distortion. The accepted contour changes passed sampled pose regressions, with no new extreme edge strain. All other geometry and original camera/rig/blink samples were verified unchanged. Matched full-fur rest renders and asymmetric motion stills are saved with the private checkpoint.

To reproduce the reusable asset on Cinema 05:

```sh
mkdir -p qa
blender -b Little_Paws_Cinema_05_Library.blend --python-exit-code 7 --python upgrade_feathers.py -- Little_Paws_Cinema_06_Library.blend asset
```

Master mode optionally performs its original pose checks and writes the weight-selection report; the animated garden master is not distributed in this repository.
