"""Evaluate every frame, pad surfaces, synthetic root translation, pose seam, and geometry."""
import bpy,sys,json,math,numpy as np
from pathlib import Path
from mathutils import Vector
r=bpy.data.objects['Little Paws | canine rig'];s=bpy.data.scenes['Cinema 08 | Cinematic Look Development'];bpy.context.window.scene=s
body=bpy.data.objects['Puppy_Body_Skin']
for m in body.modifiers:
 if m.type in ('SUBSURF','PARTICLE_SYSTEM'):m.show_viewport=False
# To evaluate exact contacts, preserve pads but remove unneeded expensive hair displays.
for ob in s.objects:
 for m in ob.modifiers:
  if m.type=='PARTICLE_SYSTEM':m.show_viewport=False
paws={}
for kind,typ in [('fore','F'),('hind','H')]:
 for side in ['L','R']:
  paws[typ+'.'+side]=[o for o in s.objects if o.get('limb')==kind and o.get('side')==side and o.get('bind_role') in ('paw_pad','toe_pad') and 'carpal' not in o.name.lower()]
R=r.matrix_world.copy();original={p.name:p.matrix_basis.copy() for p in r.pose.bones}
data={}
def frame_info(f):
 s.frame_set(f);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();W=r.matrix_world
 feet={}
 for k,obs in paws.items():
  pos=W@r.pose.bones['Plant '+k].head
  foot=W@r.pose.bones[('Fore' if k[0]=='F' else 'Hind')+' paw.'+k[-1]].head
  pts=[]
  for o in obs:
   e=o.evaluated_get(dg);pts.extend(e.matrix_world@v.co for v in e.data.vertices)
  feet[k]={'plant':list(pos),'foot_head':list(foot),'sole_z':min(q.z for q in pts)}
 eval_body=body.evaluated_get(dg)
 co=np.array([v.co[:] for v in eval_body.data.vertices]);assert np.isfinite(co).all()
 lens={b.name:abs((b.tail-b.head).length-b.bone.length) for b in r.pose.bones if any(b.name.startswith(n) for n in ['Shoulder','Forearm','Carpus','Fore paw','Thigh','Crus','Hock','Hind paw'])}
 return {'origin':list(W.translation),'feet':feet,'bones':{p.name:[float(x) for row in p.matrix for x in row] for p in r.pose.bones},'body_cage_min_z':float(co[:,2].min()),'bone_length_max_delta_BU':max(lens.values())}
for a in [x for x in bpy.data.actions if x.name.startswith('LP Motion |')]:
 r.animation_data_create().action=None;r.matrix_world=R
 for k,M in original.items():r.pose.bones[k].matrix_basis=M
 r.animation_data.action=a
 n=int(a['duration_frames']);step=int(a['frames_per_stride'])
 out=[frame_info(f) for f in range(1,n+2)]
 if a['travel']:
  assert max(abs(q['origin'][0]-(i*a['speed_BU_s']/30)) for i,q in enumerate(out))<1e-5
 else:assert max(abs(q['origin'][0]) for q in out)<1e-6
 d={'frames':len(out),'stance_pairs':0,'min_sole':min(k['sole_z'] for q in out for k in q['feet'].values()),'max_bone_length_delta':max(q['bone_length_max_delta_BU'] for q in out),'max_body_penetration':min(q['body_cage_min_z'] for q in out),'min_all_pads_by_frame':[min(k['sole_z'] for k in q['feet'].values()) for q in out]}
 drift=[]
 if a['travel']:
  for q0,q1 in zip(out,out[1:]):
   for k,p0 in q0['feet'].items():
    p1=q1['feet'][k]
    if p0['plant'][2]<.002 and p1['plant'][2]<.002:
     drift.append(float((Vector(p0['foot_head']).xy-Vector(p1['foot_head']).xy).length))
  d['stance_pairs']=len(drift);d['p95_stance_drift']=float(np.quantile(drift,.95)) if drift else None;d['max_stance_drift']=max(drift) if drift else None
 if a['cyclic_pose']:
  seam=max(abs(v-w) for k,x in out[0]['bones'].items() for v,w in zip(x,out[-1]['bones'][k]));d['max_cycle_matrix_seam']=seam
  assert seam<1e-5,seam
  d['max_internal_period_error']=max(abs(v-w) for i in range(n-step+1) for k,x in out[i]['bones'].items() for v,w in zip(x,out[i+step]['bones'][k]))
 d['max_aerial_all_pad_min']=max(d['min_all_pads_by_frame'])
 d['start_min_sole']=d['min_all_pads_by_frame'][0];d['end_min_sole']=d['min_all_pads_by_frame'][-1]
 print(a.name,{k:v for k,v in d.items() if k!='min_all_pads_by_frame'},flush=True)
 data[a.name]=d
Path('qa/motion_audit.json').write_text(json.dumps(data,indent=2))
