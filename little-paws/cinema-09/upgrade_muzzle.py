"""Cinema 09 — surface-contact lip seams and editable closed-mouth expressions.
Blender 3.6.23. Keeps the original muzzle topology, fur emitters, face rig and
whisker/nose parts. Old raised lip curves are retained hidden as design references.
Usage: blender -b Cinema08.blend --python-exit-code 7 --python upgrade_muzzle.py -- output.blend
"""
import bpy,sys,math,json
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from pathlib import Path
rig=bpy.data.objects['Little Paws | canine rig']
jaw=bpy.data.objects['Soft cream lip pads and lower muzzle']
assert jaw.data.shape_keys is None and len(jaw.data.vertices)==252
scene=bpy.context.scene
orig_frame=scene.frame_current;orig_pose=rig.data.pose_position
rig.data.pose_position='REST';bpy.context.view_layer.update()
# Two modest, opposing closed-mouth poses on the existing jaw control cage.
# Anterior tip and upper whisker field taper to zero; movement concentrates near commissures.
def ss(x):
 x=max(0.,min(1.,x));return x*x*(3.-2.*x)
def delta(p,kind):
 x,y,z=p
 corner=math.exp(-((x-2.42)/.165)**2)*ss((abs(y)-.10)/.145)*ss((2.48-z)/.075)*ss((x-2.13)/.18)
 side=1 if y>=0 else -1
 if kind=='Gentle smile':return Vector((-.020*corner,side*.009*corner,.039*corner))
 if kind=='Relaxed muzzle':return Vector((.012*corner,-side*.007*corner,-.027*corner))
 # subtle contour fullness rather than an opening jaw; original teeth not modeled.
 soft=math.exp(-((x-2.51)/.18)**2)*ss((abs(y)-.12)/.14)*ss((2.48-z)/.07)*ss((x-2.14)/.18)
 return Vector((0,side*.018*soft,-.006*soft))
controls=['Gentle smile','Relaxed muzzle','Cheek fullness']
base=jaw.shape_key_add(name='Basis')
for kind in controls:
 k=jaw.shape_key_add(name=kind);k.slider_min=0;k.slider_max=1
 for i,v in enumerate(k.data):v.co=base.data[i].co+delta(base.data[i].co,kind)
 k.value=0
# Dedicated surface strip material, dark narrow core with softly fading warm lip edge.
def srgb(h):
 c=[int(h[i:i+2],16)/255 for i in (0,2,4)]
 return tuple(q/12.92 if q<=.04045 else ((q+.055)/1.055)**2.4 for q in c)+(1,)
m=bpy.data.materials.new('Cinema 09 | warm subtle labial margin');m.use_nodes=True
n=m.node_tree.nodes;l=m.node_tree.links;b=n.get('Principled BSDF');b.inputs['Roughness'].default_value=.51;b.inputs['Specular'].default_value=.28;b.inputs['Subsurface'].default_value=.025
attr=n.new('ShaderNodeVertexColor');attr.layer_name='Muzzle lip color';attr.label='Soft labial pigment gradient';l.new(attr.outputs['Color'],b.inputs['Base Color'])
tex=n.new('ShaderNodeTexCoord');tex.location=(-600,-220);no=n.new('ShaderNodeTexNoise');no.inputs['Scale'].default_value=180;no.inputs['Detail'].default_value=2;no.location=(-400,-220);l.new(tex.outputs['Object'],no.inputs['Vector'])
bump=n.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.12;bump.inputs['Distance'].default_value=.00035;bump.location=(-180,-160);l.new(no.outputs['Fac'],bump.inputs['Height']);l.new(bump.outputs['Normal'],b.inputs['Normal'])
m.diffuse_color=srgb('583B28')
def set_shape(kind=None):
 for k in controls:jaw.data.shape_keys.key_blocks[k].value=1 if k==kind else 0
 bpy.context.view_layer.update()
def jaw_bvh():
 return BVHTree.FromObject(jaw,bpy.context.evaluated_depsgraph_get())
def sample_path(o):
 S=o.data.splines[0];pts=list(S.bezier_points);out=[]
 # Transform curve control points into jaw object space in REST mode.
 T=jaw.matrix_world.inverted()@o.matrix_world
 for k in range(len(pts)-1):
  a,b=pts[k:k+2]
  A,B,C,D=[T@x for x in (a.co,a.handle_right,b.handle_left,b.co)]
  for i in range(24):
   t=i/24;u=1-t;out.append(u**3*A+3*u*u*t*B+3*u*t*t*C+t**3*D)
 out.append(T@pts[-1].co)
 return out
