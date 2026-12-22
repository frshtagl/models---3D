import bpy,json,math
from pathlib import Path
r=bpy.data.objects['Little Paws | canine rig'];s=bpy.data.scenes['Cinema 08 | Cinematic Look Development'];bpy.context.window.scene=s
for o in s.objects:
 for m in o.modifiers:
  if m.type=='PARTICLE_SYSTEM':m.show_viewport=False
neutral={p.name:p.matrix_basis.copy() for p in r.pose.bones};initial=r.matrix_basis.copy()
out={}
def sample(f):
 s.frame_set(f);bpy.context.view_layer.update()
 return {'bones':{p.name:[float(x) for v in p.matrix for x in v] for p in r.pose.bones},'root_x':r.matrix_world.translation.x}
for a in [a for a in bpy.data.actions if a.name.startswith('LP Motion | ')]:
 r.animation_data_create().action=None;r.matrix_basis=initial
 for k,M in neutral.items():r.pose.bones[k].matrix_basis=M
 r.animation_data.action=a
 n=int(a['duration_frames']);err=0.;drift=0.
 if a['cyclic_pose']:
  for fc in a.fcurves:
   assert len(fc.modifiers)==1 and fc.modifiers[0].type=='CYCLES'
  for f in [1,2,1+n//3,n,1+n]:
   first=sample(f)
   for repeat in [1,2]:
    next=sample(f+repeat*n)
    err=max(err,*[abs(x-y) for k,q in first['bones'].items() for x,y in zip(q,next['bones'][k])])
    d=(a['forward_distance_BU']*repeat) if a['travel'] else 0.
    drift=max(drift,abs(next['root_x']-first['root_x']-d))
  assert err<1e-5,(a.name,err);assert drift<1e-5,(a.name,drift)
 else:
  assert not any(fc.modifiers for fc in a.fcurves)
  last=sample(n+1);new=sample(n+10)
  assert last==new,(a.name,last['root_x'],new['root_x'])
 out[a.name]={'cyclic':bool(a['cyclic_pose']),'max_repeat_bone_matrix_delta':err,'max_travel_repeat_error_BU':drift}
print(out);Path('qa/repeat_audit.json').write_text(json.dumps(out,indent=2))
