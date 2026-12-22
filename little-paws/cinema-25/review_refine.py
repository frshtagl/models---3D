"""C25 candidate: preserve contacts, improve canine head contour and pad integration.
Only original neutral-coordinate geometry, existing keyed morphs and pad upper
shoulders are adjusted; original topology, weights, rig and actions remain."""
import bpy,sys,math,json,numpy as np
from mathutils import Vector
from pathlib import Path
s=bpy.data.scenes['Cinema 08 | Cinematic Look Development'];bpy.context.window.scene=s
rig=bpy.data.objects['Little Paws | canine rig']
assert not rig.animation_data or not rig.animation_data.action
bpy.context.view_layer.update()
def ss(x):
 x=max(0.,min(1.,x));return x*x*(3-2*x)
def face(p):
 x,y,z=p
 # Increase distal muzzle cross-section; preserve orbital and ear region.
 a=ss((x-2.39)/.24)*ss((2.78-z)/.13)*ss((z-2.15)/.11)
 tip=ss((x-2.64)/.20)
 y*=1+a*(.17+.20*tip+.15*ss((x-2.79)/.09))
 z=2.49+(z-2.49)*(1+.16*a)
 # Define a more box-like dorsal bridge and fuller distal chin.
 top=ss((x-2.46)/.19)*ss((z-2.49)/.115)*ss((2.93-x)/.08)
 lower=ss((x-2.53)/.30)*ss((2.47-z)/.07)
 z+=.054*top-.042*lower
 z-=.018*ss((x-2.76)/.11)*ss((2.48-z)/.05)
 return Vector((x,y,z))
def cranium(p):
 x,y,z=p;v=face(p)
 # Flatten the domed crown mildly and fill upper corners, away from eyes.
 mask=ss((x-1.65)/.19)*ss((2.31-x)/.22)*ss((z-2.88)/.18)
 v.z-=.070*mask*ss((z-3.00)/.19)
 v.y*=1+.11*mask
 return v
def nose(p):
 v=face(p);x,y,z=v
 # Nose leather: less bulbous in frontal profile, broaden shoulder
 # and flatten anterior convexity. Preserve nostril topology and any lining.
 # A normalized near-superellipse widens diagonal corners slightly.
 cx=2.84;cz=2.55
 if x>cx:x=cx+(x-cx)*.70
 yn=abs(y)/.263;zn=abs(z-cz)/.132
 x-=.014*ss((x-2.90)/.065)*(1-ss(yn))
 # Mild superellipse rather than a sphere: slightly fuller lateral
 rad=math.hypot(yn,zn)
 if rad>1e-8:
  u,w=yn/rad,zn/rad;fac=(u**3.3+w**3.3)**(-1/3.3)
 else:fac=1.
 y*=.87*fac
 z=cz+(z-cz)*(.80+.05*ss(yn))*fac
 return Vector((x,y,z))
def philtrum(p):
 # Follow the retracted nose instead of leaving the groove floating.
 v=face(p);q=nose(p);j=ss((p.z-2.445)/.065)
 return v.lerp(q,j)
def deform_obj(o,fn):
 M=o.matrix_world.copy();I=M.inverted()
 points=[]
 if o.type=='MESH':
  # All shape key coordinates use identical pointwise map.
  for v in o.data.vertices:
   orig=M@v.co;new=fn(orig);points.append((new-orig).length);v.co=I@new
  if o.data.shape_keys:
   for key in o.data.shape_keys.key_blocks:
    for v in key.data:v.co=I@fn(M@v.co)
  o.data.update()
 elif o.type=='CURVE':
  for spl in o.data.splines:
   for b in spl.bezier_points:
    old=M@b.co;new=fn(old);points.append((new-old).length)
    # Transform handles with same map, independent of AUTO recalculation.
    lh=I@fn(M@b.handle_left);rh=I@fn(M@b.handle_right)
    b.handle_left_type='FREE';b.handle_right_type='FREE'
    b.co=I@new;b.handle_left=lh;b.handle_right=rh
 return {'changed':sum(q>1e-7 for q in points),'max_move':max(points) if points else 0}
result={}
names=['Cranium • crown, brow, cheeks and nasal bridge','Soft cream lip pads and lower muzzle','Dark sculpted canine nose leather']
for o in bpy.data.objects:
 n=o.name
 if n==names[0]:result[n]=deform_obj(o,cranium)
 elif n==names[2]:result[n]=deform_obj(o,nose)
 elif n=='Nasal philtrum':result[n]=deform_obj(o,philtrum)
 elif n==names[1] or n.startswith(('Cinema 17 • surface follicle pigment','Cinema 17 • rooted tapered vibrissae','Cinema 09 • surface lip seam','Subtle whisker follicle','Tapered muzzle whisker','Relaxed mouth line','Nasal philtrum')):
  result[n]=deform_obj(o,face)
# Paw: extend the pale paw skin down around pad shoulders while retaining
# exact low pad contact coordinates. Only low paw-local cage vertices.
body=bpy.data.objects['Puppy_Body_Skin']
def skin_paw(p):
 x,y,z=p
 # Distal skin wraps slightly farther down around the upper dark pad rim.
 weight=ss((.18-z)/.14)*ss((abs(x)-.83)/.32)*ss((abs(y)-.15)/.10)
 if weight<=0:return p
 return Vector((x,y,max(.006,z-.024*weight)))
result[body.name]=deform_obj(body,skin_paw)
# Increase embedding of the pad shoulders, never move the lower contact rings.
# All pad objects remain individually editable and rigidly bound as before.
def pad_upper(p):
 x,y,z=p
 return Vector((x,y,z+.018*ss((z-.015)/.030)))
for o in bpy.data.objects:
 if o.type=='MESH' and o.get('bind_role') in ('paw_pad','toe_pad') and 'carpal' not in o.name.lower():
  result[o.name]=deform_obj(o,pad_upper)
# Subtle tan/brown upper pad transition, only side/upper shoulder. Dark sole remains.
for m in bpy.data.materials:
 if m.name not in ('Little Paws | Warm mottled paw leather','Little Paws | Warm fine digital cushions'):continue
 n=m.node_tree.nodes;l=m.node_tree.links
 b=next(x for x in n if x.type=='BSDF_PRINCIPLED')
 old=b.inputs['Base Color'].links[0].from_socket
 tc=n.new('ShaderNodeTexCoord');tc.name='C25 • Sole/rim coordinates';tc.location=(-850,-540)
 sep=n.new('ShaderNodeSeparateXYZ');sep.location=(-630,-540);l.new(tc.outputs['Generated'],sep.inputs[0])
 ramp=n.new('ShaderNodeValToRGB');ramp.name='C25 • Upper cushion color transition';ramp.location=(-400,-540)
 ramp.color_ramp.elements[0].position=.16;ramp.color_ramp.elements[0].color=(0,0,0,1)
 ramp.color_ramp.elements[1].position=.60;ramp.color_ramp.elements[1].color=(.88,.88,.88,1)
 l.new(sep.outputs['Z'],ramp.inputs[0])
 mix=n.new('ShaderNodeMixRGB');mix.name='C25 • Blended upper paw-pad rim';mix.location=(700,310);mix.inputs[2].default_value=(.37,.205,.093,1)
 l.new(ramp.outputs['Color'],mix.inputs[0]);l.new(old,mix.inputs[1]);l.new(mix.outputs[0],b.inputs['Base Color'])
Path('qa/refinement.json').write_text(json.dumps(result,indent=2))
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(sys.argv[-1]).resolve()),compress=True)
