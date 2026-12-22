"""Render stills only. Never output a video or change the saved asset."""
import bpy,sys,os
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
s=bpy.data.scenes['Cinema 08 | Cinematic Look Development'];bpy.context.window.scene=s
r=bpy.data.objects['Little Paws | canine rig']
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
if 'test' in args:s.render.resolution_percentage=45;s.cycles.samples=16
shots=[('hero','01 | Hero front three-quarter',None),('rear','02 | Rear three-quarter',None),('face','03 | Face macro',None),('stride','04 | Side silhouette','LP Pose | Mid stride')]
if 'test' in args:shots=shots[:1]
for name,cam,a in shots:
 s.camera=bpy.data.objects[cam]
 if a:
  r.animation_data_create().action=bpy.data.actions[a];s.frame_set(1);bpy.context.view_layer.update()
 s.render.filepath=os.path.abspath('preview/'+('test_' if 'test' in args else '')+name+'.png')
 # report point framing and ground contact where meaningful; render only still.
 print('SHOT',name,[(q,tuple(round(x,3) for x in world_to_camera_view(s,s.camera,r.matrix_world@r.pose.bones[q].head))) for q in ['Head','Tail.05','Plant F.L','Plant H.R']],flush=True)
 bpy.ops.render.render(write_still=True)
