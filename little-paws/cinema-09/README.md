# Little Paws | Cinema 09 — integrated labial contact and expression

Cumulative Blender 3.6.23 edition of Cinema 08. The old raised round smile curves remain as hidden design references. Each rendered replacement is a flattened, smooth surface-following strip (121 longitudinal samples, 847 vertices and 720 quads per side), with a soft warm labial pigment gradient and micro-relief. The strip has a 0.00065 BU offset from the evaluated muzzle surface, rather than a floating tube. It follows the same Head bone, uses matching shape keys with drivers, and a final shrinkwrap to the deformed muzzle.

Select **Soft cream lip pads and lower muzzle** → Object Data Properties → Shape Keys:
- **Gentle smile** raises the lateral mouth corners subtly.
- **Relaxed muzzle** lowers and relaxes the corners.
- **Cheek fullness** increases the lower cheek contour slightly.

Each control is editable independently; the lip seams follow automatically. These are closed-mouth expressions, not an articulated jaw or teeth model. The original 252-vertex muzzle cage, fur guides, original mesh coordinates, nose, whiskers, eye/lid controls, four reusable pose assets, and all previous rig/coat configurations are preserved.

QA reopened both library and master. All 82 original reusable collection records matched except the intentional addition of muzzle shape keys. Both new seams follow all three drivers, with six tested combinations including blended values across six master frames and the reusable rest pose. All measured seam vertex surface distances stayed between 0.00030 and 0.00130 BU. Original sampled rig, camera and blink states remain identical. The original garden master remains private.

To reproduce on the Cinema 08 reusable Blender file:

    blender -b Little_Paws_Cinema_08_Library.blend --python-exit-code 7 --python upgrade_muzzle.py -- Little_Paws_Cinema_09_Library.blend

The same script applies to the private Cinema 08 master. No external textures or videos are required.
