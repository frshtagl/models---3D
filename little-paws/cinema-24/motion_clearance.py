"""Check distinct paw meshes/pads for inter-limb intersections at every in-place motion frame."""
import bpy,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
s=bpy.data.scenes['Cinema 08 | Cinematic Look Development'];bpy.context.window.scene=s
r=bpy.data.objects['Little Paws | canine rig']
for o in s.objects:
 for m in o.modifiers:
  if m.type=='PARTICLE_SYSTEM':m.show_viewport=False
keys=['F.L','F.R','H.L','H.R']
paws={k:[o for o in s.objects if o.get('limb')==('fore' if k[0]=='F' else 'hind') and o.get('side')==k[-1] and o.get('bind_role') in ('paw_pad','toe_pad') and 'carpal' not in o.name.lower()] for k in keys}
out={}
for a in [a for a in bpy.data.actions if a.name.startswith('LP Motion | ') and a.name.endswith('In place')]:
 r.animation_data_create().action=a
 mind=float('inf');minbbox=float('inf');inter=[]
 for f in range(1,int(a['duration_frames'])+2):
  s.frame_set(f);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();samples={}
  for k,obs in paws.items():
   verts=[];faces=[]
   for o in obs:
    e=o.evaluated_get(dg);n=len(verts);verts.extend(e.matrix_world@v.co for v in e.data.vertices);faces.extend([tuple(n+j for j in p.vertices) for p in e.data.polygons])
   lo=Vector(tuple(min(v[i] for v in verts) for i in range(3)));hi=Vector(tuple(max(v[i] for v in verts) for i in range(3)))
   samples[k]=(verts,faces,lo,hi)
  for i,k in enumerate(keys):
   for l in keys[i+1:]:
    n='Fore' if k[0]=='F' else 'Hind';p='Fore' if l[0]=='F' else 'Hind'
    mind=min(mind,(r.pose.bones[n+' paw.'+k[-1]].head-r.pose.bones[p+' paw.'+l[-1]].head).length)
    x,y=samples[k],samples[l];gap=max(max(x[2][j]-y[3][j],y[2][j]-x[3][j]) for j in range(3));minbbox=min(minbbox,gap)
    if gap>0:continue
    t1=BVHTree.FromPolygons(x[0],x[1]);t2=BVHTree.FromPolygons(y[0],y[1])
    overlaps=t1.overlap(t2)
    if overlaps:inter.append([f,k,l,len(overlaps)])
 out[a.name]={'minimum_paw_head_distance_BU':mind,'minimum_pad_AABB_axis_separation_BU':minbbox,'detected_surface_intersections':inter}
 print(a.name,out[a.name],flush=True)
Path('qa/motion_clearance.json').write_text(json.dumps(out,indent=2))
