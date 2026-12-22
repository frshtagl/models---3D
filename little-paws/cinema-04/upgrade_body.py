"""Little Paws Cinema 04: topology-aware body skin weights and posed corrective smoothing.
Usage: blender -b prior.blend --python upgrade_body.py -- output.blend [master|asset]
Only existing body deform weights are touched, no remeshing or UV/groom changes.
"""
import bpy, sys, numpy as np, json
from pathlib import Path
from mathutils import Vector
from collections import defaultdict
args=sys.argv[sys.argv.index('--')+1:]
out=Path(args[0])
master=args[1]=='master'
s=bpy.context.scene; rig=bpy.data.objects['Little Paws | canine rig']
obj=bpy.data.objects['Puppy_Body_Skin']; mesh=obj.data
N=len(mesh.vertices)
xyz=np.array([v.co[:] for v in mesh.vertices])
z=xyz[:,2]; x=xyz[:,0]; y=xyz[:,1]
ids=[g.index for g in obj.vertex_groups if rig.data.bones.get(g.name) and rig.data.bones[g.name].use_deform]
names=[obj.vertex_groups[i].name for i in ids]
assert len(ids)==20
W=np.zeros((N,len(ids)))
for v in mesh.vertices:
 for g in v.groups:
  if g.group in ids: W[v.index,ids.index(g.group)]=g.weight
assert np.min(W.sum(axis=1))>.995
edge=np.array([e.vertices[:] for e in mesh.edges])
a,b=edge.T
lengths=np.linalg.norm(xyz[a]-xyz[b],axis=1)
# Inverse-length mesh graph averaging, never through the air between limbs.
i=np.concatenate([a,b]);j=np.concatenate([b,a])
coef=1/np.maximum(np.tile(lengths,2),.025)
den=np.bincount(i,weights=coef,minlength=N)
def smooth_mask(t): 
 t=np.clip(t,0,1);return t*t*(3-2*t)
# Distal paw controls are locked. Taper through ankle to avoid pad drift.
# Keep the neck join fixed where it meets the rigid head mesh.
mask=smooth_mask((z-.36)/.58)*smooth_mask((1.94-x)/.30)
# Main joint smoothing is intentionally broadest on scapular and hip transitions.
regions=np.maximum(np.exp(-((x-1.01)/.57)**2),np.exp(-((x+1.17)/.66)**2))
mask*=.22+.78*regions
active=mask>.001
def candidate(steps):
 A=W/ W.sum(axis=1)[:,None]
 for _ in range(steps):
  B=np.stack([np.bincount(i,weights=coef*A[j,k],minlength=N)/den for k in range(A.shape[1])],axis=1)
  A+=.66*mask[:,None]*(B-A)
 # Suppress tiny weights, always preserve original locked vertices exactly and normalize active rows.
 A[A<.0005]=0
 A/=A.sum(axis=1)[:,None]
 A[~active]=W[~active]
 return A
def write(A):
 verts=np.flatnonzero(active).tolist()
 for col,index in enumerate(ids):
  g=obj.vertex_groups[index]
  g.remove(verts)
  for v in verts:
   if A[v,col]>.00001:g.add([v],float(A[v,col]),'REPLACE')
 obj.data.update()
 bpy.context.view_layer.update()
def get_coords():
 dg=bpy.context.evaluated_depsgraph_get()
 ev=obj.evaluated_get(dg)
 assert len(ev.data.vertices)==N
 arr=np.empty(N*3,dtype=np.float32)
 ev.data.vertices.foreach_get('co',arr)
 return arr.reshape(N,3).astype(float)
frames=[1,165,183,220,270,341,380,440,597,931,957,1178,1519,1800]
# Focus QA on upper leg creases; evaluate edge stretch/compression in posed body coordinates.
em=(np.minimum(z[a],z[b])>.65)&(np.minimum(x[a],x[b])>-1.75)&(np.maximum(x[a],x[b])<1.68)&(np.maximum(regions[a],regions[b])>.55)
paw=np.flatnonzero(z<.35)
orig=s.frame_current
hair=[(m,m.show_viewport) for m in obj.modifiers if m.type=='PARTICLE_SYSTEM']
for m,_ in hair:m.show_viewport=False
def assess():
 err=[];p=[];vv=[]
 for f in frames:
  s.frame_set(f);bpy.context.view_layer.update()
  C=get_coords()
  p.append(C[paw].copy())
  de=np.linalg.norm(C[a]-C[b],axis=1)/lengths
  e=np.abs(np.log(np.maximum(de,1e-6)))
  err.extend(e[em]);vv.append([f,float(np.quantile(e[em],.95)),float(np.quantile(e[em],.99))])
 return {'mean_abs_log_edge_strain':float(np.mean(err)),'p95':float(np.quantile(err,.95)),'p99':float(np.quantile(err,.99)),'by_frame':vv},np.array(p)
if master:
 base,bp=assess()
 tests=[]
 for step in (6,12,20):
  Q=candidate(step);write(Q)
  m,p=assess()
  m['diffusion_steps']=step;m['max_locked_paw_displacement_BU']=float(np.max(np.linalg.norm(bp-p,axis=2)))
  tests.append(m);print('DIFFUSION',m,flush=True)
 # Minimize average deformation strain; do not sacrifice upper tail.
 good=[m for m in tests if m['p99']<=base['p99']*1.01 and m['max_locked_paw_displacement_BU']<1e-5]
 best=min(good,key=lambda m:m['p95']+.5*m['p99']) if good else None
 assert best and best['p95']<base['p95'],(base,tests)
 steps=best['diffusion_steps']
 Path('qa/selection.json').write_text(json.dumps({'baseline':base,'candidates':tests,'chosen_steps':steps,'chosen':best},indent=2))
else:
 steps=json.loads(Path('qa/selection.json').read_text())['chosen_steps'] if Path('qa/selection.json').is_file() else 20
A=candidate(steps);write(A)
if master:
 final,p=assess();assert np.max(np.linalg.norm(bp-p,axis=2))<1e-5
else: final={}
# Compare stored group data, leave procedural coat weights untouched.
delta=np.sum(np.abs(A-W),axis=1)
assert len(np.flatnonzero(delta>.005))>100
assert np.max(delta[~active])==0.
assert np.max(np.abs(A[active].sum(axis=1)-1))<1e-6
for m,v in hair:m.show_viewport=v
s.frame_set(orig)
obj['Cinema 04 | bind weights']='Graph-diffused, tapered across upper fore/hindquarter; all distal weights locked. Original surface and groom roots retained.'
obj['Cinema 04 | diffusion steps']=int(steps)
obj['Cinema 04 | changed weight rows']=int(np.sum(delta>.005))
rep={'mode':args[1],'steps':steps,'vertex_count':N,'changed_rows':int(np.sum(delta>.005)),'locked_rows':int(np.sum(~active)), 'max_locked_weight_delta':float(np.max(delta[~active])),'max_normalization_error_active':float(np.max(np.abs(A[active].sum(axis=1)-1))), 'max_L1_change':float(delta.max()),'topology_preserved':True,'final':final}
Path('qa/weights_'+args[1]+'.json').write_text(json.dumps(rep,indent=2))
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out.resolve()),compress=True)
print(rep)
