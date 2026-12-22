"""Verify morph-following follicle/whisker root proximity and strand surface clearance."""
import bpy,json,sys,math
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
tag=sys.argv[-1];rig=bpy.data.objects['Little Paws | canine rig'];jaw=bpy.data.objects['Soft cream lip pads and lower muzzle']
records=json.loads(Path('qa/'+('master' if 'master' in tag else 'asset')+'_attachments.json').read_text())
targets=[bpy.data.objects[n] for n in ('Cranium • crown, brow, cheeks and nasal bridge','Soft cream lip pads and lower muzzle','Dark sculpted canine nose leather')]
keys=['Gentle smile','Relaxed muzzle','Cheek fullness']
out={}
def sample(name):
 bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
 bb={o.name:(BVHTree.FromObject(o,dg),o.evaluated_get(dg).matrix_world) for o in targets}
 def dist(p,n):
  bv,M=bb[n];q=M.inverted()@p;hit,normal,i,d=bv.find_nearest(q)
  return d,(q-hit).dot(normal)
 info={}
 for side,rec in records.items():
  po=bpy.data.objects['Cinema 17 • surface follicle pigment '+side];fo=bpy.data.objects['Cinema 17 • rooted tapered vibrissae '+side]
  a=po.evaluated_get(dg);b=fo.evaluated_get(dg)
  p=[a.matrix_world@v.co for v in a.data.vertices];f=[b.matrix_world@v.co for v in b.data.vertices]
  assert len(p)==305 and len(f)==1640
  for n in keys:
   assert abs(fo.data.shape_keys.key_blocks[n].value-jaw.data.shape_keys.key_blocks[n].value)<1e-5
   assert abs(po.data.shape_keys.key_blocks[n].value-jaw.data.shape_keys.key_blocks[n].value)<1e-5
  for r in rec:
   idx=r['index'];tar=r['target'];start=r['whisker_ring_index'];sides=r['strand_sides'];rings=r['strand_rings'];center=p[r['patch_center_index']]
   centers=[sum(f[start+j*sides:start+(j+1)*sides],Vector())/sides for j in range(rings)]
   pd,ps=dist(center,tar);rd,rs=dist(centers[0],tar)
   # all decal vertices should lie close to the intended surface, and the root
   # must be close to its pigment centre in each expression/rig configuration.
   pds=[dist(q,tar) for q in p[r['patch_center_index']:r['patch_center_index']+61]]
   hidden=0;min_signed=1.;max_intrude=0.
   # root first segment may graze the skin. Other shaft centreline rings
   # must not penetrate any of three skin/nose meshes.
   for q in centers[2:]:
    for n in bb:
     d,si=dist(q,n);min_signed=min(min_signed,si)
     if si<-.00015:hidden+=1;max_intrude=max(max_intrude,-si)
   info[side+str(idx)]={'target':tar,'patch_center_BU':pd,'patch_max_BU':max(x[0] for x in pds),'root_BU':rd,'root_patch_sep_BU':(center-centers[0]).length,'max_shaft_intrusion_BU':max_intrude,'shaft_intrusions':hidden}
 out[name]=info
 print(name,'max root',max(v['root_BU'] for v in info.values()),'max patch',max(v['patch_max_BU'] for v in info.values()),'shaft intersections',sum(v['shaft_intrusions'] for v in info.values()),flush=True)
if 'master' in tag:
 for s in bpy.data.scenes:
  if rig.name not in s.objects:continue
  bpy.context.window.scene=s
  for f in sorted(set([s.frame_start,(s.frame_start+s.frame_end)//2,s.frame_end])):
   s.frame_set(f);sample(s.name+' @ '+str(f))
else:
 s=bpy.data.scenes['Cinema 08 | Cinematic Look Development'];bpy.context.window.scene=s
 neutral={b.name:b.matrix_basis.copy() for b in rig.pose.bones}
 for a in [None]+sorted([a for a in bpy.data.actions if a.name.startswith('LP Pose | ')],key=lambda a:a.name):
  for n,m in neutral.items():rig.pose.bones[n].matrix_basis=m
  rig.animation_data_create().action=a;s.frame_set(1)
  for name,vals in [('neutral',(0,0,0)),('smile',(1,0,0)),('relaxed',(0,1,0)),('full cheeks',(0,0,1)),('mixed',(.6,.4,.7))]:
   for k,v in zip(keys,vals):jaw.data.shape_keys.key_blocks[k].value=v
   sample((a.name if a else 'Neutral')+' / '+name)
Path('qa/vibrissa_'+tag+'.json').write_text(json.dumps(out,indent=2))
