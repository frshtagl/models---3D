import bpy,sys,json,hashlib, numpy as np
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
s=bpy.data.scenes['Cinema 08 | Cinematic Look Development'];bpy.context.window.scene=s
h=bpy.data.objects['Cranium • crown, brow, cheeks and nasal bridge']
def sha(v):return hashlib.sha256(np.asarray(v,dtype=np.float32).tobytes()).hexdigest()
for ps in h.particle_systems:ps.settings.display_percentage=100
records={};arrays={}
for pose,blink,squint in [('open',0,0),('blink',1,0),('squint',0,.75)]:
 for lr in ('.L','.R'):
  k=bpy.data.objects['Upper eyelid • Blink key '+lr].data.shape_keys.key_blocks;k['Blink'].value=blink;k['Soft squint'].value=squint
 bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();eh=h.evaluated_get(dg)
 hair={ps.name:[tuple(eh.matrix_world@k.co) for p in ps.particles for k in p.hair_keys] for ps in eh.particle_systems}
 arrays.update({pose+'_'+n:np.asarray(p,dtype=np.float32) for n,p in hair.items()})
 out={'hair':{n:{'sha':sha(p),'keys':len(p)} for n,p in hair.items()}}
 for side in ('.L','.R'):
  eye=bpy.data.objects['Glazed amber canine eye '+side];ev=eye.evaluated_get(dg);inv=ev.matrix_world.inverted();bvh=BVHTree.FromObject(eye,dg)
  center=sum((v.co for v in ev.data.vertices),Vector())/len(ev.data.vertices)
  forward=Vector((.47,.86 if side=='.L' else -.86,.18)).normalized()
  near=[];inside=[]
  for p in (Vector(p) for pp in hair.values() for p in pp):
   p=inv@p
   if (p-center).length>.4:continue
   hit,n,i,d=bvh.find_nearest(p)
   if hit is None or (hit-center).dot(forward)<.015:continue
   near.append(d)
   if (p-hit).dot(n)<-.0001:inside.append(d)
  lid=bpy.data.objects['Upper eyelid • Blink key '+side].evaluated_get(dg)
  arrays[pose+'_lid'+side]=np.asarray([tuple(lid.matrix_world@v.co) for v in lid.data.vertices],dtype=np.float32)
  out[side]={'near':len(near),'min':min(near) if near else None,'intrusions':len(inside),'lid_hash':sha([tuple(lid.matrix_world@v.co) for v in lid.data.vertices])}
 records[pose]=out
Path('qa/face_regression_'+sys.argv[-1]+'.json').write_text(json.dumps(records,indent=2))
np.savez_compressed("qa/face_coords_"+sys.argv[-1]+".npz",**arrays)
print(records)
