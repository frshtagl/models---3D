"""Cinema 19: create four editable pose-specific studio cameras and edge-free matte
floor; preserve original camera presets and the marked reusable dog collection.
No animation or dog geometry changes. Original master untouched.
Use Blender 3.6.23, input Library blend. Optional matched preview stills.
"""
import bpy,sys,json,os
import numpy as np
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
s=bpy.data.scenes['Cinema 08 | Cinematic Look Development'];bpy.context.window.scene=s
r=bpy.data.objects['Little Paws | canine rig'];col=next(c for c in bpy.data.collections if c.name.startswith('Little Paws •'))
neutral={p.name:p.matrix_basis.copy() for p in r.pose.bones}
old_action=r.animation_data.action if r.animation_data else None
floor=bpy.data.objects['Studio • deep petrol matte floor'];floor.scale.x*=12;floor.scale.y*=12
oldres=(s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage)
s.render.resolution_x=1600;s.render.resolution_y=1200;s.render.resolution_percentage=75
cameras=[]
qa={}
for label,action,direction in [('Attentive stand','Attentive stand',(1.0,-1.1,.55)),('Mid stride','Mid stride',(.14,-1.,.40)),('Playful bound','Playful bound',(.75,-1.,.55)),('Curious sniff','Curious sniff',(1.,.92,.55))]:
 for n,m in neutral.items():r.pose.bones[n].matrix_basis=m
 r.animation_data_create().action=bpy.data.actions['LP Pose | '+action];s.frame_set(1);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
 # Sample actual deformed surface vertices. Pad camera-plane extents for
 # the longest visible groom in this reusable stylized asset.
 pts=[]
 for o in col.all_objects:
  if o.type!='MESH' or o.hide_render:continue
  e=o.evaluated_get(dg);N=max(1,len(e.data.vertices)//2500)
  pts.extend(e.matrix_world@e.data.vertices[i].co for i in range(0,len(e.data.vertices),N))
 lo=Vector(tuple(min(p[i] for p in pts) for i in range(3)));hi=Vector(tuple(max(p[i] for p in pts) for i in range(3)))
 center=(lo+hi)/2;d=Vector(direction).normalized()
 c=bpy.data.cameras.new('Cinema 19 | '+label);cam=bpy.data.objects.new(c.name,c);s.collection.objects.link(cam)
 c.lens=70;c.dof.use_dof=False;cam['Pose action']='LP Pose | '+action;cam['Purpose']='Cinematic whole-animal still framing, requires paired editable pose action.'
 rot=(-d).to_track_quat('-Z','Y');right=rot@Vector((1,0,0));up=rot@Vector((0,1,0))
 # Add screen-space envelope around sampled actual skin vertices, not all
 # eight corners of large object-space boxes. Conservative .22 BU overdraw.
 pad=.23
 arr=np.asarray([tuple(p-center) for p in pts],dtype=np.float64)
 hr=arr@np.asarray(right);vu=arr@np.asarray(up);dz=arr@np.asarray(d)
 frame=c.view_frame(scene=s);fx=[v.x/(-v.z) for v in frame];fy=[v.y/(-v.z) for v in frame]
 xmin,xmax=min(fx),max(fx);ymin,ymax=min(fy),max(fy)
 def place(dist):
  depth=dist-dz
  if depth.min()<=0:return (-1,2,-1,2,float(depth.min()))
  xs0=((hr-pad)/depth-xmin)/(xmax-xmin);xs1=((hr+pad)/depth-xmin)/(xmax-xmin)
  ys0=((vu-pad)/depth-ymin)/(ymax-ymin);ys1=((vu+pad)/depth-ymin)/(ymax-ymin)
  return (float(xs0.min()),float(xs1.max()),float(ys0.min()),float(ys1.max()),float(depth.min()))
 low=5.;high=20.
 for _ in range(14):
  mid=(low+high)/2;a=place(mid)
  if min(a[0],a[2])>=.105 and max(a[1],a[3])<=.895 and a[4]>0:high=mid
  else:low=mid
 a=place(high);assert min(a[0],a[2])>=.104 and max(a[1],a[3])<=.896
 cam.location=center+d*high;cam.rotation_euler=rot.to_euler();bpy.context.view_layer.update()
 c.clip_end=1000;s.camera=cam;cameras.append(cam)
 qa[label]={'pose_action':action,'projected_padded_bounds':a[:4],'minimum_depth':a[4],'distance':high,'lens_mm':c.lens,'samples':len(pts),'proxy_pad_BU':pad}
s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage=oldres
r.animation_data.action=old_action
for n,m in neutral.items():r.pose.bones[n].matrix_basis=m
s.frame_set(1);bpy.context.view_layer.update();s.camera=cameras[0]
# Studio presets are 4:3 compositions; set 1600x1200 for ready-to-use look-development.
s.render.resolution_x=1600;s.render.resolution_y=1200;s.render.resolution_percentage=100
Path('qa/studio_camera_validation.json').write_text(json.dumps(qa,indent=2))
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(sys.argv[-1]).resolve()),compress=True)
