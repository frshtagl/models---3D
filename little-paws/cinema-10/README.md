# Little Paws | Cinema 10 — softer front pinna feathering

Cumulative Blender 3.6.23 revision of Cinema 09. The original pinna cage, Flop_Tip and Rim_Flutter morphs, bone weights, 12 native coat systems, muzzle/lid controls, and four marked reusable pose actions remain unchanged.

The exposed front edge of each pendant ear receives 820 fine original strand paths. They are individually tapered and swept longitudinally toward the ear tip rather than extending straight across the face. Geometry Nodes sweeps a five-sided profile along each bound path, giving 24,600 evaluated render vertices per ear while binding only 4,920 centerline points. This keeps the editable asset smaller than binding every tube vertex.

A narrow, smooth rim pigment mask blends the existing ear skin toward a warmer chestnut tone at the front edge so remaining skin does not read as a stark pale seam. The original base-to-tip shader and all other material inputs are retained.

Each feather mesh has its own Surface Deform modifier targeting a hidden triangulated copy of the corresponding pinna. The copy follows the original two morph sliders via drivers and the original armature. Triangulation is isolated in the hidden proxy because Blender cannot bind to the original concave cap polygons; the source pinna topology and particle attachment surfaces are untouched. The two hidden proxies remain dependencies in the marked collection. Their render/viewport flags are off, but they must not be deleted while using the rim feathers. The standalone library now also detaches the four old ear/lid facial Actions, retaining their original animation data as fake-user Action datablocks. This prevents F12 or frame evaluation from overwriting manually set morph sliders. The animated master retains its assigned facial Actions unchanged.

Reopened both files and tested six combinations of ear morphs in the reusable scene and nine original animated master frames. All thirty ear-side root tests held within 0.000776 BU of the original evaluated ear surface, with zero sampled guide points intruding into the exposed eye globes. All 84 original reusable object records were preserved apart from the intentional two pinna material-node inventory changes. Original ear geometry, pose and shape keys remain identical. Fresh append verified the bound followers, original lip/eye drivers and static pose assets. The new render fibers are original procedural mesh paths with vertex-color gradients, no external texture images.

Use File → Append → the existing marked Little Paws collection; the hidden proxies travel with it. Select the original Pendant ear meshes and adjust their existing shape keys exactly as before. The separate new path meshes have editable Geometry Nodes radius and material nodes. The original animated garden master remains private.

To reproduce:

    blender -b Little_Paws_Cinema_09_Library.blend --python-exit-code 7 --python upgrade_ear_rims.py -- Little_Paws_Cinema_10_Library.blend

This is a targeted stylized asset refinement, not an industry certification.
