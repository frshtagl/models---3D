import bpy,json
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from pathlib import Path
head=bpy.data.objects['Cranium • crown, brow, cheeks and nasal bridge']
for ps in head.particle_systems:
 if ps.name.startswith('Cinema 07'):ps.settings.display_percentage=100
bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
eh=head.evaluated_get(dg);ps=next(x for x in eh.particle_systems if x.name.startswith('Cinema 07'))
points=[eh.matrix_world@k.co for p in ps.particles for k in p.hair_keys]
out={}
for side in ('.L','.R'):
 eye=bpy.data.objects['Glazed amber canine eye '+side];ev=eye.evaluated_get(dg);inv=ev.matrix_world.inverted();bvh=BVHTree.FromObject(eye,dg)
 # Only consider points within the front exposed part (surface normal test against aperture-facing direction).
 center=sum((v.co for v in ev.data.vertices),Vector())/len(ev.data.vertices)
 forward=Vector((.47, .86 if side=='.L' else -.86,.18)).normalized()
 near=[];inside=[]
 for p in points:
  p=inv@p
  if (p-center).length>.4:continue
  hit,n,i,d=bvh.find_nearest(p)
  if hit is None or (hit-center).dot(forward)<.015:continue
  near.append(d)
  if (p-hit).dot(n)<-.0001:inside.append(d)
 out[side]={'near_exposed_surface_key_samples':len(near),'minimum_clearance_BU':min(near) if near else None,'inside_exposed_globe_keys':len(inside),'maximum_intrusion_BU':max(inside) if inside else None}
print(out)
Path('qa/eye_guide_clearance.json').write_text(json.dumps(out,indent=2))
