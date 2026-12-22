"""Cinema 14: soften front pinna bristles using broadened, irregularly swept
thin fibers and tapered native guide length. Preserve original ear meshes,
deform weights, proxy triangles, morph drivers, particle settings and all actions.
Run on Cinema 13 asset/master, Blender 3.6.23.
"""
import bpy,sys,math,random,json,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from pathlib import Path
rig=bpy.data.objects['Little Paws | canine rig'];scene=bpy.context.scene
ears=[bpy.data.objects['Pendant ear • groom surface '+z] for z in ('.L','.R')]
oldpose=rig.data.pose_position;oldframe=scene.frame_current
oldkeys={};oldacts={}
for e in ears:
 k=e.data.shape_keys;oldkeys[e.name]={v.name:v.value for v in k.key_blocks if v.name!='Basis'}
 oldacts[e.name]=k.animation_data.action if k.animation_data else None
 if k.animation_data:k.animation_data.action=None
 for v in k.key_blocks:
  if v.name!='Basis':v.value=0
rig.data.pose_position='REST';bpy.context.view_layer.update()
def rgb(h):
 a=[int(h[i:i+2],16)/255 for i in (0,2,4)]
 return np.array([x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in a]+[1.])
ng=bpy.data.node_groups['Cinema 10 | tapered rim paths to fiber mesh']
rad=next(n for n in ng.nodes if n.bl_idname=='ShaderNodeMapRange')
rad.inputs['To Min'].default_value=.00061;rad.inputs['To Max'].default_value=.000045
N=1400;K=6
def smooth(x):
 x=max(0,min(1,x));return x*x*(3-2*x)
