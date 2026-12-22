"""Audit parent guide keys across neutral and four imported pose assets or master animation frames.
Transform exposed-globe test direction with the Head bone. This tests evaluated
parent guide keys, not rendered child interpolation. Distances in Blender units.
"""
import bpy,sys,json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from pathlib import Path
tag=sys.argv[-1];rig=bpy.data.objects['Little Paws | canine rig'];h=bpy.data.objects['Cranium • crown, brow, cheeks and nasal bridge']
for ps in h.particle_systems:ps.settings.display_percentage=100
out={}
def sample(name):
 bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();eh=h.evaluated_get(dg)
 m=rig.matrix_world@rig.pose.bones['Head'].matrix@rig.pose.bones['Head'].bone.matrix_local.inverted()@rig.matrix_world.inverted()
 hairs={ps.name:[(i,j,eh.matrix_world@k.co) for i,p in enumerate(ps.particles) for j,k in enumerate(p.hair_keys)] for ps in eh.particle_systems}
 info={}
 for side in ('.L','.R'):
  eye=bpy.data.objects['Glazed amber canine eye '+side];ev=eye.evaluated_get(dg);inv=ev.matrix_world.inverted();bvh=BVHTree.FromObject(eye,dg)
  center=sum((v.co for v in ev.data.vertices),Vector())/len(ev.data.vertices)
  forward=(inv.to_3x3()@m.to_3x3()@Vector((.47,.86 if side=='.L' else -.86,.18))).normalized()
  near=[];inside=[]
  for groom,points in hairs.items():
   for i,j,p in points:
    p=inv@p
    if (p-center).length>.4:continue
    hit,n,idx,d=bvh.find_nearest(p)
    if hit is None or (hit-center).dot(forward)<.015:continue
    near.append(d)
    if (p-hit).dot(n)<-.0001:inside.append([groom,i,j,d])
  info[side]={'near':len(near),'min_clearance':min(near) if near else None,'intrusions':inside,'total_keys':sum(len(p) for p in hairs.values())}
 out[name]=info
 print(name,{s:len(i['intrusions']) for s,i in info.items()},flush=True)
if 'master' in tag:
 # Sample several frames in all scenes where the shared rig is present.
 for s in bpy.data.scenes:
  if rig.name not in s.objects:continue
  bpy.context.window.scene=s
  for f in sorted(set([s.frame_start,(s.frame_start+s.frame_end)//2,s.frame_end])):
   s.frame_set(f);sample(s.name+' @ '+str(f))
else:
 s=bpy.data.scenes['Cinema 08 | Cinematic Look Development'];bpy.context.window.scene=s
 neutral={b.name:b.matrix_basis.copy() for b in rig.pose.bones}
 actions=[None]+sorted([a for a in bpy.data.actions if a.name.startswith('LP Pose | ')],key=lambda a:a.name)
 for a in actions:
  for k,M in neutral.items():rig.pose.bones[k].matrix_basis=M
  rig.animation_data_create().action=a;s.frame_set(1)
  for name,bl,sq in [('open',0,0),('blink',1,0),('squint',0,.75)]:
   for lr in ('.L','.R'):
    k=bpy.data.objects['Upper eyelid • Blink key '+lr].data.shape_keys.key_blocks;k['Blink'].value=bl;k['Soft squint'].value=sq
   sample((a.name if a else 'Neutral')+' / '+name)
Path('qa/pose_eye_'+tag+'.json').write_text(json.dumps(out,indent=2))
