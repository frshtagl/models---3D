import bpy,sys
from pathlib import Path
from mathutils import Vector
o=bpy.data.objects['Nasal philtrum'];M=o.matrix_world.copy();I=M.inverted()
d=I.to_3x3()@Vector((-.009,0,0))
for s in o.data.splines:
 for b in s.bezier_points:
  c=b.co.copy();l=b.handle_left.copy();r=b.handle_right.copy()
  b.handle_left_type='FREE';b.handle_right_type='FREE';b.co=c+d;b.handle_left=l+d;b.handle_right=r+d
o.data.bevel_depth=.0025
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(sys.argv[-1]).resolve()),compress=True)
