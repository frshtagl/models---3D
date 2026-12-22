"""Render four saved Cinema 19 camera/pose pairs, stills only."""
import bpy,os,json
from pathlib import Path
s=bpy.data.scenes['Cinema 08 | Cinematic Look Development'];bpy.context.window.scene=s
r=bpy.data.objects['Little Paws | canine rig'];neutral={p.name:p.matrix_basis.copy() for p in r.pose.bones}
s.cycles.samples=40;s.cycles.adaptive_threshold=.045;s.render.resolution_x=1600;s.render.resolution_y=1200;s.render.resolution_percentage=75;s.render.use_motion_blur=False;s.render.image_settings.file_format='PNG'
for name,act in [('Attentive','Attentive stand'),('Midstride','Mid stride'),('Bound','Playful bound'),('Sniff','Curious sniff')]:
 for n,m in neutral.items():r.pose.bones[n].matrix_basis=m
 r.animation_data_create().action=bpy.data.actions['LP Pose | '+act];s.frame_set(1)
 s.camera=bpy.data.objects['Cinema 19 | '+act];bpy.context.view_layer.update()
 s.render.filepath=os.path.abspath('preview/after_'+name+'.png');bpy.ops.render.render(write_still=True)
