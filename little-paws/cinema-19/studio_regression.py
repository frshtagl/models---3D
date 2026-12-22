import bpy,json,math
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
s=bpy.data.scenes['Cinema 08 | Cinematic Look Development'];bpy.context.window.scene=s
r=bpy.data.objects['Little Paws | canine rig'];col=next(c for c in bpy.data.collections if c.name.startswith('Little Paws •'))
neutral={p.name:p.matrix_basis.copy() for p in r.pose.bones}
report={}
assert (s.render.resolution_x,s.render.resolution_y)==(1600,1200)
for n in ('01 | Hero front three-quarter','02 | Rear three-quarter','03 | Face macro','04 | Side silhouette'):assert bpy.data.objects[n].name in s.objects
for name in ('Attentive stand','Mid stride','Playful bound','Curious sniff'):
 for n,m in neutral.items():r.pose.bones[n].matrix_basis=m
 r.animation_data_create().action=bpy.data.actions['LP Pose | '+name];s.frame_set(1);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
 cam=bpy.data.objects['Cinema 19 | '+name];mat=cam.matrix_world.to_quaternion();right=mat@Vector((1,0,0));up=mat@Vector((0,1,0));pad=.23
 pts=[]
 for o in col.all_objects:
  if o.type!='MESH' or o.hide_render:continue
  e=o.evaluated_get(dg);N=max(1,len(e.data.vertices)//100)
  pts.extend(e.matrix_world@e.data.vertices[i].co for i in range(0,len(e.data.vertices),N))
 proj=[world_to_camera_view(s,cam,p+off) for p in pts for off in (pad*right+pad*up,-pad*right+pad*up,pad*right-pad*up,-pad*right-pad*up)]
 bound=[min(p.x for p in proj),max(p.x for p in proj),min(p.y for p in proj),max(p.y for p in proj)];assert min(bound[0],bound[2])>.095 and max(bound[1],bound[3])<.905 and min(p.z for p in proj)>0
 report[name]={'sampled_vertices':len(pts),'actual_projection_padded_bounds':bound,'minimum_depth':min(p.z for p in proj)}
Path('qa/studio_regression.json').write_text(json.dumps(report,indent=2))
