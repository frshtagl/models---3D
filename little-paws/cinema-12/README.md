# Little Paws Cinema 12 — shoulder and hip deformation

This additive Blender 3.6.23 asset pass installs a length-weighted corrective smooth after the existing armature modifier and before the native groom systems. A tapered surface mask affects 8,682 of 12,374 body vertices, with 3,692 completely locked; lower paws, neck join and distant regions are excluded. Rest geometry, faces, original weight and groom groups, rig and all pose actions are retained. The mask and modifier are editable, and the operation can be disabled.

Five factor/iteration combinations were compared on 23 animated poses. The chosen 0.8 factor/24 iterations decreased the 99th-percentile absolute logarithmic edge-length change from 0.39852 to 0.33788 (15.2%). The separate 16-pose holdout decreased from 0.39869 to 0.34272 (14.0%); high-tail triangle area change also decreased from 0.65944 to 0.65240, although mean triangle area change rose from 0.07284 to 0.07472. No locked vertices moved in the sampled evaluations; maximum corrective displacement was 0.06613 Blender units (6.61 mm at 0.1 m/BU). Rest-pose maximum difference was below 0.000001 BU. These are numerical skin-quality measures, not physical strain measurements or production certification.

Open the included reusable library, append its marked character collection, or apply the standalone source to a Cinema 10/11 library with:
```sh
blender -b Little_Paws_Cinema_11_Library.blend --python-exit-code 7 --python apply_joint_correction.py -- Little_Paws_Cinema_12_Library.blend
```
The original 12 native grooms, 4 local poses, 35-bone rig and 88 character collection objects remain. The private animated garden master is not distributed here. No videos are included.
