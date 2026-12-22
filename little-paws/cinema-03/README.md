# Little Paws | Cinema facial mesh pass 03

Open **Little_Paws_Cinema_03_Library.blend** in Blender 3.6.23, or append the Little Paws asset collection. This edition keeps Cinema 01 and 02 materials and the existing rest rig.

- Upper eyelids now have paired, editable quad patches that feather into the cranium instead of ending at a raised circular cap.
- A narrow upper rim follows the deformation. Select either upper eyelid, then use **Object Data Properties → Shape Keys** for **Blink**, **Soft squint**, and **Curious brow lift**. Squint and lift are separate, unkeyed controls; use them individually as starting points for expression work.
- The animated garden master is not distributed in this repository. The same source applies to the Cinema 02 rigged library or master.

```sh
blender -b input.blend --python-exit-code 7 --python upgrade_face.py -- output.blend
```

Both files reopened in Blender 3.6.23. Only the intended eyelid topology differs in the mesh regression; the body, eye globes, grooms, pose samples and original blink timing are preserved. Tested both eyes open/shut, and the follower rim at intermediate slider values.
