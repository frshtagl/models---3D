import bpy,sys,json,math,numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from pathlib import Path
tag=sys.argv[-1];master='master' in tag
s=bpy.context.scene;rig=bpy.data.objects['Little Paws | canine rig']
jaw=bpy.data.objects['Soft cream lip pads and lower muzzle']
keys=jaw.data.shape_keys.key_blocks
names=['Gentle smile','Relaxed muzzle','Cheek fullness']
assert all(n in keys for n in names) and len(jaw.data.vertices)==252
assert len(jaw.particle_systems)==1
assert all(bpy.data.objects['Relaxed mouth line '+z].hide_render and bpy.data.objects['Relaxed mouth line '+z].hide_viewport for z in ('.L','.R'))
report={}
frames=[1,183,597,957,1178,1519] if master else [1]
combos=[(0,0,0),(1,0,0),(0,1,0),(0,0,1),(.5,.0,.5),(.15,.6,.25)]
for f in frames:
 s.frame_set(f)
 for c in combos:
  for n,v in zip(names,c):keys[n].value=v
  bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();ej=jaw.evaluated_get(dg);inv=ej.matrix_world.inverted();tree=BVHTree.FromObject(jaw,dg)
  case={}
  for side in ('.L','.R'):
   o=bpy.data.objects['Cinema 09 • surface lip seam '+side];assert len(o.data.vertices)==847 and len(o.data.polygons)==720
   assert len(o.data.shape_keys.animation_data.drivers)==3
   for n,v in zip(names,c):assert abs(o.data.shape_keys.key_blocks[n].value-v)<1e-5,(n,v)
   ev=o.evaluated_get(dg);M=inv@ev.matrix_world;P=[M@v.co for v in ev.data.vertices];D=[tree.find_nearest(v)[3] for v in P]
   assert min(D)>.00030 and max(D)<.0013,(f,c,side,min(D),max(D))
   end=P[-4];case[side]={'mean_contact_gap_BU':float(np.mean(D)),'max_gap_BU':float(max(D)),'corner_position':list(end)}
  report[str(f)+'/'+','.join(map(str,c))]=case
 # Check positive/negative visual corner shifts in jaw-local coordinates. The
 # exact amount varies with projection and existing head pose.
 r0=report[str(f)+'/0,0,0'];r1=report[str(f)+'/1,0,0'];r2=report[str(f)+'/0,1,0']
 for side in ('.L','.R'):
  p0=Vector(r0[side]['corner_position']);p1=Vector(r1[side]['corner_position']);p2=Vector(r2[side]['corner_position'])
  assert (p1-p0).length>.006 and (p2-p0).length>.005,(f,side,p0,p1,p2)
for n in names:keys[n].value=0
bpy.context.view_layer.update()
Path('qa/'+tag+'_muzzle.json').write_text(json.dumps(report,indent=2))
print('lip driver/contact tests',len(frames)*len(combos)*2,'surface cases; original muzzle cage and groom intact')
