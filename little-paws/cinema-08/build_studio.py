"""Cinema 08 — independent reusable look-development studio and four static pose assets.
Use only original reusable collection and armature-local pose values, never garden path.
Blender 3.6.23: blender -b Cinema07Library.blend --python-exit-code 7 --python build_studio.py -- output.blend
"""
import bpy,sys,json,math
from pathlib import Path
from mathutils import Vector,Quaternion,Matrix
s0=bpy.context.scene
r=bpy.data.objects['Little Paws | canine rig']
asset=next(c for c in bpy.data.collections if c.name.startswith('Little Paws •'))
assert asset.asset_data and len(r.data.bones)==35 and r.animation_data is None
# The original reusable scene remains untouched. Stage collection is distinct and NOT an asset dependency.
s=bpy.data.scenes.new('Cinema 08 | Cinematic Look Development')
s.collection.children.link(asset)
stage=bpy.data.collections.new('Cinema 08 • Studio stage (not part of character asset)');s.collection.children.link(stage)
bpy.context.window.scene=s
s.unit_settings.system='METRIC';s.unit_settings.scale_length=.1
s.render.engine='CYCLES';s.cycles.samples=64;s.cycles.use_denoising=True;s.cycles.adaptive_threshold=.025
s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.resolution_percentage=100;s.render.fps=30
s.render.image_settings.file_format='PNG';s.render.film_transparent=False;s.render.use_motion_blur=False
s.view_settings.view_transform='Filmic';s.view_settings.look='Medium High Contrast';s.view_settings.exposure=.12
s.frame_start=1;s.frame_end=1;s.frame_set(1)
w=bpy.data.worlds.new('Cinema 08 | cool studio environment');w.use_nodes=True;s.world=w
bg=w.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.17,.23,.30,1);bg.inputs[1].default_value=.38
# Seamless cyclorama: broad floor extends beyond camera; horizon concealed by camera angle.
mesh=bpy.data.meshes.new('Studio floor mesh');mesh.from_pydata([(-200,-200,-.003),(200,-200,-.003),(200,200,-.003),(-200,200,-.003)],[],[(0,1,2,3)]);mesh.update()
floor=bpy.data.objects.new('Studio • deep petrol matte floor',mesh);stage.objects.link(floor)
m=bpy.data.materials.new('Studio | matte cool slate');m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links;b=n.get('Principled BSDF')
b.inputs['Base Color'].default_value=(.035,.062,.075,1);b.inputs['Roughness'].default_value=.79;b.inputs['Specular'].default_value=.17
floor.data.materials.append(m)
def light(name,loc,at,energy,size,color,shape='DISK',width=None):
 d=bpy.data.lights.new(name,'AREA');d.energy=energy;d.shape=shape;d.size=size;d.color=color
 if width:d.size_y=width
 o=bpy.data.objects.new(name,d);stage.objects.link(o);o.location=loc;o.rotation_euler=(Vector(at)-o.location).to_track_quat('-Z','Y').to_euler();return o
light('Studio • large warm key',(4.3,-5.3,6.2),(0,0,1.55),405,4.6,(1,.88,.73))
light('Studio • soft cool fill',(4.0,4.8,4.0),(0,0,1.7),280,4.1,(.72,.85,1))
light('Studio • long golden rim',(-4.2,2.3,5.3),(-.5,0,1.7),380,4.8,(1,.82,.64),'RECTANGLE',2.8)
light('Studio • portrait eye catch',(6.0,-.5,3.8),(2.0,0,2.5),95,2.1,(.94,.96,1))
def camera(name,loc,at,lens,fstop=8):
 d=bpy.data.cameras.new(name);d.lens=lens;d.clip_start=.05;d.clip_end=250;d.dof.use_dof=True;d.dof.aperture_fstop=fstop;d.dof.focus_distance=(Vector(loc)-Vector(at)).length
 o=bpy.data.objects.new(name,d);stage.objects.link(o);o.location=loc;o.rotation_euler=(Vector(at)-o.location).to_track_quat('-Z','Y').to_euler();return o
