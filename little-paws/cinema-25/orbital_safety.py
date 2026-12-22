import bpy,sys,json
from pathlib import Path
from mathutils import Vector
obj=bpy.data.objects['Cranium • crown, brow, cheeks and nasal bridge']
with bpy.data.libraries.load(str(Path('../Cinema_24/Little_Paws_Cinema_24_Library.blend').resolve()),link=False) as (src,dst):
 dst.objects=[obj.name]
ref=dst.objects[0];assert len(ref.data.vertices)==len(obj.data.vertices)
def ss(t):
 t=max(0.,min(1.,t));return t*t*(3-2*t)
M=obj.matrix_world.copy();I=M.inverted();changes=[]
for a,b in zip(obj.data.vertices,ref.data.vertices):
 p=M@b.co;x,y,z=p;gaze=((x-2.36)/.235)**2+((abs(y)-.39)/.145)**2+((z-2.78)/.21)**2
 scale=ss((gaze-1.9)/1.2)
 old=M@a.co;new=p+(old-p)*scale
 if (new-old).length>1e-7:changes.append((a.index,float(gaze),float((new-old).length)));a.co=I@new
# Remove temporary source object and unused mesh only, preserve original library graph.
d=ref.data;bpy.data.objects.remove(ref,do_unlink=True)
if d.users==0:bpy.data.meshes.remove(d)
obj.data.update()
Path('qa/orbital_safety.json').write_text(json.dumps({'modified_cage_vertices':len(changes),'changes':changes},indent=2))
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(sys.argv[-1]).resolve()),compress=True)