report={}
for e in ears:
 side=e.name[-2:];o=bpy.data.objects['Cinema 10 • soft front ear rim '+side]
 proxy=bpy.data.objects['Cinema 10 • hidden triangle pinna proxy '+side]
 # Reduce long anterior-facing native bristles where the thin pinna turns toward the face.
 ps=e.particle_systems[0];g=e.vertex_groups[ps.vertex_group_length]
 saved=[g.weight(v.index) for v in e.data.vertices]
 for v in e.data.vertices:
  row,k=divmod(v.index,34);edge=min(k,34-k)
  scale=1-.62*math.exp(-(edge/4.0)**2)*(.66+.34*math.sin(math.pi*row/10))
  if edge<=10:g.add([v.index],saved[v.index]*scale,'REPLACE')
 # Wider, less concentrated coloration avoids an artificial seam stripe.
 attr=e.data.attributes['Cinema 10 | front rim pigment mask']
 pig=[]
 for v in e.data.vertices:
  row,k=divmod(v.index,34);q=min(k,34-k)
  pig.append(.52*math.exp(-(q/4.4)**2)*(.78+.22*math.sin(math.pi*row/10)))
 attr.data.foreach_set('value',np.asarray(pig,np.float32))
 p=np.array([v.co[:] for v in e.data.vertices],dtype=float).reshape(11,34,3)
 C=p.mean(axis=1)
 bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();tree=BVHTree.FromObject(e,dg)
 rand=random.Random(140014 if side=='.L' else 140015)
 vs=[];edges=[];colors=[]
 root_dist=[];length_data=[]
 dark=rgb('8D542F');mid=rgb('AA6A3A');light=rgb('CF965A')
 for i in range(N):
  # Blend a broad outer transition with a denser short edge layer. Randomize both
  # along-ear position and angular spacing, rather than evenly placed stitch rows.
  t=.45+9.10*rand.random()
  if rand.random()<.60:angle=rand.gauss(.7,2.8)
  else:angle=rand.uniform(-7.5,9.5)
  angle=min(9.5,max(-7.5,angle))
  j=min(9,int(t));f=t-j;k0=int(math.floor(angle));q=angle-k0;k=k0%34;kn=(k+1)%34
  c0=p[j,k]*(1-q)+p[j,kn]*q;c1=p[j+1,k]*(1-q)+p[j+1,kn]*q
  root,nrm,_,dist=tree.find_nearest(Vector(c0*(1-f)+c1*f))
  assert root is not None and dist<.075,(side,dist)
  nrm=nrm.normalized()
  axis=Vector(C[min(10,j+1)]-C[max(0,j-1)]).normalized()
  axis=(axis-nrm*axis.dot(nrm)).normalized()
  if axis.length<1e-4:axis=Vector((0,0,-1))
  lateral=nrm.cross(axis).normalized()
  if lateral.x>0:lateral=-lateral
  taper=(.38+.62*max(0.,math.sin(math.pi*min(1,t/10)))**.65)
  # Two length scales, softer lift, and varied posterior sweep. A short dense
  # underlayer masks bare rim; longer fibers overlap native hair behind the edge.
  length=(.022+.043*rand.random())*taper if i%5<2 else (.045+.072*rand.random())*taper
  rise=(.008+.019*rand.random())*taper
  sweep=(.009+.042*rand.random())*taper
  root-=nrm*.00065;phase=rand.random()*math.tau
  excursion=(rand.random()-.5)*.015*taper
  points=[]
  for m in range(K):
   z=m/(K-1)
   points.append(root+axis*(length*z)+nrm*(rise*(1-(1-z)**1.75))+lateral*(sweep*z**1.35+math.sin(phase+z*3)*.0016*z)+axis*(excursion*z*z))
  base=len(vs);pigment=.72+.57*rand.random()
  for m,point in enumerate(points):
   z=m/(K-1);col=dark*(1-2*z)+mid*(2*z) if z<.5 else mid*(2-2*z)+light*(2*z-1)
   col[:3]*=pigment;col[3]=1
   vs.append(tuple(point));colors.append(tuple(col))
  edges.extend((base+j0,base+j0+1) for j0 in range(K-1))
  root_dist.append(float(dist));length_data.append(float(length))
 # Keep the independently triangulated, morph-driven proxies. Unbind old
 # centerline geometry, replace just the strand paths, then rebind in neutral.
 proxy.hide_viewport=False
 for sc in bpy.data.scenes:
  for vl in sc.view_layers:
   if proxy.name in vl.objects:proxy.hide_set(False,view_layer=vl)
 bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
 mod=o.modifiers[0];assert mod.type=='SURFACE_DEFORM' and mod.target==proxy and mod.is_bound
 bpy.context.view_layer.update();res=bpy.ops.object.surfacedeform_bind(modifier=mod.name);assert 'FINISHED' in res and not mod.is_bound
 oldmesh=o.data;name=oldmesh.name
 me=bpy.data.meshes.new('Cinema 14 | irregular rim strand paths '+side);me.from_pydata(vs,edges,[]);me.update()
 attr=me.color_attributes.new(name='Pinna rim fiber tone',type='FLOAT_COLOR',domain='POINT');attr.data.foreach_set('color',np.asarray(colors,np.float32).ravel())
 me.materials.append(bpy.data.materials['Cinema 10 | fine rim fiber gradient'])
 o.data=me
 bpy.context.view_layer.update()
 res=bpy.ops.object.surfacedeform_bind(modifier=mod.name);assert 'FINISHED' in res and mod.is_bound
 if oldmesh.users==0:bpy.data.meshes.remove(oldmesh)
 proxy.hide_viewport=True
 for sc in bpy.data.scenes:
  for vl in sc.view_layers:
   if proxy.name in vl.objects:proxy.hide_set(True,view_layer=vl)
 o['Cinema 14']='1400 irregularly spaced fine front-rim fibers with graduated lengths and posterior sweep, rebound to original pinna proxy.'
 e['Cinema 14']='Shorter anterior-facing native groom length; broader gentle rim pigment; original pinna mesh, density, shape keys and weights retained.'
 report[side]={'fibers':N,'path_vertices':len(vs),'path_edges':len(edges),'max_projection_BU':max(root_dist),'length_min_BU':min(length_data),'length_max_BU':max(length_data),'length_mask_min_ratio':min(g.weight(v.index)/saved[v.index] for v in e.data.vertices),'surface_bound':mod.is_bound}
for e in ears:
 keys=e.data.shape_keys
 if oldacts[e.name]:keys.animation_data.action=oldacts[e.name]
 for k,v in oldkeys[e.name].items():keys.key_blocks[k].value=v
rig.data.pose_position=oldpose;scene.frame_set(oldframe);bpy.context.view_layer.update()
Path('qa').mkdir(exist_ok=True);Path('qa/ear_build.json').write_text(json.dumps(report,indent=2))
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(sys.argv[-1]).resolve()),compress=True)
print(report)
