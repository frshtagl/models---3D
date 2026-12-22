# Little Paws Cinema 20 — dynamic action pose library
Three additional one-frame editable pose actions: diagonal trot, extended
suspension gallop, and gathered leap. Original four poses and all old actions
are preserved. Original local seed transforms, not private path or scene
animation, are included in action_seeds.json. The analytic limb solver uses
original bone lengths, asymmetric foot targets, pose-space conversion and
grounded support targets for the trot. The three extra studio cameras fit the
new silhouettes in the existing seamless 4:3 studio.

Reproduce from Cinema 19 using the included local seed and base pose JSON files:
`blender -b Cinema19.blend --python build_action_poses.py -- Cinema20.blend`.
The marked Little Paws collection and seven marked pose actions append into
a factory-empty file; each pose has 350 channels. Select a named pose action
and matching camera in the studio. No animation or video is produced.
The private animated master remains byte-identical to Cinema 19.

Validated original 93 object records/8 actions; 35 bones, 12 grooms, all
new bone lengths, nonpenetrating sole positions, append, eyelid/muzzle/fiber
attachments, sampled eye guide clearance, ear and tail contact. The stronger
tucked poses show localized compression in skin edge metrics; these are
stylized action poses, not certified biomechanical or film-industry assets.
See QA summary for measured limits and scope.
