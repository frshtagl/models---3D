"""Original static action-pose refinement for Little Paws, Blender 3.6.23.
Uses three object-local seed pose sets and anatomical two-bone solve with
original bone lengths. New assets only. No master animation or rig changes.
Usage: blender -b Cinema19.blend --python build_action_poses.py -- Cinema20.blend
"""
import bpy,sys,math,json
import numpy as np
from pathlib import Path
from mathutils import Vector,Matrix,Quaternion
s=bpy.data.scenes['Cinema 08 | Cinematic Look Development'];bpy.context.window.scene=s
r=bpy.data.objects['Little Paws | canine rig'];col=next(c for c in bpy.data.collections if c.name.startswith('Little Paws •'))
seeds=json.loads(Path('action_seeds.json').read_text())['poses']
old=json.loads(Path('pose_samples_base.json').read_text());out=dict(old['poses'])
neutral={p.name:p.matrix_basis.copy() for p in r.pose.bones}
old_action=r.animation_data.action if r.animation_data else None
chains={'F':['Shoulder','Forearm','Carpus','Fore paw'],'H':['Thigh','Crus','Hock','Hind paw']}
report={}
def pose_dict():
 bag={}
 for p in r.pose.bones:
  loc,rot,sca=p.matrix_basis.decompose()
  bag[p.name]={'location':[float(x) for x in loc],'rotation_quaternion':[float(x) for x in rot],'scale':[float(x) for x in sca]}
 return bag
def apply(d):
 r.animation_data_create().action=None
 for p in r.pose.bones:
  v=d[p.name];p.rotation_mode='QUATERNION';p.location=v['location'];p.rotation_quaternion=v['rotation_quaternion'];p.scale=v['scale']
 bpy.context.view_layer.update()
def fit(n,h,t,rotation=None):
 pb=r.pose.bones[n];b=pb.bone;rest=b.matrix_local
 diff=t-h;base=(b.tail_local-b.head_local).normalized()
 rot=rotation if rotation is not None else base.rotation_difference(diff.normalized()).to_matrix()
 mm=(rot@rest.to_3x3()).to_4x4()@Matrix.Diagonal((1.,diff.length/b.length,1.,1.));mm.translation=h
 if pb.parent:pb.matrix_basis=b.convert_local_to_pose(mm,rest,parent_matrix=pb.parent.matrix,parent_matrix_local=pb.parent.bone.matrix_local,invert=True)
 else:pb.matrix_basis=b.convert_local_to_pose(mm,rest,invert=True)
 bpy.context.view_layer.update()
 return (pb.head-h).length,(pb.tail-t).length
def two(a,end,l1,l2,pole):
 q=end-a;dist=q.length
 assert abs(l1-l2)+.025<dist<l1+l2-.025,('two-bone reach',dist,l1,l2)
 u=q.normalized();v=(pole-u*u.dot(pole)).normalized()
 m=(l1*l1-l2*l2+dist*dist)/(2*dist);z=math.sqrt(max(0,l1*l1-m*m))
 return a+u*m+v*z
def leg(kind,side,foot_offset,distal_dir,pitch):
 names=[n+side for n in chains[kind]];bones=[r.pose.bones[n] for n in names]
 shoulder=bones[0].head.copy();foot=shoulder+Vector(foot_offset)
 l1,l2,l3,l4=[b.bone.length for b in bones];carpus=foot+Vector(distal_dir).normalized()*l3
 pole=Vector((-.98,0,-.1)) if kind=='F' else Vector((.98,0,-.1))
 knee=two(shoulder,carpus,l1,l2,pole)
 pawrot=Matrix.Rotation(pitch,3,'Y');d=(bones[-1].bone.tail_local-bones[-1].bone.head_local).normalized()
 toe=foot+pawrot@d*l4
 errs=[]
 for n,h,t in zip(names,[shoulder,knee,carpus,foot],[knee,carpus,foot,toe]):errs.extend(fit(n,h,t,pawrot if n==names[-1] else None))
 plant=foot-Vector((0,0,.23));fit('Plant '+kind+side,plant,plant+Vector((.32,0,0)))
 assert max(errs)<.0012,max(errs)
 return {'target_foot_relative':foot_offset,'bone_length_error':max(abs((r.pose.bones[n].tail-r.pose.bones[n].head).length-r.pose.bones[n].bone.length) for n in names),'position_error':max(errs)}
