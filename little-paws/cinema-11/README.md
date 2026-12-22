# Little Paws Cinema 11: camera fit utility

Reusable Blender Python utilities for safely framing the evaluated mesh bounds of animated characters. No external assets or libraries, and no project-specific animation or camera data. Tested on Blender 3.6.23.

- `evaluated_bounds(objects, depsgraph, padding)`: mesh/curve bounding-box corners in world coordinates; explicitly pad for fur.
- `bounds_center(points)`: center of the world bounding extents.
- `fit_distance(scene, camera, points, target, direction, margin, minimum)`: returns the minimum camera distance and aiming quaternion for an unshifted perspective camera. Direction points from subject to camera. Fit each point at its own perspective depth.
- `screen_extents(scene, camera, points)`: diagnostic normalized screen bounds and minimum depth.

Call at each sampled pose after updating the evaluated dependency graph. Smooth the camera target and direction, then recompute the required fit distance with the smoothed values. Use a conservative distance envelope and quaternion sign continuity before keying. Verify interpolated frames. For head close-ups select only the head objects. Hair bounds, occlusion, depth of field, motion blur, and artistic composition need separate visual checks.

Run the standalone regression:

```sh
blender -b --factory-startup --python-exit-code 7 --python test_fit_subject_camera.py
```

18 synthetic view/aspect/margin cases passed (landscape, portrait, square). The reusable character remains available in Cinema 10; this pass changes camera workflow only, not the character itself.
