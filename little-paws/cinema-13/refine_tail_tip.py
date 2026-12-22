"""Cinema 13: finer variable-length distal tail feathering on the existing tail.
The original skin and skeleton are unmodified. Keep previous mesh fringe as a
hidden, editable fallback; taper native guard length only on terminal rings.
Run Blender 3.6.23: --python refine_tail_tip.py -- output.blend
"""
import bpy,sys,math,random,json,numpy as np
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
o=bpy.data.objects['Tail skin'];rig=bpy.data.objects['Little Paws | canine rig']
old=bpy.data.objects['Cinema 06 • distal tail tip fur']
assert len(o.data.vertices)==36*28
assert not bpy.data.objects.get('Cinema 13 • graduated tail tip fibers')
skin=np.array([v.co[:] for v in o.data.vertices],dtype=float).reshape(36,28,3)
ctr=skin.mean(axis=1)
ids=[g.index for g in o.vertex_groups if rig.data.bones.get(g.name) and rig.data.bones[g.name].use_deform]
W=np.zeros((1008,len(ids)))
for v in o.data.vertices:
 for g in v.groups:
  if g.group in ids:W[v.index,ids.index(g.group)]=g.weight
W=W.reshape(36,28,-1)
def ss(x):
 x=max(0.,min(1.,x));return x*x*(3-2*x)
# Keep original native guard settings, guides, density and seed. Taper only distal length.
g=o.vertex_groups['Fine golden tail coverage • length']
saved=[g.weight(v.index) for v in o.data.vertices]
for j in range(24,36):
 u=ss((j-24)/11)
 factor=1-.79*u
 for k in range(28):
  v=j*28+k;g.add([v],saved[v]*factor,'REPLACE')
for j in range(24):assert all(abs(g.weight(j*28+k)-saved[j*28+k])<1e-7 for k in range(28))
# Surface samples from the actual smoothed rest emitter, excluding particle geometry.
rig.data.pose_position='REST'
hair=[(m,m.show_viewport) for m in o.modifiers if m.type=='PARTICLE_SYSTEM']
for m,v in hair:m.show_viewport=False
bpy.context.view_layer.update()
dg=bpy.context.evaluated_depsgraph_get()
bvh=BVHTree.FromObject(o,dg)
rng=random.Random(130613);vs=[];faces=[];weights=[];colors=[];root_info=[]
def rgb(hexv):
 h=hexv.lstrip('#');return np.array([int(h[i:i+2],16)/255 for i in (0,2,4)]+[1.])
