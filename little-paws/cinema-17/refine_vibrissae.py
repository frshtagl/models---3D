"""Cinema 17: replace floating follicle spheres with surface-bound subtle pigment
patches and finer tapered whisker meshes. Preserve original pieces hidden.
Rest-surface barycentric attachments and driven expression targets, Blender 3.6.23.
Usage: blender -b Cinema16.blend --python refine_vibrissae.py -- Cinema17.blend.
"""
import bpy,sys,math,json
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
from pathlib import Path
rig=bpy.data.objects['Little Paws | canine rig']
head=bpy.data.objects['Cranium • crown, brow, cheeks and nasal bridge']
jaw=bpy.data.objects['Soft cream lip pads and lower muzzle']
keys=['Gentle smile','Relaxed muzzle','Cheek fullness']
k=jaw.data.shape_keys.key_blocks
original_values=[k[name].value for name in keys]
old_pose=rig.data.pose_position;rig.data.pose_position='REST'
for name in keys:k[name].value=0
bpy.context.view_layer.update()
def surfaces():
 bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();out={}
 for o in (head,jaw):
  ev=o.evaluated_get(dg);me=ev.to_mesh();me.calc_loop_triangles()
  pos=[ev.matrix_world@v.co for v in me.vertices];tri=[tuple(t.vertices) for t in me.loop_triangles]
  ev.to_mesh_clear()
  out[o.name]={'p':pos,'tri':tri,'bvh':BVHTree.FromPolygons(pos,tri,all_triangles=True)}
 return out
base=surfaces()
def anchor(s,p):
 co,no,idx,d=s['bvh'].find_nearest(p);ids=s['tri'][idx];a,b,c=[s['p'][i] for i in ids]
 v0=b-a;v1=c-a;v2=co-a;d00=v0.dot(v0);d01=v0.dot(v1);d11=v1.dot(v1);d20=v2.dot(v0);d21=v2.dot(v1);den=d00*d11-d01*d01
 if abs(den)<1e-16:raise RuntimeError('degenerate attachment triangle')
 v=(d11*d20-d01*d21)/den;w=(d00*d21-d01*d20)/den
 return (ids,(1-v-w,v,w)),co,no,d
def anchored(s,a):
 ids,w=a;xx=[s['p'][i] for i in ids];p=sum((v*t for v,t in zip(xx,w)),Vector());n=(xx[1]-xx[0]).cross(xx[2]-xx[0]).normalized()
 return p,n
def mat_patch():
 m=bpy.data.materials.new('Cinema 17 | Soft warm follicle pigment');m.use_nodes=True
 n=m.node_tree.nodes;l=m.node_tree.links;n.clear();a=n.new('ShaderNodeAttribute');a.attribute_name='LP follicle opacity'
 b=n.new('ShaderNodeBsdfPrincipled');b.inputs['Base Color'].default_value=(.095,.037,.014,1);b.inputs['Roughness'].default_value=.79;b.inputs['Specular'].default_value=.19
 tr=n.new('ShaderNodeBsdfTransparent');mix=n.new('ShaderNodeMixShader');out=n.new('ShaderNodeOutputMaterial')
 l.new(a.outputs['Fac'],mix.inputs[0]);l.new(tr.outputs[0],mix.inputs[1]);l.new(b.outputs[0],mix.inputs[2]);l.new(mix.outputs[0],out.inputs['Surface'])
 m.diffuse_color=(.095,.037,.014,1);m.blend_method='HASHED';m.shadow_method='HASHED'
 return m
def mat_fibre():
 m=bpy.data.materials.new('Cinema 17 | Tapered keratin vibrissae');m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links
 a=n.new('ShaderNodeVertexColor');a.layer_name='LP vibrissa pigment'
 b=n.get('Principled BSDF');l.new(a.outputs['Color'],b.inputs['Base Color']);b.inputs['Roughness'].default_value=.54;b.inputs['Specular'].default_value=.29;b.inputs['Sheen'].default_value=.2;b.inputs['Metallic'].default_value=0
 return m
pm=mat_patch();fm=mat_fibre()
def mesh_obj(name,verts,faces,mat,collection):
 me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.update()
 o=bpy.data.objects.new(name,me);collection.objects.link(o);o.parent=rig;o.matrix_parent_inverse=rig.matrix_world.inverted();o.matrix_world=Matrix.Identity(4)
 me.materials.append(mat)
 for f in me.polygons:f.use_smooth=True
 g=o.vertex_groups.new(name='Head');g.add(list(range(len(verts))),1.0,'REPLACE')
 mod=o.modifiers.new('Head-bone skinning','ARMATURE');mod.object=rig
 return o
def drive_keys(o,states):
 o.shape_key_add(name='Basis')
 for name,verts in zip(keys,states):
  a=o.shape_key_add(name=name)
  for dst,p in zip(a.data,verts):dst.co=p
  drv=a.driver_add('value').driver;drv.type='AVERAGE';v=drv.variables.new();v.name='expression';v.type='SINGLE_PROP'
  v.targets[0].id_type='KEY';v.targets[0].id=jaw.data.shape_keys;v.targets[0].data_path=f'key_blocks["{name}"].value'
samples={}
for name in keys:
 k[name].value=1;samples[name]=surfaces();k[name].value=0