# Select stronger asymmetrical swing and two truly distinct aerial silhouettes.
# The original torso, head, tail and ear transforms are inherited from seeds.
plans={
 'Trot diagonal reach':{
  ('F','.L'):((.47,.03,None),(-.08,0,.48),0.0),
  ('H','.R'):((-.23,-.03,None),(-.064,0,.67),0.0),
  ('F','.R'):((-.28,-.025,-1.71),(.16,0,.46),.28),
  ('H','.L'):((.32,.025,-1.68),(-.18,0,.64),.24)},
 'Gallop extended suspension':{
  ('F','.L'):((1.12,.025,-1.28),(-.29,0,.40),.30),
  ('F','.R'):((.93,-.035,-1.45),(-.24,0,.43),.22),
  ('H','.L'):((-1.05,.025,-1.24),(.40,0,.54),.34),
  ('H','.R'):((-.86,-.035,-1.42),(.35,0,.57),.26)},
 'Gathered leap':{
  ('F','.L'):((-.19,.035,-1.05),(.36,0,.33),.55),
  ('F','.R'):((-.40,-.04,-1.19),(.28,0,.40),.48),
  ('H','.L'):((.80,.035,-1.10),(-.42,0,.52),.34),
  ('H','.R'):((.65,-.04,-1.26),(-.37,0,.56),.26)}
}
def new_action(name,d):
 a=bpy.data.actions.new('LP Pose | '+name);a.use_fake_user=True
 for n,v in d.items():
  for chan in ['location','rotation_quaternion','scale']:
   for i,val in enumerate(v[chan]):
    f=a.fcurves.new(data_path=f'pose.bones["{n}"].{chan}',index=i,action_group=n)
    f.keyframe_points.insert(1,val).interpolation='CONSTANT'
 a.asset_mark();a.asset_data.description='Static original canine action pose, 35 bones, one frame; editable on the Little Paws rig.'
 for t in ('Little Paws','Canine','Action pose','Cinema 20'):a.asset_data.tags.new(t)
 return a
# Camera fitting follows the same 4:3 camera-plane envelope as Cinema19.
def camera(name,direction):
 bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();pts=[]
 for o in col.all_objects:
  if o.type!='MESH' or o.hide_render:continue
  e=o.evaluated_get(dg);N=max(1,len(e.data.vertices)//2200)
  pts.extend(e.matrix_world@e.data.vertices[i].co for i in range(0,len(e.data.vertices),N))
 lo=Vector(tuple(min(v[i] for v in pts) for i in range(3)));hi=Vector(tuple(max(v[i] for v in pts) for i in range(3)))
 center=(lo+hi)/2;d=Vector(direction).normalized();rota=(-d).to_track_quat('-Z','Y')
 right=rota@Vector((1,0,0));up=rota@Vector((0,1,0));pad=.25
 c=bpy.data.cameras.new('Cinema 20 | '+name);cam=bpy.data.objects.new(c.name,c);s.collection.objects.link(cam);c.lens=68;c.dof.use_dof=False;c.clip_end=1000;cam['Pose action']='LP Pose | '+name
 arr=np.asarray([tuple(p-center) for p in pts]);hr=arr@np.asarray(right);vu=arr@np.asarray(up);dz=arr@np.asarray(d)
 fr=c.view_frame(scene=s);fx=[v.x/-v.z for v in fr];fy=[v.y/-v.z for v in fr];xl,xh=min(fx),max(fx);yl,yh=min(fy),max(fy)
 def bound(dist):
  depth=dist-dz
  if depth.min()<=0:return (-1,2,-1,2)
  return (float((((hr-pad)/depth-xl)/(xh-xl)).min()),float((((hr+pad)/depth-xl)/(xh-xl)).max()),float((((vu-pad)/depth-yl)/(yh-yl)).min()),float((((vu+pad)/depth-yl)/(yh-yl)).max()))
 lo,hi=6.,24.
 for _ in range(16):
  mid=(lo+hi)/2;b=bound(mid)
  if min(b[0],b[2])>=.105 and max(b[1],b[3])<=.895:hi=mid
  else:lo=mid
 b=bound(hi);assert min(b[0],b[2])>=.104 and max(b[1],b[3])<=.896
 cam.location=center+d*hi;cam.rotation_euler=rota.to_euler();bpy.context.view_layer.update()
 return {'bounds':b,'samples':len(pts),'distance':hi}
for name,plan in plans.items():
 apply(seeds[name]);rr={}
 if name=='Trot diagonal reach':
  root=r.pose.bones['Root'];offset=Vector((0,0,-.13));fit('Root',root.head+offset,root.tail+offset)
 for (kind,side),(foot,distal,pitch) in plan.items():
  if foot[2] is None:foot=(foot[0],foot[1],.23-r.pose.bones[chains[kind][0]+side].head.z)
  rr[kind+side]=leg(kind,side,foot,distal,pitch)
 out[name]=pose_dict();a=new_action(name,out[name])
 report[name]={'modified_limbs':rr,'camera':camera(name,(.34,-1,.36) if name!='Gathered leap' else (.58,-1,.38))}
# Restore original default, no pose linked.
r.animation_data.action=old_action
for n,m in neutral.items():r.pose.bones[n].matrix_basis=m
s.frame_set(1);bpy.context.view_layer.update()
Path('pose_samples.json').write_text(json.dumps({'format':old['format'],'poses':out},indent=2))
Path('qa/pose_build.json').write_text(json.dumps(report,indent=2))
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(sys.argv[-1]).resolve()),compress=True)