# Values encoded as original node's linear vertex colors.
dark=rgb('9D6336');warm=rgb('D5A86B');pale=rgb('E6C18B')
n=1680;steps=8;sides=5
for h in range(n):
 cap=h>=n-80
 if cap:
  j=35.;j0=34;u=1.;a=28*rng.random();k=int(a)%28;v=a-int(a);kn=(k+1)%28
  end=skin[35,k]*(1-v)+skin[35,kn]*v
  blend=.12+.80*math.sqrt(rng.random());p=ctr[35]*(1-blend)+end*blend
  center=Vector(ctr[35]);weights0=(W[35,k]*(1-v)+W[35,kn]*v)*blend+W[35].mean(axis=0)*(1-blend)
 else:
  # More roots where the circumference is wide; continuous overlap with native guard groom.
  j=23.0+12.0*(rng.random()**1.45);j0=min(34,int(j));u=j-j0
  a=28*rng.random();k=int(a)%28;v=a-int(a);kn=(k+1)%28
  p=(skin[j0,k]*(1-v)+skin[j0,kn]*v)*(1-u)+(skin[j0+1,k]*(1-v)+skin[j0+1,kn]*v)*u
  center=Vector(ctr[j0]*(1-u)+ctr[j0+1]*u)
  weights0=(W[j0,k]*(1-v)+W[j0,kn]*v)*(1-u)+(W[j0+1,k]*(1-v)+W[j0+1,kn]*v)*u
 nearest,normal,face,dist=bvh.find_nearest(Vector(p))
 assert nearest is not None
 flow=Vector(ctr[min(35,j0+2)]-ctr[max(0,j0-1)]).normalized()
 radial=nearest-center
 radial-=flow*radial.dot(flow)
 if radial.length<.00001:radial=normal-flow*normal.dot(flow)
 if radial.length<.00001:radial=flow.cross(Vector((0,1,0)))
 radial.normalize();side=flow.cross(radial).normalized()
 # Shorter and finer near the endpoint, varied strand lengths and comb angles.
 taper=1-.83*ss((j-25)/10)
 length=(.135+.112*rng.random())*taper
 rise=(.040+.060*rng.random())*(.20+.80*taper)
 # Cap fibers cover the actual terminal cap with small randomized tip excursions.
 if cap:length=.020+.042*rng.random();rise=.007+.017*rng.random()
 root=nearest-normal*.0015
 wave=(rng.random()-.5)*(.03*taper+.007)
 sign=1 if rng.random()>.5 else -1
 phase=rng.random()*math.tau
 coords=[]
 for m in range(steps):
  t=m/(steps-1)
  # Fast lift from skin, then softer natural return to directional flow.
  coords.append(root+flow*(length*t)+radial*(rise*(1-(1-t)**2.15))+side*(wave*t*t+.0025*taper*math.sin(phase+4*t)*t))
 wt=weights0/weights0.sum()
 b=len(vs);pigment=.82+.34*rng.random()
 for m,point in enumerate(coords):
  t=m/(steps-1);tan=(coords[min(steps-1,m+1)]-coords[max(0,m-1)]).normalized()
  U=tan.cross(radial)
  if U.length<.00001:U=tan.cross(side)
  U.normalize();V=tan.cross(U).normalized()
  radius=(.00068*(1-t)**.86+.000038)*(.75+.45*rng.random())
  c=(dark*(1-t)+warm*t)*(1-.18*max(0.,-radial.z))+pale*.18*max(0.,-radial.z);c[:3]*=pigment;c[3]=1
  for k0 in range(sides):
   theta=k0*math.tau/sides
   vs.append(tuple(point+radius*(math.cos(theta)*U+math.sin(theta)*V)));colors.append(tuple(c));weights.append(wt)
 for m in range(steps-1):
  for k0 in range(sides):
   faces.append((b+m*sides+k0,b+m*sides+(k0+1)%sides,b+(m+1)*sides+(k0+1)%sides,b+(m+1)*sides+k0))
 root_info.append({'root_vertex':b,'ring':j,'root_error_BU':float((root-nearest).length),'original_surface_projection_BU':float(dist),'length_BU':length})
mesh=bpy.data.meshes.new('Cinema 13 | graduated feather tubes');mesh.from_pydata(vs,[],faces);mesh.update()
obj=bpy.data.objects.new('Cinema 13 • graduated tail tip fibers',mesh);o.users_collection[0].objects.link(obj)
obj.parent=rig;obj.matrix_local=o.matrix_local.copy()
for k,idx in enumerate(ids):
 vg=obj.vertex_groups.new(name=o.vertex_groups[idx].name)
 for idx2,w in enumerate(weights):
  if w[k]>.00001:vg.add([idx2],float(w[k]),'REPLACE')
mo=obj.modifiers.new('Tail follower skin deformation','ARMATURE');mo.object=rig;mo.use_deform_preserve_volume=True
ca=mesh.color_attributes.new(name='Tail fiber pigments',type='FLOAT_COLOR',domain='POINT');ca.data.foreach_set('color',np.asarray(colors,dtype=np.float32).ravel())
mesh.materials.append(old.data.materials[0])
for p in mesh.polygons:p.use_smooth=True
obj['role']='Graduated fine distal feathering; 1680 short tapered strands, surface-sampled and bone-weighted.'
old.hide_render=True;old.hide_viewport=True
rig.data.pose_position='POSE'
for m,v in hair:m.show_viewport=v
bpy.context.view_layer.update()
o['Cinema 13']='Distal native tail guard length gradually tapered; original density, total guide settings, topology and bone weights preserved.'
rep={'fiber_count':n,'tube_rings':steps,'tube_sides':sides,'vertices':len(vs),'faces':len(faces),'root_info':root_info,'old_fringe_retained_hidden':True,'distal_mask_rings':list(range(24,36)),'last_ring_length_factor':.21}
Path('qa').mkdir(exist_ok=True);Path('qa/tail_build.json').write_text(json.dumps(rep,indent=2))
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(sys.argv[sys.argv.index('--')+1]).resolve()),compress=True)
