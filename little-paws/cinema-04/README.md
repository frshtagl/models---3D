# Little Paws | Cinema 04 — Canine upper-limb skinning

This additive edition of the editable Blender 3.6.23 character preserves the original body surface, nine strand grooms, 35-bone rig, four paw contacts, facial keys, and Cinema 01–03 materials. No remesh or third-party texture dependencies.

The original three-nearest-bone weight field had abrupt changes around the scapula, elbow and hindquarter. This pass diffuses only the twenty body deform influences over the actual connected surface's edge graph. The blend is tapered into the neck, lower limb and central torso; all vertices below Z=0.35 BU remain bit-for-bit identical in weight assignment. Normalization occurs on the active rows. Geometry and fur density/length weights are unchanged.

Three iteration counts were evaluated on fourteen frames of the existing motion, covering standing, walking, turning, running, leap/landing and sniffing. The selected twenty-step blend lowers the pooled 99th-percentile absolute log edge-length distortion in the sampled upper fore/hindquarter region from 0.48092 to 0.37537 (21.95%). Mean distortion falls 6.13%; the 95th percentile falls 1.22%. This is a mesh deformation quality metric, not a physical force or a production certification. Several individual frames have slightly higher low-percentile distortion; the full pose checks and consistent matched studio views are retained.

QA reopened the reusable and animated versions: identical rest-surface hashes, original poses and scenes, all original 38 editable paw parts, 9 grooms, unchanged coat groups and locked paw weight hashes. The originally sampled lower paw vertex positions are unchanged. Both eye closure controls remain functional.

Use the asset library file directly in Blender or append the marked Little Paws collection. To reproduce the weight change on the Cinema 03 reusable library, use:

```sh
mkdir -p qa
blender -b Little_Paws_Cinema_03_Library.blend --python-exit-code 7 --python upgrade_body.py -- Little_Paws_Cinema_04_Library.blend asset
```

The independent `master` mode re-evaluates candidate iteration counts against the original 19-scene animation, if available. The garden master is not distributed in this repository. This pass intentionally retains mesh topology and groom roots; retopology and additional corrective shapes would need independent groom/pose transfer validation.
