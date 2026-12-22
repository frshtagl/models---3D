import bpy,sys,json,hashlib,numpy as np
from collections import Counter
from pathlib import Path
s=bpy.context.scene;rig=bpy.data.objects['Little Paws | canine rig'];tag=sys.argv[-1]
pads=sorted([o for o in bpy.data.objects if o.get('bind_role') in ('paw_pad','toe_pad','carpal_pad')],key=lambda o:o.name)
claws=sorted([o for o in bpy.data.objects if o.get('bind_role')=='claw'],key=lambda o:o.name)
assert len(pads)==22 and len(claws)==16
def bounds(o):return [list(map(float,[min(v.co[i] for v in o.data.vertices),max(v.co[i] for v in o.data.vertices)])) for i in range(3)]
def hash_coords(arr):return hashlib.sha256(np.asarray(arr,dtype=np.float32).tobytes()).hexdigest()
book={'pad_rest':{o.name:hash_coords([v.co[:] for v in o.data.vertices]) for o in pads},'claw_bounds':{},'claw_vertices':{},'pad_poses':{},'paw_rig':{}}
for o in claws+pads:
 e=Counter(tuple(sorted((p.vertices[i],p.vertices[(i+1)%len(p.vertices)]))) for p in o.data.polygons for i in range(len(p.vertices)))
 assert all(k==2 for k in e.values()),o.name
 assert len(o.vertex_groups)==1
 assert all(len(v.groups)==1 and v.groups[0].weight==1 for v in o.data.vertices),o.name
 if o in claws:
  book['claw_bounds'][o.name]=bounds(o);book['claw_vertices'][o.name]=len(o.data.vertices)
  if tag.startswith('after'):assert len(o.data.vertices)==992
 b=o.vertex_groups[0].name; assert b in rig.data.bones
 book['paw_rig'][o.name]=b
frames=[1] if 'asset' in tag else sorted(set([1,36,183,341,597,931,957,1178,1519,1800]+list(range(145,721,19))+list(range(867,982,13))+list(range(1379,1619,19))))
if len(frames)>1:
 for f in frames:
  s.frame_set(f);dg=bpy.context.evaluated_depsgraph_get()
  h=hashlib.sha256();low=100
  for o in pads:
   ev=o.evaluated_get(dg);M=ev.matrix_world
   P=np.asarray([(M@v.co)[:] for v in ev.data.vertices],dtype=np.float32)
   low=min(low,float(P[:,2].min()));h.update(P.tobytes())
  book['pad_poses'][f]={'sha':h.hexdigest(),'min_height_BU':low}
book['samples']=len(frames)
Path('qa/'+tag+'_contacts.json').write_text(json.dumps(book,indent=2))
print('verified closed surfaces and exact rigid deformation groups',len(pads),len(claws),'samples',len(frames))
