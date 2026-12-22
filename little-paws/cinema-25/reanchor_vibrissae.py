"""Re-anchor the existing 10 follicles and whiskers on the adjusted muzzle surface.
Preserve topology, pigment and original expression drivers. Project each shape
key's patch vertices onto the matching evaluated skin; shift strand as a whole."""
import bpy,sys,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
s=bpy.data.scenes['Cinema 08 | Cinematic Look Development'];bpy.context.window.scene=s
rig=bpy.data.objects['Little Paws | canine rig'];jaw=bpy.data.objects['Soft cream lip pads and lower muzzle']
recs=json.loads(Path('qa/asset_attachments.json').read_text());keys=['Gentle smile','Relaxed muzzle','Cheek fullness']
for state in ['Basis']+keys:
 for k in keys:jaw.data.shape_keys.key_blocks[k].value=1. if k==state else 0.
 bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
 targets={r['target'] for side,rr in recs.items() for r in rr}
 bb={k:(BVHTree.FromObject(bpy.data.objects[k],dg),bpy.data.objects[k].evaluated_get(dg).matrix_world.copy()) for k in targets}
 for side,rr in recs.items():
  pigment=bpy.data.objects['Cinema 17 • surface follicle pigment '+side];fib=bpy.data.objects['Cinema 17 • rooted tapered vibrissae '+side]
  P=pigment.matrix_world.copy();F=fib.matrix_world.copy();Pi=P.inverted();Fi=F.inverted()
  pk=pigment.data.shape_keys.key_blocks[state];fk=fib.data.shape_keys.key_blocks[state]
  for info in rr:
   bvh,M=bb[info['target']];I=M.inverted();beg=info['patch_center_index'];st=info['whisker_ring_index'];N=info['strand_sides'];nr=info['strand_rings']
   for j in range(beg,beg+61):
    world=P@pk.data[j].co;hit,n,_,dist=bvh.find_nearest(I@world)
    normal=(M.to_3x3()@n).normalized();pk.data[j].co=Pi@(M@hit+normal*.00048)
   world=F@(sum((fk.data[j].co for j in range(st,st+N)),Vector())/N)
   hit,n,_,dist=bvh.find_nearest(I@world);normal=(M.to_3x3()@n).normalized()
   shift=Fi.to_3x3()@(M@hit+normal*.001-world)
   for j in range(st,st+N*nr):fk.data[j].co+=shift
for k in keys:jaw.data.shape_keys.key_blocks[k].value=0.
bpy.context.view_layer.update()
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(sys.argv[-1]).resolve()),compress=True)