def conform(raw,kind=None):
 set_shape(kind);tree=jaw_bvh()
 centers=[];norm=[]
 for p in raw:
  q,n,_,_=tree.find_nearest(p+(delta(p,kind) if kind else Vector()))
  assert q is not None
  centers.append(q);norm.append(n.normalized())
 V=[];C=[];widths=[]
 # A flattened seven-vertex ribbon following the two-dimensional surface.
 # Rich narrow central lip crease and very narrow transitional shoulders.
 for i,(p,normal) in enumerate(zip(centers,norm)):
  t=i/(len(centers)-1)
  tangent=(centers[min(i+1,len(centers)-1)]-centers[max(0,i-1)]).normalized()
  across=normal.cross(tangent).normalized()
  # Ensure the terminal corner fades smoothly, no detached rounded cap.
  halfw=.0039*(.62+.38*math.sin(math.pi*t)**.62)*(.12+.88*ss((1.-t)/.16))
  widths.append(halfw)
  for j in range(7):
   q=(j-3)/3
   x=p+across*(q*halfw)
   z,n0,_,_=tree.find_nearest(x)
   V.append(z+n0.normalized()*.00070)
   # center dark russet, blend smoothly toward warm caramel at rim shoulders.
   a=abs(q);v0=np.array(srgb('4E3025'));v1=np.array(srgb('BA8A50'))
   value=v0*(1-ss((a-.25)/.75))+v1*ss((a-.25)/.75)
   C.append(tuple(value))
 return V,C,widths
report={}
for side in ('.L','.R'):
 set_shape()
 old=bpy.data.objects['Relaxed mouth line '+side];assert old.type=='CURVE'
 raw=sample_path(old);V,C,widths=conform(raw)
 F=[]
 N=7
 for i in range(len(raw)-1):
  for k in range(N-1):F.append((i*N+k,i*N+k+1,(i+1)*N+k+1,(i+1)*N+k))
 me=bpy.data.meshes.new('Cinema 09 | conformal labial strip '+side);me.from_pydata(V,[],F);me.update()
 for f in me.polygons:f.use_smooth=True
 me.materials.append(m)
 a=me.color_attributes.new(name='Muzzle lip color',type='FLOAT_COLOR',domain='POINT');a.data.foreach_set('color',np.array(C,dtype=np.float32).ravel())
 o=bpy.data.objects.new('Cinema 09 • surface lip seam '+side,me);old.users_collection[0].objects.link(o)
 # Common jaw local coordinates; identical single-bone head skinning.
 o.parent=rig;o.matrix_local=jaw.matrix_local.copy()
 g=o.vertex_groups.new(name='Head');g.add(list(range(len(V))),1,'REPLACE')
 ar=o.modifiers.new('Head-bone skinning','ARMATURE');ar.object=rig;ar.use_deform_preserve_volume=True
 o.shape_key_add(name='Basis')
 for kind in controls:
  coords,_,_=conform(raw,kind)
  k=o.shape_key_add(name=kind)
  for v,c in zip(k.data,coords):v.co=c
  fc=k.driver_add('value');d=fc.driver;d.type='AVERAGE';v=d.variables.new();v.name='muzzle_control';v.type='SINGLE_PROP';v.targets[0].id_type='KEY';v.targets[0].id=jaw.data.shape_keys;v.targets[0].data_path='key_blocks["'+kind+'"].value'
 # Final projection guarantees surface contact throughout blended controls/poses.
 sw=o.modifiers.new('Conform to evaluated muzzle','SHRINKWRAP');sw.target=jaw;sw.wrap_method='NEAREST_SURFACEPOINT';sw.wrap_mode='ABOVE_SURFACE';sw.offset=.00065
 old.hide_render=True;old.hide_viewport=True;old['Cinema 09']='Retained original smile design curve, hidden; rendered replacement is the conformal lip strip.'
 o['Cinema 09']='Surface contact strip with pigment gradient and muzzle morph followers; head-bone skinning + shrinkwrap.'
 report[side]={'samples':len(raw),'vertices':len(V),'quads':len(F),'max_width_BU':2*max(widths),'surface_offset_BU':.00065}
set_shape()
jaw['Cinema 09']='Gentle smile, Relaxed muzzle and Cheek fullness. Shape keys are editable; lip seams follow them with drivers. Closed-mouth expressions only.'
rig.data.pose_position=orig_pose;scene.frame_set(orig_frame);bpy.context.view_layer.update()
if 'CINEMA 08 | START HERE' in bpy.data.texts:
 bpy.data.texts['CINEMA 08 | START HERE'].write('\nCINEMA 09: Select Soft cream lip pads and lower muzzle and set Gentle smile / Relaxed muzzle / Cheek fullness. The surface lip seams follow automatically. The old smile curves are hidden original references.\n')
Path('qa').mkdir(exist_ok=True);Path('qa/lip_build.json').write_text(json.dumps(report,indent=2))
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(sys.argv[-1]).resolve()),compress=True)
print(json.dumps(report,indent=2))
