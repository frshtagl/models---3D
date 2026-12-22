"""Reopen and test real bound guide roots, morph followers, rendered fiber geometry."""
import bpy,sys,json,numpy as np
from pathlib import Path
from mathutils.bvhtree import BVHTree
from mathutils import Vector
tag=sys.argv[-1];master='master' in tag
s=bpy.context.scene
ears=[bpy.data.objects['Pendant ear • groom surface '+z] for z in ('.L','.R')]
fibers=[bpy.data.objects['Cinema 10 • soft front ear rim '+z] for z in ('.L','.R')]
proxies=[bpy.data.objects['Cinema 10 • hidden triangle pinna proxy '+z] for z in ('.L','.R')]
assert all(p.hide_render and p.hide_select for p in proxies)
for e,o,p in zip(ears,fibers,proxies):
 assert len(o.data.vertices)==4920 and len(o.data.edges)==4100
 assert o.modifiers[0].type=='SURFACE_DEFORM' and o.modifiers[0].target==p and o.modifiers[0].is_bound
 assert o.modifiers[1].type=='NODES' and len(p.particle_systems)==0
 assert len(e.data.vertices)==374 and len(e.particle_systems)==1
 assert len(p.data.shape_keys.animation_data.drivers)==2
 assert p.hide_viewport
# Confirm actual evaluated swept tubes and their propagated color attribute.
bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
counts=[]
for o in fibers:
 ev=o.evaluated_get(dg);me=ev.data
 assert len(me.vertices)==24600 and len(me.polygons)==20500,(len(me.vertices),len(me.polygons))
 assert me.attributes.get('Pinna rim fiber tone')
 counts.append({'vertices':len(me.vertices),'faces':len(me.polygons)})
 o.modifiers[1].show_viewport=False
report=[]
def audit(f,tag2):
 bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
 book={'frame':f,'pose':tag2,'sides':{}}
 for e,o,p in zip(ears,fibers,proxies):
  for n in ('Flop_Tip','Rim_Flutter'):assert abs(p.data.shape_keys.key_blocks[n].value-e.data.shape_keys.key_blocks[n].value)<1e-5
  eo=o.evaluated_get(dg);ee=e.evaluated_get(dg);inv=ee.matrix_world.inverted();M=inv@eo.matrix_world
  A=np.array([M@v.co for v in eo.data.vertices],dtype=float).reshape(820,6,3)
  assert np.isfinite(A).all()
  tree=BVHTree.FromObject(e,dg);dist=np.array([tree.find_nearest(Vector(x))[3] for x in A[:,0]])
  lengths=np.linalg.norm(A[:,-1]-A[:,0],axis=1)
  assert dist.max()<.008,(f,tag2,e.name,dist.max())
  # Eye clearance on exposed globe. Every guide key is tested, in head world space.
  side=e.name[-2:];eye=bpy.data.objects['Glazed amber canine eye '+side];eyee=eye.evaluated_get(dg);I=eyee.matrix_world.inverted();et=BVHTree.FromObject(eye,dg);F=I@eo.matrix_world
  center=sum((v.co for v in eyee.data.vertices),Vector())/len(eyee.data.vertices)
  forward=Vector((.47,.86 if side=='.L' else -.86,.18)).normalized()
  inside=0.;near=0
  for v in eo.data.vertices:
   x=F@v.co
   if (x-center).length>.35:continue
   hit,n,_,d=et.find_nearest(x)
   if hit is None or (hit-center).dot(forward)<.015:continue
   near+=1
   if (x-hit).dot(n)<-.0001:inside+=1
  assert inside==0,(e.name,f,inside)
  book['sides'][side]={'p95_root_separation_BU':float(np.quantile(dist,.95)),'max_root_separation_BU':float(dist.max()),'mean_fiber_length_BU':float(np.mean(lengths)),'exposed_eye_intrusions':inside,'near_eye_keys':near}
 report.append(book)
if master:
 for f in [1,183,341,597,931,957,1178,1519,1800]:
  s.frame_set(f);audit(f,'original animation')
else:
 for fl,ri in [(0,0),(1,0),(0,1),(.8,.5),(1,1),(0,0)]:
  for e in ears:
   e.data.shape_keys.key_blocks['Flop_Tip'].value=fl;e.data.shape_keys.key_blocks['Rim_Flutter'].value=ri
  audit(1,f'{fl}:{ri}')
for o in fibers:o.modifiers[1].show_viewport=True
Path('qa/'+tag+'_rim.json').write_text(json.dumps({'evaluated_fiber_counts':counts,'cases':report},indent=2))
print('Verified',len(report)*2,'bound ear cases; maximum root separation',max(v['max_root_separation_BU'] for r in report for v in r['sides'].values()))
