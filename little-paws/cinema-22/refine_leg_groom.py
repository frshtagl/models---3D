"""Cinema 22: original short distal-leg guard grooming with exact original weights outside taper."""
import bpy,sys,json,math
from pathlib import Path
o=bpy.data.objects['Puppy_Body_Skin']
def smooth(t):
 t=max(0.,min(1.,t));return t*t*(3-2*t)
vg=o.vertex_groups['Continuous golden guard coat • length']
changes=[]
for v in o.data.vertices:
 x,y,z=o.matrix_local@v.co
 # central shin taper: gradual into foot fleece and upper leg coat.
 w=smooth((z-.19)/.33)*smooth((1.65-z)/.68)*smooth((abs(x)-.48)/.35)
 if w<=1e-6: continue
 old=vg.weight(v.index);new=max(.035,old*(1-.45*w))
 if new<old-1e-6:
  vg.add([v.index],new,'REPLACE');changes.append((v.index,old,new,round(z,5)))
assert changes
print('changed',len(changes),'mean length reduction',sum(1-n/p for _,p,n,_ in changes)/len(changes))
Path(sys.argv[-2]).write_text(json.dumps({'changed_vertices':len(changes),'mean_fraction_reduced':sum(1-n/p for _,p,n,_ in changes)/len(changes),'min_z':min(c[3] for c in changes),'max_z':max(c[3] for c in changes),'changes':changes},indent=2))
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(sys.argv[-1]).resolve()),compress=True)