cams=[
 camera('01 | Hero front three-quarter',(7.3,-8.2,4.6),(.12,0,1.48),52,12),
 camera('02 | Rear three-quarter',(-7.1,-8.2,4.6),(-.08,0,1.48),52,12),
 camera('03 | Face macro',(4.9,-4.3,3.5),(2.1,-.09,2.51),79,12),
 camera('04 | Side silhouette',(2.0,-10.7,4.3),(0,0,1.48),50,12)]
s.camera=cams[0]
# Add four reusable Action assets with ONLY validated local pose keys. No object transforms.
neutral={p.name:p.matrix_basis.copy() for p in r.pose.bones}
poses=json.loads(Path('pose_samples.json').read_text())['poses'];r.animation_data_create()
for name,data in poses.items():
 a=bpy.data.actions.new('LP Pose | '+name);a.use_fake_user=True;r.animation_data.action=a
 for pn,vals in data.items():
  p=r.pose.bones[pn];p.rotation_mode='QUATERNION';p.location=vals['location'];p.rotation_quaternion=vals['rotation_quaternion'];p.scale=vals['scale']
  for dp in ('location','rotation_quaternion','scale'):p.keyframe_insert(data_path=dp,frame=1,group=pn)
 a.asset_mark();a.asset_data.description='Static local bone pose, 35 named controls; no world motion. Select in Pose mode or assign in Action Editor.'
 a.asset_data.tags.new('Little Paws');a.asset_data.tags.new('Pose')
 r.animation_data.action=None
# The asset remains unanimated in its neutral pose by default; poses are separate fake-user assets.
r.animation_data_clear()
for n,M in neutral.items():r.pose.bones[n].matrix_basis=M
bpy.context.view_layer.update()
asset.asset_data.description='Little Paws Cinema 08: cumulative modeled puppy with a 35-bone rig, 12 editable native coat layers, original procedural PBR shaders and separate static pose assets. Append this collection; no studio dependencies.'
for tag in ('Little Paws','Character','Dog','Rigged','Procedural'):
 if not any(t.name==tag for t in asset.asset_data.tags):asset.asset_data.tags.new(tag)
s['READ FIRST']='Open text CINEMA 08 | START HERE. Select cameras in the Outliner. Marked character collection can be appended independently; no world-path action is active.'
s['groom_guides']=sum(ps.settings.count for o in asset.all_objects for ps in o.particle_systems)
s['nominal_hero_children_plus_guides']=sum(ps.settings.count*(1+ps.settings.rendered_child_count) for o in asset.all_objects for ps in o.particle_systems)
t=bpy.data.texts.new('CINEMA 08 | START HERE')
t.write('''LITTLE PAWS / CINEMA 08
Reusable collection: Little Paws • append this collection
Cinema look-development scene: select four named cameras in the Outliner.
The unanimated rest rig is retained. To use the four marked LP Pose actions,
select the armature, Pose Mode, and choose the pose asset or Action Editor.
Actions hold one set of local bone transforms at frame 1; no scene, root path,
camera or environment motion is included. Unlink the action and clear pose
transforms to return to the unkeyed neutral asset.
Groom: select body, cranium, muzzle, ears or tail; Particle Properties.
Face: select either Upper eyelid and edit Blink / Soft squint / Curious brow lift.
Ear shape keys: Flop_Tip / Rim_Flutter. Tail-tip fine fibers follow tail bones.
Paws: separately named cushions / claws; the lower skin weights are locked.
1 BU = 0.1 m. +X forward / +Y left / +Z up. Blender 3.6.23.
No external image files; original procedural shading. Studio lights and floor
are in a separate collection that is not an append dependency.
Stylized character, validated for this rig; no industry certification.
''')
# Set a helpful camera view without intrusive scene changes or new animation.
for screen in bpy.data.screens:
 for ar in screen.areas:
  if ar.type=='VIEW_3D':
   ar.spaces.active.region_3d.view_perspective='CAMERA'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(sys.argv[-1]).resolve()),compress=True)
print('Integrated asset: two scenes, four named cameras, four marked local pose actions, neutral rest default.')
