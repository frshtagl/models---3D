"""Cinema 21: bounded extension of the original corrective-smooth region to the
ventral limb junctions. Preserve all original mesh/deform/groom group values.
Training: three new dynamic poses plus two earlier poses. Holdout: two original
poses and three interpolated pose samples. Blender 3.6.23.
"""
import bpy,json,sys,numpy as np
from pathlib import Path
from mathutils import Vector,Quaternion
s=bpy.data.scenes['Cinema 08 | Cinematic Look Development'];bpy.context.window.scene=s
o=bpy.data.objects['Puppy_Body_Skin'];r=bpy.data.objects['Little Paws | canine rig']
m=o.modifiers['Cinema 12 • local joint corrective smooth'];assert m.vertex_group=='Cinema 12 • upper joint correction mask'
orig_g=o.vertex_groups[m.vertex_group]
N=len(o.data.vertices);xyz=np.array([v.co[:] for v in o.data.vertices],float);x,y,z=xyz.T
old=np.array([next((w.weight for w in v.groups if w.group==orig_g.index),0.) for v in o.data.vertices])
E=np.array([e.vertices[:] for e in o.data.edges]);i,j=E.T;L=np.linalg.norm(xyz[i]-xyz[j],axis=1)
o.data.calc_loop_triangles();tri=np.array([t.vertices[:] for t in o.data.loop_triangles]);a,b,c=tri.T
def areas(P):return .5*np.linalg.norm(np.cross(P[b]-P[a],P[c]-P[a]),axis=1)
A=areas(xyz)
assert min(L)>0 and min(A)>1e-10
def ss(t):t=np.clip(t,0,1);return t*t*(3-2*t)
# Ventral surface support, including the midline missed by Cinema 12; no neck,
# spine, rump tip, paws, or distal legs. Taper at all boundaries.
ventral=ss((z-.92)/.36)*ss((2.40-z)/.42)*ss((1.76-x)/.30)*ss((x+1.85)/.35)*ss((.64-np.abs(y))/.30)
ventral[ventral<.001]=0.
mask_max=np.maximum(old,ventral)
notch_field=np.exp(-((x-.18)/.145)**2-(y/.19)**2-((z-1.47)/.17)**2)
def mask_for(blend,notch):return np.maximum(old,blend*ventral*(1-notch*notch_field))
locked=mask_max==0
# Scope is held fixed across all variants so metric comparisons are fair.
scope=(np.maximum(mask_max[i],mask_max[j])>.12)
tscope=(np.maximum.reduce([mask_max[a],mask_max[b],mask_max[c]])>.12)
distal=z<.58
for q in (locked,distal):assert q.any()
g=o.vertex_groups.new(name='Cinema 21 • ventral junction correction mask')
def install(mask,factor,iterations):
 for k,w in enumerate(mask):
  if w>0:g.add([k],float(w),'REPLACE')
  else:
   # no existing influence on these vertices; remove if a prior test added it.
   if any(v.group==g.index for v in o.data.vertices[k].groups):g.remove([k])
 m.vertex_group=g.name;m.factor=factor;m.iterations=iterations;o.update_tag();bpy.context.view_layer.update()
mods=[(q,q.show_viewport) for q in o.modifiers if q.type in ('PARTICLE_SYSTEM','SUBSURF')]
for q,v in mods:q.show_viewport=False
def coords():
 bpy.context.view_layer.update();ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get());assert len(ev.data.vertices)==N
 p=np.empty(N*3,np.float32);ev.data.vertices.foreach_get('co',p)
 return p.reshape(N,3).astype(float)
poses=json.loads(Path('pose_samples.json').read_text())['poses']
neutral={p.name:p.matrix_basis.copy() for p in r.pose.bones}
def setpose(name):
 r.animation_data_create().action=None
 if isinstance(name,tuple):
  p,q,t=name
  for bone in r.pose.bones:
   v=poses[p][bone.name];w=poses[q][bone.name]
   bone.location=Vector(v['location']).lerp(Vector(w['location']),t)
   bone.rotation_quaternion=Quaternion(v['rotation_quaternion']).slerp(Quaternion(w['rotation_quaternion']),t)
   bone.scale=Vector(v['scale']).lerp(Vector(w['scale']),t)
 else:
  p=poses[name]
  for bone in r.pose.bones:
   v=p[bone.name];bone.location=v['location'];bone.rotation_quaternion=v['rotation_quaternion'];bone.scale=v['scale']
 bpy.context.view_layer.update()
train=['Trot diagonal reach','Gallop extended suspension','Gathered leap','Attentive stand','Mid stride']
hold=['Curious sniff','Playful bound',('Attentive stand','Trot diagonal reach',.5),('Gallop extended suspension','Gathered leap',.5),('Mid stride','Playful bound',.5)]
def sample(names):
 out=[]
 for name in names:setpose(name);out.append(coords())
 return out
