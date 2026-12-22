"""Original procedural cycle assets; Blender 3.6.23.
Build from Cinema 23 reusable Library. The original 35-bone solver runs along
a synthetic straight +X path, never the original garden path. No private scenes
or source trajectory data are added. Periodic secondary tail motion and a
known cadence guarantee matching first/end states for cyclic motions.
"""
import bpy,sys,math,json,os
from pathlib import Path
from mathutils import Vector as V,Matrix
sys.path.insert(0,str(Path(__file__).resolve().parent))
import rig_cycle as R
r=bpy.data.objects['Little Paws | canine rig'];s=bpy.data.scenes['Cinema 08 | Cinematic Look Development'];bpy.context.window.scene=s
neutral={p.name:p.matrix_basis.copy() for p in r.pose.bones}
mods=[(m,m.show_viewport) for o in bpy.data.objects for m in o.modifiers if m.type=='PARTICLE_SYSTEM']
for m,v in mods:m.show_viewport=False
world=r.matrix_basis.copy();old=r.animation_data.action if r.animation_data else None
spec={b.name:(b.parent.name if b.parent else None,b.head_local.copy(),b.tail_local.copy(),b.use_deform) for b in r.data.bones}
assert len(spec)==35
# Speed is exactly consistent with the cadence of the existing solver.
# 24,14,10 frames per cycle at 30 FPS.
plans=[('Walk',24,2,False),('Trot',14,3,False),('Gallop',10,4,False),('Leap',10,6,True)]

realized={}
def fit_exact(name,h,t,custom=None):
 p=r.pose.bones[name];b=p.bone;rest=b.matrix_local
 v=t-h;axis=(b.tail_local-b.head_local).normalized()
 rot=custom if custom is not None else axis.rotation_difference(v.normalized()).to_matrix()
 M=(rot@rest.to_3x3()).to_4x4();M.translation=h
 if p.parent:
  P=realized.get(p.parent.name,p.parent.matrix)
  p.matrix_basis=b.convert_local_to_pose(M,rest,parent_matrix=P,parent_matrix_local=p.parent.bone.matrix_local,invert=True)
  calc=b.convert_local_to_pose(p.matrix_basis,rest,parent_matrix=P,parent_matrix_local=p.parent.bone.matrix_local)
 else:
  p.matrix_basis=b.convert_local_to_pose(M,rest,invert=True)
  calc=b.convert_local_to_pose(p.matrix_basis,rest)
 realized[name]=calc
 return max((calc.translation-h).length,(calc@V((0,b.length,0))-t).length)

