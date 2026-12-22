"""Cinema 16. Suppress original facial guard-guide emission in orbital safety zone.
No topology, pose, native groom settings or unrelated weights are changed.
Tested with Blender 3.6.23. The thresholds are in the original mask's normalized
ellipsoid, not distances to the eyeball.
Usage: blender -b Cinema15.blend --python refine_eye_clearance.py -- output.blend threshold
"""
import bpy,sys,json
from pathlib import Path
from mathutils import Vector
def ss(x):
 x=max(0,min(1,x));return x*x*(3-2*x)
h=bpy.data.objects['Cranium • crown, brow, cheeks and nasal bridge']
p=next(ps for ps in h.particle_systems if ps.name=='Fine clean-faced golden head coat')
g=h.vertex_groups[p.vertex_group_density]
l=h.vertex_groups[p.vertex_group_length]
threshold=float(sys.argv[-1]);outer=2.30
changed=[];changed_length=[]
for v in h.data.vertices:
 x,y,z=h.matrix_local@v.co
 gaze=((x-2.36)/.235)**2+((abs(y)-.39)/.145)**2+((z-2.78)/.21)**2
 try:old=g.weight(v.index)
 except RuntimeError:old=0
 try:L=l.weight(v.index)
 except RuntimeError:L=0
 # Exact zero density in the protected core, with smooth falloff at the boundary.
 t=ss((gaze-threshold)/(outer-threshold));new=old*t
 if abs(new-old)>1e-7:g.add([v.index],new,'REPLACE');changed.append([v.index,old,new,gaze])
 # Only soften fringe length within this same envelope.
 LL=L*(.30+.70*t)
 if abs(LL-L)>1e-7:l.add([v.index],LL,'REPLACE');changed_length.append([v.index,L,LL,gaze])
h.update_tag();bpy.context.view_layer.update()
Path('qa/guard_mask_'+str(threshold)+'.json').write_text(json.dumps({'threshold':threshold,'outer':outer,'density':changed,'length':changed_length},indent=2))
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(sys.argv[-2]).resolve()),compress=True)