def summarize(P,baseline=None):
 Es=[];As=[];GE=[];GA=[];per=[];maxd=0;max_out=0;max_distal=0
 for n,C in enumerate(P):
  e=np.abs(np.log(np.maximum(np.linalg.norm(C[i]-C[j],axis=1)/L,1e-8)))
  t=np.abs(np.log(np.maximum(areas(C)/A,1e-8)))
  Es.extend(e[scope]);As.extend(t[tscope]);GE.extend(e);GA.extend(t)
  R={'edge_p99':float(np.quantile(e[scope],.99)),'edge_max':float(e.max()),'area_p99':float(np.quantile(t[tscope],.99)),'area_max':float(t.max()),'global_edge_p99':float(np.quantile(e,.99))}
  if baseline is not None:
   D=np.linalg.norm(C-baseline[n],axis=1)
   maxd=max(maxd,float(D.max()));max_out=max(max_out,float(D[locked].max()));max_distal=max(max_distal,float(D[distal].max()))
  per.append(R)
 return {'edge_p99':float(np.quantile(Es,.99)),'edge_mean':float(np.mean(Es)),'area_p99':float(np.quantile(As,.99)),'area_mean':float(np.mean(As)),'global_edge_p99':float(np.quantile(GE,.99)),'global_area_p99':float(np.quantile(GA,.99)),'worst_edge':max(v['edge_max'] for v in per),'worst_area':max(v['area_max'] for v in per),'max_delta_BU':maxd,'outside_delta_BU':max_out,'distal_delta_BU':max_distal,'per_pose':per}
base=sample(train);base_metrics=summarize(base);h0=sample(hold);hbase=summarize(h0)
print('BASE',{k:v for k,v in base_metrics.items() if k!='per_pose'},flush=True)
tests=[]
for blend,fac,it,notch in [(b,f,i,n) for b,f,i in [(.45,.8,24),(.60,.8,24),(.72,.8,24),(.5,.85,30)] for n in (.35,.60,.82)]:
 mask=mask_for(blend,notch);install(mask,fac,it);P=sample(train);res=summarize(P,base);res.update(blend=blend,factor=fac,iterations=it,notch=notch)
 tests.append(res);print('TEST',blend,fac,it,notch,{k:round(v,5) for k,v in res.items() if k!='per_pose'},flush=True)
# Do not trade the deformation gain for large shape shifts or other pose damage.
good=[]
for v in tests:
 if v['worst_edge']>base_metrics['worst_edge'] or v['worst_area']>base_metrics['worst_area']*1.005:continue
 if v['edge_p99']>base_metrics['edge_p99']*.985 or v['area_p99']>base_metrics['area_p99']*1.025 or v['max_delta_BU']>.145 or v['outside_delta_BU']>1e-5 or v['distal_delta_BU']>1e-5:continue
 if any(v['per_pose'][k]['edge_max']>base_metrics['per_pose'][k]['edge_max']*1.25 or v['per_pose'][k]['area_max']>base_metrics['per_pose'][k]['area_max']*1.15 for k in range(3)):continue
 if any(v['per_pose'][k]['global_edge_p99']>base_metrics['per_pose'][k]['global_edge_p99']*1.03 for k in range(5)):continue
 good.append(v)
good.sort(key=lambda v:v['edge_p99']+.35*v['area_p99']+.12*v['worst_edge']+.08*v['worst_area']+.22*v['max_delta_BU'])
chosen=None;holdouts=[]
for v in good[:5]:
 mask=mask_for(v['blend'],v['notch']);install(mask,v['factor'],v['iterations']);h=summarize(sample(hold),h0);holdouts.append({'candidate':[v['blend'],v['factor'],v['iterations'],v['notch']],'metrics':h})
 if h['edge_p99']<=hbase['edge_p99']*1.015 and h['area_p99']<=hbase['area_p99']*1.03 and h['max_delta_BU']<.145 and h['outside_delta_BU']<1e-5 and all(h['per_pose'][k]['global_edge_p99']<=hbase['per_pose'][k]['global_edge_p99']*1.04 for k in range(5)):
  chosen=v;break
report={'train':train,'holdout':hold,'baseline':base_metrics,'holdout_baseline':hbase,'candidates':tests,'holdout_tests':holdouts,'chosen':chosen,'original_mask_active':int(np.count_nonzero(old)),'full_union_mask_active':int(np.count_nonzero(mask_max)),'locked_vertices':int(locked.sum())}
Path('qa/selection_notch.json').write_text(json.dumps(report,indent=2))
if chosen is None:raise SystemExit('No conservative candidate passed; keep original.')
mask=mask_for(chosen['blend'],chosen['notch']);install(mask,chosen['factor'],chosen['iterations'])
# Rest identity and actual locked regions verify zero deformation change.
r.data.pose_position='REST';bpy.context.view_layer.update()
m.show_viewport=False;z0=coords();m.show_viewport=True;z1=coords();rest_delta=float(np.max(np.linalg.norm(z0-z1,axis=1)));assert rest_delta<1e-5
r.data.pose_position='POSE';r.animation_data.action=None
for n,M in neutral.items():r.pose.bones[n].matrix_basis=M
for q,v in mods:q.show_viewport=v
o['Cinema 21 correction']='Original C12 mask retained; selected ventral extension with bounded corrective smoothing.'
bpy.context.view_layer.update()
Path('qa/rest_notch.json').write_text(json.dumps({'rest_delta_BU':rest_delta,'active_vertices':int(np.count_nonzero(mask)),'old_mask_unchanged':True,'mask_range':[float(mask.min()),float(mask.max())]},indent=2))
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(sys.argv[-1]).resolve()),compress=True)