def rebalance_limbs(jump_height=0.):
 bpy.context.view_layer.update()
 plans=[]
 for typ,base in [('F',['Shoulder','Forearm','Carpus','Fore paw']),('H',['Thigh','Crus','Hock','Hind paw'])]:
  for side in ['.L','.R']:
   ns=[q+side for q in base];pbs=[r.pose.bones[n] for n in ns]
   root=pbs[0].head.copy();foot=pbs[-1].head.copy();oldcarp=pbs[2].head.copy()
   # Paw rotation relative to its rest orientation, preserving pitch and yaw on contact.
   rot=pbs[-1].matrix.to_quaternion().to_matrix()@pbs[-1].bone.matrix_local.to_quaternion().to_matrix().inverted()
   lengths=[b.bone.length for b in pbs];plant=r.pose.bones['Plant '+typ+side].head.copy()
   grounded=plant.z<.003
   # A sustained single leap tucks the legs at the top rather than cycling a
   # normal gallop through the air. Smoothly enter and leave the pose.
   blend=float(os.environ.get('LP_TUCK_GAIN','0.60'))*R.ss((jump_height-.05)/.65) if not grounded else 0.
   if blend>0:
    tuck={('F','.L'):((-.19,.035,-1.05),(.36,0,.33),.55),('F','.R'):((-.40,-.04,-1.19),(.28,0,.40),.48),('H','.L'):((.80,.035,-1.10),(-.42,0,.52),.34),('H','.R'):((.65,-.04,-1.26),(-.37,0,.56),.26)}
    # Distances are object-local, original anatomical gathered-pose targets.
    off,d,pitch=tuck[(typ,side)]
    v=(oldcarp-foot).normalized()
    foot=foot.lerp(root+V(off),blend)
    oldcarp=foot+v.lerp(V(d).normalized(),blend).normalized()*lengths[2]
    rot=rot.to_quaternion().slerp(Matrix.Rotation(pitch,3,'Y').to_quaternion(),blend).to_matrix()
   plans.append((typ,side,ns,lengths,root,oldcarp,foot,rot,grounded))
 # Select a small vertical body offset only if a grounded paw is otherwise unreachable.
 lower=0.
 for typ,side,ns,l,root,oldcarp,foot,rot,grounded in plans:
  if not grounded:continue
  rmax=sum(l[:3])-.05;dx=(root.xy-foot.xy).length
  allowable=math.sqrt(max(.01,rmax*rmax-dx*dx))
  lower=max(lower,root.z-foot.z-allowable)
 lower=max(0.,lower)
 assert lower<.28,lower
 if lower:
  b=r.pose.bones['Pelvis'];M=b.matrix.copy();M.translation.z-=lower
  b.matrix_basis=b.bone.convert_local_to_pose(M,b.bone.matrix_local,parent_matrix=b.parent.matrix,parent_matrix_local=b.parent.bone.matrix_local,invert=True);bpy.context.view_layer.update()
 realized.clear();errs=[];shift_air=0.;shift_stance=0.
 for typ,side,names,l,_,oldcarp,foot,rot,grounded in plans:
  root=r.pose.bones[names[0]].head.copy();dist=(foot-root).length
  if dist>sum(l[:3])-.035+1e-5:
   assert not grounded,(typ,side,dist,lower)
   target=root+(foot-root).normalized()*(sum(l[:3])-.035)
   shift_air=max(shift_air,(target-foot).length);foot=target
  # Use original carpal direction, adjusted to a feasible position on the ankle sphere.
  olddir=(oldcarp-foot).normalized();u=(root-foot).normalized()
  D=(root-foot).length;maxD=l[0]+l[1]-.018;minD=abs(l[0]-l[1])+.018
  ct=max(-1.,min(1.,(D*D+l[2]*l[2]-maxD*maxD)/(2*D*l[2])))
  ctmax=max(-1.,min(1.,(D*D+l[2]*l[2]-minD*minD)/(2*D*l[2])))
  dot=olddir.dot(u);c=max(ct,min(ctmax,dot));ort=olddir-u*dot
  if ort.length<1e-6:ort=u.cross(V((0,1,0)))
  direction=u*c+ort.normalized()*math.sqrt(max(0,1-c*c))
  carpus=foot+direction*l[2]
  pole=V((-.98,0,-.1)) if typ=='F' else V((.98,0,-.10))
  knee,carp=R.two(root,carpus,l[0],l[1],pole)
  toe=foot+rot@(r.data.bones[names[-1]].tail_local-r.data.bones[names[-1]].head_local)
  for name,h,t in zip(names,[root,knee,carp,foot],[knee,carp,foot,toe]):
   errs.append(fit_exact(name,h,t,rot if name==names[-1] else None))
  # Plant indicator follows its actual solved pad anchor, not the prior procedural marker.
  g=foot-V((0,0,.23));fit_exact('Plant '+typ+side,g,g+V((.32,0,0)))
  if grounded:shift_stance=max(shift_stance,(realized[names[-1]].translation-foot).length)
 return {'max_joint_endpoint_error':max(errs),'body_lowering':lower,'airborne_target_shift':shift_air,'stance_target_shift':shift_stance}

