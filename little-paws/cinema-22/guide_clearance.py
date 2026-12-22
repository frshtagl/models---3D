"""Compare native body parent hair guide lengths and sole/pad checks across seven poses."""
import bpy,sys,json,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from pathlib import Path
tag=sys.argv[-1];s=bpy.data.scenes['Cinema 08 | Cinematic Look Development'];bpy.context.window.scene=s
r=bpy.data.objects['Little Paws | canine rig'];o=bpy.data.objects['Puppy_Body_Skin']
p0=o.particle_systems['Continuous golden guard coat'];p0.settings.display_percentage=100
neutral={p.name:p.matrix_basis.copy() for p in r.pose.bones}
res={}
for a in [None]+sorted([x for x in bpy.data.actions if x.name.startswith('LP Pose | ')],key=lambda x:x.name):
 for k,M in neutral.items():r.pose.bones[k].matrix_basis=M
 r.animation_data_create().action=a;s.frame_set(1);bpy.context.view_layer.update()
 dg=bpy.context.evaluated_depsgraph_get();ev=o.evaluated_get(dg)
 ps=ev.particle_systems['Continuous golden guard coat']
 paws=[]
 for pad in [x for x in s.objects if x.get('bind_role') in ('paw_pad','toe_pad')]:
  pe=pad.evaluated_get(dg);P=pe.matrix_world;pts=[P@v.co for v in pe.data.vertices];lo=Vector(tuple(min(v[i] for v in pts) for i in range(3)));hi=Vector(tuple(max(v[i] for v in pts) for i in range(3)))
  paws.append((pad.name, BVHTree.FromObject(pad,dg),P.inverted(),lo,hi))
 out=[];viol=[];minimum=1e6
 for i,p in enumerate(ps.particles):
  pts=[ev.matrix_world@k.co for k in p.hair_keys]
  if not pts:continue
  length=sum((pts[j+1]-pts[j]).length for j in range(len(pts)-1))
  out.append([i,*(float(k) for k in pts[0]),length])
  for j,q in enumerate(pts[1:],1):
   minimum=min(minimum,q.z)
   for name,bvh,inv,lo,hi in paws:
    if any(q[k]<lo[k]-.001 or q[k]>hi[k]+.001 for k in range(3)):continue
    q2=inv@q;p2,n,idx,d=bvh.find_nearest(q2)
    if p2 is not None and (q2-p2).dot(n)<-.0001:viol.append([i,j,name,round(d,7)])
 name=a.name if a else 'neutral'
 print(name,len(out),len(viol),minimum,flush=True);res[name]={'guides':out,'pad_intrusions':viol,'min_key_z':minimum}
Path('qa/guard_guides_'+tag+'.json').write_text(json.dumps(res,separators=(',',':')))
