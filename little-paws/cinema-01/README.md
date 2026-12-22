# Little Paws | Cinema look development 01

This editable golden puppy is a procedural Blender asset. Open **Little_Paws_Cinema_01_Library.blend** in Blender 3.6.23, or append the **Little Paws** collection into a scene. It includes the 35-bone rig, editable grooms, and packed asset dependencies. The library file is a neutral pose, not a rendered video.

This pass adds a layered procedural nose shader (rounded pebbles, fine-grain normal, variable moisture), lower waterline, lip, nostril and inner-ear surface response. All materials are original procedural graphs, not third-party maps. Geometry, groom and animation are unchanged in this pass.

`upgrade_materials.py` reproduces the shader changes on a Little Paws v005 .blend file:
```sh
blender -b input.blend --python-exit-code 7 --python upgrade_materials.py -- output.blend
```

Validation with Blender 3.6.23 confirmed unchanged stored mesh hashes and sampled poses, existing blink, 35 bones, nine grooms and 38 paw detail elements. The next pass focuses on eye and eyelid close-up quality.
