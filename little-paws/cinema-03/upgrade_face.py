"""Little Paws Cinema 03: integrated upper lids and edit-friendly expression keys."""
import bpy,sys,math
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
assert bpy.app.version==(3,6,23)
rig=bpy.data.objects['Little Paws | canine rig']
scene=bpy.context.scene; saved_frame=scene.frame_current
head=bpy.data.objects['Cranium • crown, brow, cheeks and nasal bridge']
rig.data.pose_position='REST';bpy.context.view_layer.update()
tree=BVHTree.FromObject(head,bpy.context.evaluated_depsgraph_get())
def ss(a,b,t):
 u=max(0,min((t-a)/(b-a),1));return u*u*(3-2*u)
M=bpy.data.materials['LP | Cinema eyelid skin']; coat=bpy.data.materials['LP | Warm gold head']
# Blend the existing procedural eyelid shader into the head's base color at its outer edge.
if not M.get('integrated_margin'):
 T=M.node_tree;b=T.nodes.get('Principled BSDF');orig=b.inputs['Base Color'].links[0].from_socket
 a=T.nodes.new('ShaderNodeAttribute');a.attribute_name='LP lid seam feather';a.label='Soft transition to head coat';a.location=(-540,-440)
 k=T.nodes.new('ShaderNodeMixRGB');k.label='Cranium to eyelid pigment';k.location=(115,270)
 k.inputs[2].default_value=coat.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value
 T.links.new(a.outputs['Fac'],k.inputs[0]);T.links.new(orig,k.inputs[1]);T.links.new(k.outputs[0],b.inputs['Base Color'])
 M['integrated_margin']=True
for sign,side in [(1,'.L'),(-1,'.R')]:
 n=Vector((.47,sign*.86,.18)).normalized();u=Vector((.877,-sign*.479,0)).normalized();v=n.cross(u)*(-sign);v.normalize()
 c=Vector((2.309,sign*.281,2.763))-n*.024
 lid=bpy.data.objects['Upper eyelid • Blink key '+side]
 prev=lid.data.shape_keys;tempo=prev.animation_data.action.copy() if prev.animation_data and prev.animation_data.action else None
 surface=bpy.data.meshes.new('Cinema 03 • integrated lid quads '+side)
 # Extend corners beyond visible globe and blend patch into the forehead.
 NX=65;NY=26
 def get(xn,t,kind):
  x=xn*.155; span=math.sqrt(max(0,1-(xn*.984)**2))
  sep=.084*span-.008*xn
  if kind=='Blink':sep=-(.082*span)-.008*xn
  if kind=='Soft squint':sep=.047*span-.008*xn
  if kind=='Curious brow lift':sep=.107*span-.009*xn
  upper=.204*span+.030-.008*xn
  y=sep+(upper-sep)*t
  start=c+u*x+v*y
  hit,*_=tree.ray_cast(start+n*.6,-n,1.45)
  skin=(hit-start).dot(n) if hit is not None else .057
  rho=math.sqrt((x/.136)**2+(y/.10744)**2)
  globe=.144*max(.003,1-rho*rho)**.32
  active=max(skin+.004,globe+(.015 if kind=='Blink' else .009)+.004*math.sin(t*math.pi)*span)
  blend=max(ss(.77,1.0,abs(xn)),ss(.63,1.02,rho)*ss(.18,.89,t),ss(.65,1,t))
  if kind=='Blink':blend *= ss(.984,1.235,rho)
  depth=(1-blend)*active+blend*(skin-.007)
  return start+n*depth
 coords=[(-1+2*i/(NX-1),j/(NY-1)) for i in range(NX) for j in range(NY)]
 quads=[(i*NY+j,(i+1)*NY+j,(i+1)*NY+j+1,i*NY+j+1) for i in range(NX-1) for j in range(NY-1)]
 if u.cross(v).dot(n)<0:quads=[tuple(reversed(f)) for f in quads]
 surface.from_pydata([get(x,t,'Basis') for x,t in coords],[],quads);surface.materials.append(M);surface.update()
 a=surface.attributes.new('LP lid seam feather','FLOAT','POINT')
 for d,(x,t) in zip(a.data,coords):d.value=max(ss(.48,1,t),ss(.64,1,abs(x)))
 prior=lid.data
 lid.shape_key_clear()
 bpy.context.preferences.filepaths.save_version=0
 lid.data=surface
 if prior.users==0:bpy.data.meshes.remove(prior)
 for p in surface.polygons:p.use_smooth=True
 g=lid.vertex_groups.get('Head') or lid.vertex_groups.new(name='Head');g.add(list(range(len(coords))),1,'REPLACE')
 for m in lid.modifiers:
  if m.type=='SUBSURF':m.levels=1;m.render_levels=1
  if m.type=='SOLIDIFY':m.thickness=.0020;m.offset=-1
 tags=['Basis','Blink','Soft squint','Curious brow lift']
 for tag in tags:
  k=lid.shape_key_add(name=tag,from_mix=False)
  if tag!='Basis':
   k.slider_min=0;k.slider_max=1
   for p,(x,t) in zip(k.data,coords):p.co=get(x,t,tag)
 if tempo:lid.data.shape_keys.animation_data_create().action=tempo
 lid['expression_keys']='Blink is animated; Soft squint and Curious brow lift are unkeyed for editing.'
 old=bpy.data.objects['Upper eyelid line '+side];old.hide_render=True;old.hide_viewport=True
 # Thin curved edge travels exactly with all three lid shapes.
 collections=list(lid.users_collection)
 mesh=bpy.data.meshes.new('Upper waterline tube '+side)
 lip=bpy.data.objects.new('Cinema 03 • flexible upper waterline '+side,mesh)
 for cl in collections:cl.objects.link(lip)
 lip.parent=rig
 segs=61;sides=8
 def margin(tag):
  verts=[]
  for i in range(segs):
   x=-.88+1.76*i/(segs-1);a=get(x,0,tag);edge=get(x,.009,tag);dv=(edge-a).normalized()
   radius=.0030*(.30+.70*math.sin(math.pi*i/(segs-1))**.52)
   for j in range(sides):
    q=math.tau*j/sides;verts.append(a+n*(.0009+radius*math.cos(q))+dv*(.0010+radius*math.sin(q)))
  return verts
 fq=[(i*sides+j,(i+1)*sides+j,(i+1)*sides+(j+1)%sides,i*sides+(j+1)%sides) for i in range(segs-1) for j in range(sides)]
 mesh.from_pydata(margin('Basis'),[],fq);mesh.materials.append(bpy.data.materials['LP | Warm lower waterline'])
 for p in mesh.polygons:p.use_smooth=True
 vg=lip.vertex_groups.new(name='Head');vg.add(list(range(len(mesh.vertices))),1,'REPLACE')
 ar=lip.modifiers.new('Follow existing canine rig','ARMATURE');ar.object=rig;ar.use_deform_preserve_volume=True
 for tag in tags:
  k=lip.shape_key_add(name=tag,from_mix=False)
  if tag=='Basis':continue
  for p,val in zip(k.data,margin(tag)):p.co=val
  f=k.driver_add('value');dr=f.driver;dr.type='AVERAGE';a=dr.variables.new();a.name='lid_key';a.type='SINGLE_PROP'
  tg=a.targets[0];tg.id_type='KEY';tg.id=lid.data.shape_keys;tg.data_path='key_blocks["'+tag+'"].value'
rig.data.pose_position='POSE';scene.frame_set(saved_frame)
bpy.ops.wm.save_as_mainfile(filepath=str(Path(sys.argv[-1]).resolve()),compress=True)
