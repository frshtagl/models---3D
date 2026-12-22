# Little Paws | Cinema 08 — integrated character kit

This is the cumulative **Blender 3.6.23** reusable character. Seven refinement passes cover original coat, wet nose and eyes, lid deformation, body skinning, pads and claws, flexible ears/tail, and fine layered coat.

## Open and reuse

- Open **Little_Paws_Cinema_08_Library.blend**. Cinema 08 | Cinematic Look Development is active. Use the scene selector to return to the untouched Little Paws | Reusable Asset scene.
- For a new project, use File → Append → Collection → Little Paws • append this collection. The stage and studio cameras are a separate collection, so they do not come with the dog. This was tested in a factory-empty Blender file.
- The studio includes four selectable named cameras: front three-quarter, rear three-quarter, face macro and side silhouette. The stills are preview views; the project does not contain an automatically generated video.
- Four marked static local-bone Action assets are supplied: **Attentive stand**, **Mid stride**, **Curious sniff**, and **Playful bound**. Append actions separately when needed, or use the Asset Browser/Pose Library (if enabled). They contain only one keyed pose at frame 1, no garden path or world motion. Select the armature in Pose Mode, choose the action in the Action Editor/pose library, and apply it. Clear/unlink the action and reset pose transforms to return to a neutral asset; the file opens with no active rig action. These static poses are not automatic animation cycles.
- Rig: 35 named bones, +X forward, +Y left, +Z up, 1 BU = 0.1 m. Existing paw/contact weights are preserved. Select the upper eyelid mesh for **Blink**, **Soft squint**, and **Curious brow lift**. Select ear meshes for **Flop_Tip** / **Rim_Flutter**. Tail-tip fibers inherit tail bone weights.
- Coat: select body, cranium, muzzle, each pinna or tail to adjust the twelve named native HAIR systems in Particle Properties. All shaders are original editable node-based resources, no external image files. The configured count is 33,470 guides and 644,130 nominal guides-plus-render-children, not the number visible in all shots.
- The cumulative animated garden master remains private with all nineteen original named scenes, original timeline/paths and camera work. It is byte-for-byte unchanged from the verified Cinema 07 master, not distributed here.

## Checks and limitations

Reopened in Blender 3.6.23 and appended into an independent blank file: 82 collection objects, 35 bones, 38 editable paw pieces, 12 native coat layers, 640 original tail-tip strands, and four static pose actions with 350 local-bone channels each. Both eyelid follower drivers function after append, no missing images, no studio dependencies. All 82 reusable object audit records (including all mesh coordinates, topology, weights, shape keys, bones and groom bindings) matched before integration and after fresh append. The original 936 sole samples and 678 support-pair records matched the v005 reference exactly. All 19 original master scenes rendered diagnostic stills. Three master views (jump mechanics, garden overview and final close-ups) show framing limitations which merit a later camera polish pass; the original master is not altered by this edition. The collection has an embedded thumbnail from the 1080p hero render.

This is a stylized procedural character, not a scanned dog or independently certified production asset. The continuous torso is voxel-remeshed rather than manually authored animation retopology; the mouth is a closed sculpted smile rather than a fully articulating jaw, and coat dynamics are authored native grooms rather than a validated collision simulation. Those are candidates for further production refinement.

## Reproduce

Use the Cinema 07 reusable asset and the provided local-pose JSON. Run:

    blender -b Little_Paws_Cinema_07_Library.blend --python-exit-code 7 --python build_studio.py -- Little_Paws_Cinema_08_Library.blend

The pose JSON contains only four independent static armature-local poses, with no world motion or private studio/garden material. The staged render script produces stills only.
