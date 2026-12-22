import bpy,sys,json,numpy as np
from pathlib import Path
s=bpy.context.scene
for o in bpy.data.objects:
 for ps in o.particle_systems:
  if ps.name.startswith('Cinema 07'):ps.settings.display_percentage=100
bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
out={}
for name in ('Puppy_Body_Skin','Cranium • crown, brow, cheeks and nasal bridge'):
 o=bpy.data.objects[name];ev=o.evaluated_get(dg)
 for ps in ev.particle_systems:
  if not ps.name.startswith('Cinema 07'):continue
  A=np.array([[k.co[:] for k in p.hair_keys] for p in ps.particles])
  assert len(A)==ps.settings.count and np.isfinite(A).all()
  lengths=np.linalg.norm(A[:,-1]-A[:,0],axis=1)
  # Zero-length or masks rejected by Blender are not visible strands.
  act=lengths>.0005
  P=A[act,0];K=A[act]
  out[ps.name]={'guide_count':len(A),'nonzero_length':int(act.sum()),'min_root_z_BU':float(P[:,2].min()),'min_key_z_BU':float(K[:,:,2].min()),'maximum_guide_length_BU':float(lengths.max())}
  if 'paw' in ps.name:
   # Final macro test and guide-key bound, not a child-strand guarantee.
   assert K[:,:,2].min()>.050, K[:,:,2].min()
  if 'facial' in ps.name:
   gaze=((K[:,:,0]-2.36)/.258)**2+((np.abs(K[:,:,1])-.39)/.163)**2+((K[:,:,2]-2.78)/.231)**2
   out[ps.name]['min_guide_orbital_clearance_mask']=float(gaze.min())
  print(ps.name,out[ps.name])
Path('qa/guide_clearance_full.json').write_text(json.dumps(out,indent=2))
