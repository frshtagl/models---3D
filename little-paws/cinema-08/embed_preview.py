import bpy,sys
from pathlib import Path
a=next(c for c in bpy.data.collections if c.name.startswith('Little Paws •'))
with bpy.context.temp_override(id=a):
 result=bpy.ops.ed.lib_id_load_custom_preview(filepath=str(Path('preview/hero.png').resolve()))
assert 'FINISHED' in result
assert a.preview and min(a.preview.image_size)>0
print('Embedded original hero image as collection asset preview',tuple(a.preview.image_size))
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(sys.argv[-1]).resolve()),compress=True)