reports={}
for kind,n,reps,jump in plans:
 speed=(30/n-.92)/.46
 R.velo=lambda t:V((speed,0,0))
 R.traj=lambda t:V((speed*t,0,0))
 R.yaw=lambda t:0.0
 def lift(t):
  if not jump or t<.35 or t>1.55:return 0.
  u=(t-.35)/1.20
  return .86*math.sin(math.pi*u)**1.19
 R.lift=lift
 a=bpy.data.actions.new(f'LP Motion | {kind} | In place');a.use_fake_user=True
 r.animation_data_create().action=None
 for p in r.pose.bones:p.rotation_mode='QUATERNION'
 total=n*reps;records=[];prev={};correction=[]
 for f in range(total+1):
  t=f/30.;phase=f/n
  R.setup_pose(r,spec,t,phase,clips=False,contact_table=None)
  correction.append(rebalance_limbs(lift(t) if jump else 0.))
  pvals={}
  for p in r.pose.bones:
   q=p.rotation_quaternion.copy()
   if p.name in prev and prev[p.name].dot(q)<0:q.negate()
   p.rotation_quaternion=q;prev[p.name]=q.copy()
   pvals[p.name]={'location':list(p.location),'rotation_quaternion':list(q),'scale':list(p.scale)}
  records.append(pvals)
 # Force exact period boundary equality for loops, not non-loop leap.
 if not jump:
  for i in range(n,total+1,n):
   for b in records[0]:
    v=records[0][b].copy();q=records[i][b]['rotation_quaternion']
    if sum(x*y for x,y in zip(q,v['rotation_quaternion']))<0:v['rotation_quaternion']=[-x for x in v['rotation_quaternion']]
    records[i][b]=v
 def create_action(a,travel):
  for name in spec:
   for chan in ('location','rotation_quaternion','scale'):
    for i in range(len(records[0][name][chan])):
     fc=a.fcurves.new(data_path=f'pose.bones["{name}"].{chan}',index=i,action_group=name)
     fc.keyframe_points.add(len(records));vals=[]
     for f,rec in enumerate(records):vals.extend([float(f+1),float(rec[name][chan][i])])
     fc.keyframe_points.foreach_set('co',vals)
     for k in fc.keyframe_points:k.interpolation='LINEAR'
     fc.update()
  if travel:
   for i in range(3):
    fc=a.fcurves.new(data_path='location',index=i,action_group='Straight root motion')
    fc.keyframe_points.insert(1,0).interpolation='LINEAR'
    fc.keyframe_points.insert(total+1,speed*total/30 if i==0 else 0).interpolation='LINEAR'
  if not jump:
   for fc in a.fcurves:
    mod=fc.modifiers.new('CYCLES')
    mode='REPEAT_OFFSET' if travel and fc.data_path=='location' and fc.array_index==0 else 'REPEAT'
    mod.mode_before=mode;mod.mode_after=mode
  a.asset_mark();a.asset_data.description=f'Original procedural {kind.lower()} in {"straight +X travel" if travel else "object-local in-place preview"}; 30 fps, {n} frames/stride, {speed:.4f} BU/s. {"Non-loop takeoff and landing." if jump else "Loop pose endpoints match; Cycles modifiers repeat bones, and forward X uses repeat-offset."}'
  for tag in ['Little Paws','Canine','Motion','Cinema 24',kind,'Root motion' if travel else 'In place']:a.asset_data.tags.new(tag)
  a['frames_per_stride']=n;a['clip_fps']=30;a['duration_frames']=total;a['speed_BU_s']=speed;a['forward_distance_BU']=speed*total/30;a['cyclic_pose']=not jump;a['travel']=travel
 create_action(a,False)
 b=bpy.data.actions.new(f'LP Motion | {kind} | Forward');b.use_fake_user=True;create_action(b,True)
 reports[kind]={'frames_per_stride':n,'strides':reps,'frames_including_terminal':total+1,'source_fps':30,'speed_BU_s':speed,'distance_BU':speed*total/30,'cyclic':not jump,'pose_actions':[a.name,b.name],'solver_correction_peak':{k:max(v[k] for v in correction) for k in correction[0]}}
 # restore rest before moving to next plan
 for k,M in neutral.items():r.pose.bones[k].matrix_basis=M
 r.matrix_basis=world
r.animation_data.action=old
for k,M in neutral.items():r.pose.bones[k].matrix_basis=M
r.matrix_basis=world
for m,v in mods:m.show_viewport=v
s.frame_set(1);bpy.context.view_layer.update()
if old is None:r.animation_data_clear()
Path('qa/motion_manifest.json').write_text(json.dumps(reports,indent=2))
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(sys.argv[-1]).resolve()),compress=True)
print(json.dumps(reports,indent=2))
