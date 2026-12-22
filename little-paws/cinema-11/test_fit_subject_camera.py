"""Synthetic regression test. Run blender -b --factory-startup --python test_fit_subject_camera.py."""
import bpy,sys
from pathlib import Path
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).parent))
from fit_subject_camera import *
sc=bpy.context.scene
for o in list(sc.objects):bpy.data.objects.remove(o,do_unlink=True)
bpy.ops.mesh.primitive_uv_sphere_add(location=(1,2,1))
subject=bpy.context.object;subject.scale=(1.7,.5,.8)
bpy.ops.object.camera_add()
camera=bpy.context.object;sc.camera=camera;camera.data.lens=48
cases=0
for size in ((1920,1080),(1080,1920),(1024,1024)):
 sc.render.resolution_x,sc.render.resolution_y=size
 for angle in ((1,-1,.4),(0,-1,1),(-1,.6,.2)):
  for margin in (.10,.17):
   bpy.context.view_layer.update()
   points=evaluated_bounds([subject],bpy.context.evaluated_depsgraph_get(),.1)
   target=bounds_center(points);direction=Vector(angle).normalized()
   d,q=fit_distance(sc,camera,points,target,direction,margin)
   camera.location=target+direction*d;camera.rotation_mode='QUATERNION';camera.rotation_quaternion=q
   bpy.context.view_layer.update()
   a,b,c,e,z=screen_extents(sc,camera,points)
   assert min(a,c)>=margin-1e-5 and max(b,e)<=1-margin+1e-5 and z>0, (size,angle,margin,a,b,c,e,z)
   cases+=1
print('PASS',cases,'landscape, portrait and square synthetic cases')
