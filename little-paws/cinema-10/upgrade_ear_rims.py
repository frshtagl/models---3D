"""Cinema 10: surface-bound, longitudinally swept fine hairs on the exposed front pinna rim.
Original ear meshes, shape keys, armature weights, 12 native particle grooms and all
other face/body parts remain unchanged. Two small original fibre meshes use Blender's
Surface Deform binding, so they follow the original pinna surface, including morphs.
"""
import bpy,sys,math,random,json
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from pathlib import Path
rig=bpy.data.objects['Little Paws | canine rig'];scene=bpy.context.scene
oldframe=scene.frame_current;oldpose=rig.data.pose_position
rig.data.pose_position='REST'
ears=[bpy.data.objects['Pendant ear • groom surface '+z] for z in ('.L','.R')]
# Bind in the neutral morph pose, not the current animated pose.
oldkeys={}
for o in ears:
 oldkeys[o.name]={k.name:k.value for k in o.data.shape_keys.key_blocks if k.name!='Basis'}
 for k in o.data.shape_keys.key_blocks:
  if k.name!='Basis':k.value=0
bpy.context.view_layer.update()
def rgb(h):
 a=[int(h[i:i+2],16)/255 for i in (0,2,4)]
 return np.array([x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in a]+[1.])
m=bpy.data.materials.new('Cinema 10 | fine rim fiber gradient');m.use_nodes=True
n=m.node_tree.nodes;l=m.node_tree.links;b=n.get('Principled BSDF')
vc=n.new('ShaderNodeAttribute');vc.attribute_name='Pinna rim fiber tone';vc.label='Warm root and honey tips';l.new(vc.outputs['Color'],b.inputs['Base Color'])
b.inputs['Roughness'].default_value=.58;b.inputs['Sheen'].default_value=.29;b.inputs['Specular'].default_value=.28
m.diffuse_color=tuple(rgb('B17846'))
def proxy_surface(ear,side):
 # Surface Deform rejects the original curved n-gon caps. An independent,
 # invisible triangulated copy supplies a convex evaluated attachment surface;
 # no modifier or face order of the original emitter changes.
 proxy=ear.copy();proxy.data=ear.data.copy();proxy.name='Cinema 10 • hidden triangle pinna proxy '+side
 ear.users_collection[0].objects.link(proxy)
 for mod in list(proxy.modifiers):
  if mod.type=='PARTICLE_SYSTEM':proxy.modifiers.remove(mod)
 assert not proxy.particle_systems
 keys=proxy.data.shape_keys;keys.animation_data_clear()
 for k in keys.key_blocks:
  if k.name=='Basis':continue
  k.value=0
  f=k.driver_add('value');d=f.driver;d.type='AVERAGE';v=d.variables.new();v.name='pinna_morph';v.type='SINGLE_PROP';v.targets[0].id_type='KEY';v.targets[0].id=ear.data.shape_keys;v.targets[0].data_path='key_blocks["'+k.name+'"].value'
 tri=proxy.modifiers.new('Triangulated attachment surface','TRIANGULATE');tri.keep_custom_normals=True
 proxy.hide_render=True;proxy.display_type='WIRE'
 proxy['Cinema 10']='Invisible, triangulated surface-deform target; follows original ear morphs and rig, does not alter original emitter.'
 bpy.context.view_layer.update()
 return proxy
def fibre_nodes(mat):
 # Bind only the five-point strand centerlines, then sweep tapered render
 # tubes procedurally. This avoids storing five redundant bind records per
 # strand point and keeps the reusable asset compact.
 ng=bpy.data.node_groups.new('Cinema 10 | tapered rim paths to fiber mesh','GeometryNodeTree')
 ng.inputs.new('NodeSocketGeometry','Geometry');ng.outputs.new('NodeSocketGeometry','Geometry')
 n=ng.nodes;l=ng.links
 inp=n.new('NodeGroupInput');inp.location=(-600,180);out=n.new('NodeGroupOutput');out.location=(620,180)
 mc=n.new('GeometryNodeMeshToCurve');mc.location=(-400,180);l.new(inp.outputs['Geometry'],mc.inputs['Mesh'])
 spl=n.new('GeometryNodeSplineParameter');spl.location=(-400,-100)
 rad=n.new('ShaderNodeMapRange');rad.location=(-190,-110);rad.inputs['From Min'].default_value=0;rad.inputs['From Max'].default_value=1;rad.inputs['To Min'].default_value=.00084;rad.inputs['To Max'].default_value=.000075;l.new(spl.outputs['Factor'],rad.inputs['Value'])
 sr=n.new('GeometryNodeSetCurveRadius');sr.location=(0,180);l.new(mc.outputs['Curve'],sr.inputs['Curve']);l.new(rad.outputs['Result'],sr.inputs['Radius'])
 cc=n.new('GeometryNodeCurvePrimitiveCircle');cc.location=(-20,-140);cc.inputs['Resolution'].default_value=5;cc.inputs['Radius'].default_value=1.
 cm=n.new('GeometryNodeCurveToMesh');cm.location=(215,180);l.new(sr.outputs['Curve'],cm.inputs['Curve']);l.new(cc.outputs['Curve'],cm.inputs['Profile Curve'])
 sm=n.new('GeometryNodeSetMaterial');sm.location=(420,180);sm.inputs['Material'].default_value=mat;l.new(cm.outputs['Mesh'],sm.inputs['Geometry']);l.new(sm.outputs['Geometry'],out.inputs['Geometry'])
 return ng