bpy.context.view_layer.update()
report={}
RINGS=41;SIDES=8;PATCHN=20
for side in ('.L','.R'):
 rec=[];pv=[];pf=[];pa=[];fv=[];ff=[];fc=[];pstates=[[] for _ in keys];fstates=[[] for _ in keys]
 for i in range(5):
  old=bpy.data.objects[f'Subtle whisker follicle {i}'+side];wh=bpy.data.objects[f'Tapered muzzle whisker {i}'+side]
  coll=old.users_collection[0];root=old.matrix_world.translation.copy()
  # Determine closest original surface to each follicle. Use actual rest triangle,
  # not the old floating bead; keep lower and upper muzzle origins separate.
  target=min(base,key=lambda n:base[n]['bvh'].find_nearest(root)[3])
  source=base[target];ra,rp,rn,d=anchor(source,root)
  # stable tangent axes on the skin
  tangent=rn.cross(Vector((0,0,1))).normalized()
  if tangent.length<.01:tangent=rn.cross(Vector((1,0,0))).normalized()
  bitan=rn.cross(tangent).normalized()
  patch_anchors=[ra];st=len(pv)
  radius=.0050+(.00045 if i in (1,4) else 0)
  for j,r in enumerate((.0016,.0032,radius)):
   for n in range(PATCHN):
    theta=math.tau*n/PATCHN
    p=rp+r*(math.cos(theta)*tangent+math.sin(theta)*bitan)
    patch_anchors.append(anchor(source,p)[0])
  def patch(ss):
   return [p+n*.00048 for p,n in [anchored(ss,a) for a in patch_anchors]]
  pv.extend(patch(source));pa.extend([.94]+[.72]*PATCHN+[.24]*PATCHN+[0.0]*PATCHN)
  for j in range(PATCHN):
   jn=(j+1)%PATCHN
   pf.append((st,st+1+j,st+1+jn))
   for rr in range(2):
    a=st+1+rr*PATCHN;pf.append((a+j,a+PATCHN+j,a+PATCHN+jn,a+jn))
  for n,name in enumerate(keys):pstates[n].extend(patch(samples[name][target]))
  # New tapered strands follow the original swept direction, with a smooth
  # curve departing from the actual surface. No spherical root or metal sheen.
  orig=[wh.matrix_world@p.co for p in wh.data.splines[0].bezier_points]
  delta=rp-orig[0];p0=rp+rn*.0010;p1=p0+rn*.028+(orig[1]-orig[0])*.25
  p2=orig[2]+delta*.50;p3=orig[3]+delta*.35
  def centers():
   return [((1-t)**3*p0+3*(1-t)**2*t*p1+3*(1-t)*t*t*p2+t**3*p3) for t in [j/(RINGS-1) for j in range(RINGS)]]
  cs=centers();start=len(fv)
  for j,p in enumerate(cs):
   t=j/(RINGS-1);dr=(cs[min(j+1,RINGS-1)]-cs[max(j-1,0)]).normalized()
   u=dr.cross(Vector((0,0,1))).normalized();v=dr.cross(u).normalized()
   rad=(.00138-.00013*(i%3))*((1-t)**1.17)+.00006
   col0=Vector((.19,.075,.026));col1=Vector((.54,.315,.14));fcol=col0.lerp(col1,t**.55)
   for n in range(SIDES):
    theta=math.tau*n/SIDES;fv.append(p+rad*(math.cos(theta)*u+math.sin(theta)*v));fc.append((*fcol,1))
  for j in range(RINGS-1):
   for n in range(SIDES):a=start+j*SIDES;nn=(n+1)%SIDES;ff.append((a+n,a+nn,a+SIDES+nn,a+SIDES+n))
  # Translate the whole strand with the same barycentric contact displacement,
  # add a small normal change at its root to keep its first ring attached.
  for n,name in enumerate(keys):
   qp,qn=anchored(samples[name][target],ra);move=qp-rp+(qn-rn)*.001
   fstates[n].extend([p+move for p in fv[start:]])
  rec.append({'index':i,'target':target,'old_root_distance_BU':d,'root_anchor':{'ids':list(ra[0]),'weights':list(ra[1])},'patch_center_index':st,'whisker_ring_index':start,'strand_rings':RINGS,'strand_sides':SIDES})
  old.hide_render=True;old.hide_viewport=True;wh.hide_render=True;wh.hide_viewport=True
 patchob=mesh_obj('Cinema 17 • surface follicle pigment '+side,pv,pf,pm,coll)
 attr=patchob.data.attributes.new('LP follicle opacity','FLOAT','POINT')
 for a,val in zip(attr.data,pa):a.value=val
 drive_keys(patchob,pstates)
 fiberob=mesh_obj('Cinema 17 • rooted tapered vibrissae '+side,fv,ff,fm,coll)
 color=fiberob.data.color_attributes.new(name='LP vibrissa pigment',type='FLOAT_COLOR',domain='POINT')
 for a,val in zip(color.data,fc):a.color=val
 drive_keys(fiberob,fstates)
 patchob['Cinema 17']='Surface-triangle anchored pigment patches; original bead spheres retained hidden.'
 fiberob['Cinema 17']='Fine swept tapered whisker meshes with expression-following root offsets; original curves retained hidden.'
 report[side]=rec
for name,val in zip(keys,original_values):k[name].value=val
rig.data.pose_position=old_pose;bpy.context.view_layer.update()
Path('qa/attachment_manifest.json').write_text(json.dumps(report,indent=2))
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(sys.argv[-1]).resolve()),compress=True)
