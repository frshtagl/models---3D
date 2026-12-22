"""Reopen factory-empty file and append the new 8 motion assets plus Little Paws character."""
import bpy,math,json
from pathlib import Path
bpy.ops.wm.read_factory_settings(use_empty=True)
p=str(Path('Little_Paws_Cinema_24_Library.blend').resolve())
with bpy.data.libraries.load(p,link=False) as (src,dst):
 dst.collections=[n for n in src.collections if n.startswith('Little Paws •')]
 dst.actions=[n for n in src.actions if n.startswith('LP Motion | ')]
assert len(dst.collections)==1 and len(dst.actions)==8
s=bpy.context.scene;s.collection.children.link(dst.collections[0]);s.render.fps=30
r=bpy.data.objects['Little Paws | canine rig'];assert len(r.data.bones)==35
neutral={p.name:p.matrix_basis.copy() for p in r.pose.bones};world=r.matrix_basis.copy()
out={}
for a in dst.actions:
 r.animation_data_create().action=None;r.matrix_basis=world
 for k,M in neutral.items():r.pose.bones[k].matrix_basis=M
 r.animation_data.action=a;assert a.asset_data and a.use_fake_user
 assert len(a.fcurves)==(353 if a['travel'] else 350),len(a.fcurves)
 n=a['duration_frames'];assert a.frame_range[:]==(1.,n+1.)
 poses=[]
 for fr in [1,1+n//2,n+1]:
  s.frame_set(fr);bpy.context.view_layer.update()
  assert all(math.isfinite(x) for p in r.pose.bones for row in p.matrix for x in row)
  origin=r.matrix_world.translation.x
  expect=(fr-1)*a['speed_BU_s']/30 if a['travel'] else 0.
  assert abs(origin-expect)<1e-5,(a.name,origin,expect)
  poses.append({'frame':fr,'root_x_BU':origin})
 out[a.name]={'fcurves':len(a.fcurves),'asset_marked':True,'sampled_root_motion':poses}
assert len([ps for o in dst.collections[0].all_objects for ps in o.particle_systems])==12
assert not [o for o in bpy.data.objects if o.type in ('CAMERA','LIGHT')]
Path('qa/APPEND_MOTION_QA.json').write_text(json.dumps(out,indent=2))
print('Verified all 8 imported motions and 12 native hair systems')