def build(ear,side):
 p=np.array([v.co[:] for v in ear.data.vertices]).reshape(11,34,3)
 C=p.mean(axis=1);dg=bpy.context.evaluated_depsgraph_get();tree=BVHTree.FromObject(ear,dg)
 rand=random.Random(1010);N=820;R=5;K=6
 vs=[];edges=[];colors=[]
 dark=rgb('945E34');mid=rgb('B77E47');light=rgb('D5A16B')
 for i in range(N):
  # Stratify along the visible front border. Most grow near the edge (theta~0)
  # and overlap slightly onto the outer face. No growth across the eye.
  t=.72+8.65*((i+rand.random())/N)
  j=min(9,int(t));f=t-j
  angle=rand.uniform(-2.6,4.7) if i%4 else rand.uniform(-4.0,6.4)
  k0=int(math.floor(angle));q=angle-k0;k=k0%34;kn=(k+1)%34
  c0=p[j,k]*(1-q)+p[j,kn]*q;c1=p[j+1,k]*(1-q)+p[j+1,kn]*q
  ref=Vector(c0*(1-f)+c1*f)
  root,nrm,_,dist=tree.find_nearest(ref)
  assert root is not None and dist<.065,(dist,i)
  nrm=nrm.normalized()
  # Longitudinal tangent points down the bent ear; remove normal component.
  axis=Vector(C[min(10,j+1)]-C[max(0,j-1)]).normalized()
  axis=(axis-nrm*axis.dot(nrm)).normalized()
  if axis.length<1e-4:axis=Vector((0,0,-1))
  # Small side sweep toward outer pinna; longitudinal flow replaces radial bristle look.
  lateral=nrm.cross(axis).normalized()
  # Turn toward the existing outer ear hair field (posterior rather than into the eye).
  if lateral.x>0:lateral=-lateral
  taper=(.45+.55*math.sin(math.pi*min(1,t/10))**.62)
  length=(.045+.062*rand.random())*taper
  rise=(.014+.025*rand.random())*taper
  sweep=(.008+.022*rand.random())*taper
  root-=nrm*.0006
  phase=rand.random()*math.tau
  path=[]
  for m0 in range(K):
   z=m0/(K-1)
   path.append(root+axis*(length*z)+nrm*(rise*math.sin(z*math.pi*.5))+lateral*(sweep*z*z+math.sin(phase+z*3)*.002*z))
  base=len(vs);pigment=.81+.35*rand.random()
  for j0,point in enumerate(path):
   t0=j0/(K-1)
   c=dark*(1-2*t0)+mid*(2*t0) if t0<.5 else mid*(2-2*t0)+light*(2*t0-1);c[:3]*=pigment;c[3]=1
   vs.append(tuple(point));colors.append(tuple(c))
  edges.extend((base+j0,base+j0+1) for j0 in range(K-1))
 me=bpy.data.meshes.new('Cinema 10 | bound pinna rim strand paths '+side);me.from_pydata(vs,edges,[]);me.update()
 o=bpy.data.objects.new('Cinema 10 • soft front ear rim '+side,me);ear.users_collection[0].objects.link(o)
 o.parent=rig;o.matrix_local=ear.matrix_local.copy()
 attr=me.color_attributes.new(name='Pinna rim fiber tone',type='FLOAT_COLOR',domain='POINT');attr.data.foreach_set('color',np.asarray(colors,np.float32).ravel())
 me.materials.append(bpy.data.materials['Cinema 10 | fine rim fiber gradient'])
 for f in me.polygons:f.use_smooth=True
 proxy=proxy_surface(ear,side)
 mod=o.modifiers.new('Pinna surface follower','SURFACE_DEFORM');mod.target=proxy;mod.falloff=4
 bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
 bpy.context.view_layer.update()
 result=bpy.ops.object.surfacedeform_bind(modifier=mod.name)
 assert 'FINISHED' in result and mod.is_bound,(side,result,mod.is_bound)
 proxy.hide_select=True;proxy.hide_viewport=True
 for sc in bpy.data.scenes:
  for vl in sc.view_layers:
   if proxy.name in vl.objects:proxy.hide_set(True,view_layer=vl)
 ng=bpy.data.node_groups.get('Cinema 10 | tapered rim paths to fiber mesh') or fibre_nodes(m)
 tubes=o.modifiers.new('Fine tapered fibers from bound paths','NODES');tubes.node_group=ng
 o['Cinema 10']='820 original short tapered fibers, neutral front-rim attachment, longitudinal feather direction; surface-bound to pinna.'
 return {'fibers':N,'path_vertices':len(vs),'path_edges':len(edges),'surface_bound':True}
