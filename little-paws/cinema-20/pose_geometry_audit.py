"""Static pose audit: evaluated body edge strain, bone lengths, pad clearance and
paw separation. This is a numerical deformation surrogate, not full collision proof."""
import bpy,sys,json,math
from mathutils import Vector
import numpy as np
from pathlib import Path
s=bpy.data.scenes['Cinema 08 | Cinematic Look Development'];bpy.context.window.scene=s
r=bpy.data.objects['Little Paws | canine rig'];skin=bpy.data.objects['Puppy_Body_Skin']
# Evaluate original body topology after armature and corrective smooth only.
for m in skin.modifiers:
 if m.type in ('SUBSURF','PARTICLE_SYSTEM'):m.show_viewport=False
edges=np.array([tuple(e.vertices) for e in skin.data.edges],dtype=np.int32)
rest=np.array([tuple(v.co) for v in skin.data.vertices])
length=np.linalg.norm(rest[edges[:,0]]-rest[edges[:,1]],axis=1)
assert np.min(length)>0
bodyseeds=json.loads(Path('action_seeds.json').read_text())['poses']
plans=['Trot diagonal reach','Gallop extended suspension','Gathered leap']
neutral={b.name:b.matrix_basis.copy() for b in r.pose.bones}
def evalpose(name):
 bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();ev=skin.evaluated_get(dg)
 p=np.array([tuple(v.co) for v in ev.data.vertices]);assert p.shape==rest.shape
 dl=np.linalg.norm(p[edges[:,0]]-p[edges[:,1]],axis=1)/length
 strain=np.abs(np.log(np.maximum(dl,1e-8)));feet={}
 for kind,typ in [('fore','F'),('hind','H')]:
  for side in ('L','R'):
   arr=[o for o in s.objects if o.get('limb')==kind and o.get('side')==side and o.get('bind_role') in ('paw_pad','toe_pad') and 'carpal' not in o.name.lower()]
   pts=[]
   for o in arr:
    v=o.evaluated_get(dg);pts += [v.matrix_world@q.co for q in v.data.vertices]
   namepaw=('Fore' if kind=='fore' else 'Hind')+' paw.'+side;foot=r.pose.bones[namepaw].head
   feet[typ+'.'+side]={'min_sole':min(q.z for q in pts),'paw_head':tuple(foot),'plant':tuple(r.pose.bones['Plant '+typ+'.'+side].head)}
 lens={}
 for x in ['Shoulder','Forearm','Carpus','Fore paw','Thigh','Crus','Hock','Hind paw']:
  for sd in ('.L','.R'):
   b=r.pose.bones[x+sd];lens[b.name]=abs((b.tail-b.head).length-b.bone.length)
 a=list(feet.values());sep=min((Vector(v['paw_head'])-Vector(w['paw_head'])).length for i,v in enumerate(a) for w in a[:i])
 return {'p99_log_edge_strain':float(np.quantile(strain,.99)),'max_log_edge_strain':float(strain.max()),'edge_ratio_p01':float(np.quantile(dl,.01)),'edge_ratio_p99':float(np.quantile(dl,.99)),'body_min_z':float(p[:,2].min()),'paw_minimum_spacing':sep,'feet':feet,'bone_length_max_error':max(lens.values()),'max_error_bones':sorted(lens.items(),key=lambda v:v[1],reverse=True)[:4]}
out={}
for a in sorted([x for x in bpy.data.actions if x.name.startswith('LP Pose | ')],key=lambda x:x.name):
 for n,m in neutral.items():r.pose.bones[n].matrix_basis=m
 r.animation_data_create().action=a;s.frame_set(1);out[a.name]=evalpose(a.name)
for name,d in bodyseeds.items():
 r.animation_data.action=None
 for p in r.pose.bones:
  v=d[p.name];p.location=v['location'];p.rotation_quaternion=v['rotation_quaternion'];p.scale=v['scale']
 out['Seed | '+name]=evalpose(name)
Path('qa/pose_geometry.json').write_text(json.dumps(out,indent=2))
for name,v in out.items():print(name,round(v['p99_log_edge_strain'],3),round(v['max_log_edge_strain'],3),round(v['body_min_z'],4),[round(x['min_sole'],3) for x in v['feet'].values()],round(v['paw_minimum_spacing'],3),round(v['bone_length_max_error'],5))
