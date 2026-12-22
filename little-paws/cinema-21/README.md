# Little Paws Cinema 21 — ventral joint correction
Original Cinema 12 upper joint corrective-smooth mask remains intact.
An additional symmetric, smoothly bounded mask extends support across
the ventral torso and medial limb junctions that the prior mask missed.
A small Gaussian attenuation in the sensitive fold controls extreme
compression. The existing modifier uses the selected new mask; changing
back to the original group and .8 factor / 24 iterations restores the prior
correction. No topology, rig, skin weights, original groom groups, action,
or private animation changes.

Reproduce from Cinema 20 using `optimize_notch.py` with the seven-pose
`pose_samples.json`, in Blender 3.6.23:
`blender -b Cinema20.blend --python optimize_notch.py -- Cinema21.blend`.

The selected correction lowers pooled local 99th-percentile log-edge strain
by approximately 10% across five training poses and 15% across five holdout
poses (two originals, three mixed poses). Worst pooled area/edge strain also
falls. One isolated maximum edge strain in the gathered leap increases even
though its p99 edge and area maxima decline; this is a bounded deformability
surrogate, not exhaustive collision certification. The maximum cage change
is ~0.11 BU, with exactly zero change on locked/distal vertices in all seven
poses, no changes to paw-contact records and near-zero rest-pose change.
A temporary read-only benchmark on 12 original animation frames also improves
pooled p99 edge/area strain. The original animated master stays byte identical.
All seven pose append and face, ears, tail, whisker sampled attachment tests pass.