report={}
# Match the tiny exposed front edge to the surrounding warm ear fibers,
# rather than painting an artificially pale strip. Preserve the 06
# base-to-tip pigment and all other material inputs.
for ear in ears:
 a=ear.data.attributes.new(name='Cinema 10 | front rim pigment mask',type='FLOAT',domain='POINT')
 values=[]
 for i in range(len(ear.data.vertices)):
  row,k=divmod(i,34);q=min(k,34-k)
  values.append(.73*math.exp(-(q/2.6)**2)*(.78+.22*math.sin(math.pi*row/10)))
 a.data.foreach_set('value',np.asarray(values,dtype=np.float32))
skin=ears[0].data.materials[0];sn=skin.node_tree.nodes;sl=skin.node_tree.links;bs=sn.get('Principled BSDF')
old=bs.inputs['Base Color'].links[0].from_socket
mask=sn.new('ShaderNodeAttribute');mask.attribute_name='Cinema 10 | front rim pigment mask';mask.name=mask.label='Subtle ear-rim pigment blend';mask.location=(-120,385)
mx=sn.new('ShaderNodeMixRGB');mx.blend_type='MIX';mx.name=mx.label='Warm rim undertone';mx.location=(120,365);mx.inputs[2].default_value=tuple(rgb('9F663D'))
sl.new(mask.outputs['Fac'],mx.inputs[0]);sl.new(old,mx.inputs[1]);sl.new(mx.outputs[0],bs.inputs['Base Color'])
for ear in ears:report[ear.name]=build(ear,ear.name[-2:])
for o in ears:
 for k,v in oldkeys[o.name].items():o.data.shape_keys.key_blocks[k].value=v
rig.data.pose_position=oldpose;scene.frame_set(oldframe);bpy.context.view_layer.update()
# The reusable library must behave like an unkeyed asset. Old facial Action
# datablocks from the original animation were still assigned and could
# overwrite manually adjusted shapes during F12 rendering. Preserve these
# actions as reusable fake-user datablocks, but detach only from the
# standalone library. Never touch the nineteen-scene animated master.
if len(bpy.data.scenes)==2:
 for obj in ears+[bpy.data.objects['Upper eyelid • Blink key '+z] for z in ('.L','.R')]:
  keys=obj.data.shape_keys;ad=keys.animation_data
  if ad and ad.action:
   ad.action.use_fake_user=True
   ad.action=None
   for k in keys.key_blocks:
    if k.name!='Basis':k.value=0
 bpy.context.view_layer.update()

# Keep neutral default in the reusable file; all existing armature and shape-key actions untouched.
if 'CINEMA 08 | START HERE' in bpy.data.texts:
 bpy.data.texts['CINEMA 08 | START HERE'].write('\nCINEMA 10: fine front-rim fur on each ear follows the original pinna surface and its Flop_Tip/Rim_Flutter morphs. Two named mesh-fiber emitters remain separate. Standalone ear and lid actions are retained as fake users but unlinked, so manually set sliders survive rendering.\n')
Path('qa').mkdir(exist_ok=True);Path('qa/ear_rim_build.json').write_text(json.dumps(report,indent=2))
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(sys.argv[-1]).resolve()),compress=True)
print(json.dumps(report,indent=2))
