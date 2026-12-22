"""Cinema 06 — soft pinna and tail contours, topology-aware skin weights and fine feather shaders.
Blender 3.6.23; keeps original UV/face connectivity, all groom emitters, all rig/shape key actions.
Usage: blender -b previous.blend --python-exit-code 7 --python upgrade_feathers.py -- output.blend [master|asset]
"""
import bpy,sys,math,json,numpy as np
from pathlib import Path
from mathutils import Vector
args=sys.argv[sys.argv.index('--')+1:];mode=args[1]
s=bpy.context.scene;rig=bpy.data.objects['Little Paws | canine rig']
objs=[bpy.data.objects[n] for n in ('Pendant ear • groom surface .L','Pendant ear • groom surface .R','Tail skin')]
frames=[1,183,270,341,597,690,931,957,1178,1350,1519,1800]
def ss(x):
 x=np.clip(x,0,1);return x*x*(3-2*x)
def deform_info(o):
 ids=[g.index for g in o.vertex_groups if rig.data.bones.get(g.name) and rig.data.bones[g.name].use_deform]
 w=np.zeros((len(o.data.vertices),len(ids)))
 for v in o.data.vertices:
  for g in v.groups:
   if g.group in ids:w[v.index,ids.index(g.group)]=g.weight
 return ids,w
def edit_shape(o):
 n=28 if o.name=='Tail skin' else 34
 p=np.array([v.co[:] for v in o.data.vertices])
 rs=p.reshape(-1,n,3)
 ctr=rs.mean(axis=1)
 t=np.linspace(0,1,len(rs))
 if n==34:
  # Fuller distal spoon shape, gentle mid-rim thickness, attachment and last cap fixed.
  env=ss((t-.18)/.32)*ss((.97-t)/.26)
  d=rs-ctr[:,None,:]
  d[:,:,0]*=(.085*env)[:,None];d[:,:,1]*=(.10*env)[:,None];d[:,:,2]=0
  # A small lower-lobe sweep; mirrored and smoothly ramped to zero at the tip.
  d[:,:,0]+=(.016*env*np.sin(np.pi*t))[:,None]
 else:
  # Tapered fuller center, exactly preserve proximal ring and terminal point.
  env=ss((t-.09)/.25)*ss((.98-t)/.28)
  d=(rs-ctr[:,None,:])*(.115*env[:,None,None])
 d=d.reshape(-1,3)
 if o.data.shape_keys:
  # offset every key by the same vector; preserving the exact old relative displacement.
  for k in o.data.shape_keys.key_blocks:
   for i,v in enumerate(k.data):v.co+=Vector(d[i])
  for i,v in enumerate(o.data.vertices):v.co=o.data.shape_keys.key_blocks[0].data[i].co
 else:
  for i,v in enumerate(o.data.vertices):v.co+=Vector(d[i])
 o.data.update()
 # Store normalized longitudinal coordinate independent of pose.
 attr=o.data.attributes.get('Cinema feather length coordinate') or o.data.attributes.new(name='Cinema feather length coordinate',type='FLOAT',domain='POINT')
 attr.data.foreach_set('value',np.repeat(t,n).astype(np.float32))
 return float(np.max(np.linalg.norm(d,axis=1)))
def graph_smooth(o,steps):
 ids,W=deform_info(o)
 p=np.array([v.co[:] for v in o.data.vertices])
 n=28 if o.name=='Tail skin' else 34
 t=np.repeat(np.linspace(0,1,len(p)//n),n)
 E=np.array([e.vertices[:] for e in o.data.edges]);a,b=E.T
 length=np.linalg.norm(p[a]-p[b],axis=1)
 i=np.r_[a,b];j=np.r_[b,a];k=1/np.maximum(np.r_[length,length],.01);den=np.bincount(i,weights=k,minlength=len(p))
 mask=ss((t-(.07 if n==28 else .19))/.24)*ss((1.01-t)/.12)
 active=mask>.001
 # Diffuse actual edge graph rather than through space, pin insertion rows.
 A=W/W.sum(axis=1)[:,None]
 for _ in range(steps):
  B=np.stack([np.bincount(i,weights=k*A[j,l],minlength=len(p))/den for l in range(A.shape[1])],axis=1)
  A+=.52*mask[:,None]*(B-A)
 A[A<.0005]=0;A/=A.sum(axis=1)[:,None];A[~active]=W[~active]
 return ids,W,A,active
def write_weights(o,ids,A,active):
 vlist=np.flatnonzero(active).tolist()
 for k,idx in enumerate(ids):
  group=o.vertex_groups[idx];group.remove(vlist)
  for v in vlist:
   if A[v,k]>0:group.add([v],float(A[v,k]),'REPLACE')
 o.data.update()
def rgba(h):
 vals=[int(h[i:i+2],16)/255 for i in (0,2,4)]
 return tuple(v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4 for v in vals)+(1,)
def ramp(n,name,stops,xy):
 r=n.new('ShaderNodeValToRGB');r.name=r.label=name;r.location=xy
 c=r.color_ramp;c.elements.remove(c.elements[1]);c.elements[0].position,c.elements[0].color=stops[0]
 for q,col in stops[1:]:c.elements.new(q).color=col
 c.interpolation='EASE';return r
def skin_shader(m,ear):
 n=m.node_tree.nodes;l=m.node_tree.links;b=n.get('Principled BSDF')
 a=n.new('ShaderNodeAttribute');a.attribute_name='Cinema feather length coordinate';a.location=(-620,230)
 col=ramp(n,'Natural base-to-tip pigment',[(0,rgba('82502E' if ear else 'A46535')),(.46,rgba('A66A3B' if ear else 'B47C40')),(1,rgba('C99153' if ear else 'D0A368'))],(-400,230))
 l.new(a.outputs['Fac'],col.inputs[0])
 tex=n.new('ShaderNodeTexCoord');tex.location=(-620,-170);no=n.new('ShaderNodeTexNoise');no.location=(-400,-170);no.inputs['Scale'].default_value=92;no.inputs['Detail'].default_value=2;l.new(tex.outputs['Object'],no.inputs[0])
 variation=ramp(n,'Subtle undercoat pigment variation',[(.12,(.76,.70,.62,1)),(.9,(1.13,1.10,1.05,1))],(-160,-90));l.new(no.outputs['Fac'],variation.inputs[0])
 mix=n.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=.30;mix.location=(80,240);l.new(col.outputs[0],mix.inputs[1]);l.new(variation.outputs[0],mix.inputs[2]);l.new(mix.outputs[0],b.inputs['Base Color'])
 b.inputs['Roughness'].default_value=.63;b.inputs['Subsurface'].default_value=.045
 bump=n.new('ShaderNodeBump');bump.location=(90,-130);bump.inputs['Distance'].default_value=.0008;bump.inputs['Strength'].default_value=.21;l.new(no.outputs['Fac'],bump.inputs['Height']);l.new(bump.outputs[0],b.inputs['Normal'])
def hair_shader(m,kind):
 n=m.node_tree.nodes;l=m.node_tree.links;old=n.get('Principled BSDF');out=n.get('Material Output')
 hi=next((x for x in n if x.type=='HAIR_INFO'),None)
 if not hi:hi=n.new('ShaderNodeHairInfo')
 hi.location=(-850,120)
 # Warm original honey palette matched to body, darker roots, pale fine tips.
 colors={'ear':('81502C','BE8047','DCA569'),'tail':('A36535','C7894A','E3B779'),'under':('B88A53','D5AC74','F0CF98')}[kind]
 col=ramp(n,'Feather strand root / midshaft / sunlit tip',[(0,rgba(colors[0])),(.43,rgba(colors[1])),(1,rgba(colors[2]))],(-590,200));l.new(hi.outputs['Intercept'],col.inputs[0])
 rand=ramp(n,'Individual strand pigment variation',[(0,(.63,.59,.53,1)),(.52,(.96,.91,.85,1)),(1,(1.20,1.14,1.04,1))],(-590,-100));l.new(hi.outputs['Random'],rand.inputs[0])
 mix=n.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=.42;mix.location=(-300,100);l.new(col.outputs[0],mix.inputs[1]);l.new(rand.outputs[0],mix.inputs[2])
 l.new(mix.outputs[0],old.inputs['Base Color']);old.inputs['Roughness'].default_value=.52
 h=n.new('ShaderNodeBsdfHairPrincipled');h.name=h.label='Directional keratin scattering';h.parametrization='COLOR';h.location=(20,-150)
 l.new(mix.outputs[0],h.inputs['Color']);h.inputs['Roughness'].default_value=.43;h.inputs['Radial Roughness'].default_value=.47
 h.inputs['IOR'].default_value=1.55;h.inputs['Offset'].default_value=math.radians(3)
 if 'Coat' in h.inputs:h.inputs['Coat'].default_value=.17
 blend=n.new('ShaderNodeMixShader');blend.name=blend.label='Fiber scattering / soft legacy coat balance';blend.location=(350,90);blend.inputs[0].default_value=.68
 l.new(old.outputs[0],blend.inputs[1]);l.new(h.outputs[0],blend.inputs[2]);l.new(blend.outputs[0],out.inputs[0])
def adjust_hair(o):
 for ps in o.particle_systems:
  p=ps.settings;kind='ear' if o.name.startswith('Pendant') else 'under' if 'underside' in ps.name else 'tail'
  hair_shader(o.data.materials[p.material-1],kind)
  p.rendered_child_count={'ear':16,'tail':15,'under':14}[kind]
  p.root_radius={'ear':.37,'tail':.38,'under':.36}[kind]
  p.tip_radius=.013
  p.hair_step=4
  p.use_hair_bspline=True
  p.roughness_1=.0034;p.roughness_2=.0028;p.roughness_endpoint=.004
  p.clump_factor={'ear':.068,'tail':.052,'under':.085}[kind]
  p.child_length=.94
  if kind=='ear':p.hair_length=.255;p.kink_amplitude=.007;p.kink_frequency=1.18
  elif kind=='tail':p.hair_length=.236
  else:p.hair_length=.337;p.kink_amplitude=.0085;p.kink_frequency=1.20

def distal_tuft(o):
 """Original lightweight, surface-rooted tapered tubes. Each inherits its root weights."""
 import random
 rand=random.Random(6026)
 skin=np.array([v.co[:] for v in o.data.vertices],dtype=float).reshape(36,28,3)
 ctr=skin.mean(axis=1);ids,W=deform_info(o);W=W.reshape(36,28,-1)
 vs=[];faces=[];colors=[];weights=[]
 col0=np.array(rgba('A66C3C'));col1=np.array(rgba('DFB176'))
 for i in range(640):
  # Bias a close-combed fringe toward the tiny terminal cap. Sample the existing skin.
  j=28+7*(rand.random()**.62);j0=min(34,int(j));u=j-j0
  ang=28*rand.random();k=int(ang)%28;v=ang-int(ang);kn=(k+1)%28
  p0=skin[j0,k]*(1-v)+skin[j0,kn]*v;p1=skin[j0+1,k]*(1-v)+skin[j0+1,kn]*v
  root=Vector(p0*(1-u)+p1*u)
  center=Vector(ctr[j0]*(1-u)+ctr[j0+1]*u)
  flow=Vector(ctr[min(35,j0+2)]-ctr[max(0,j0-1)]).normalized()
  radial=(root-center).normalized()
  # Roots sit just under the skin; hair direction sweeps toward the tip.
  root-=radial*.002
  wt=(W[j0,k]*(1-v)+W[j0,kn]*v)*(1-u)+(W[j0+1,k]*(1-v)+W[j0+1,kn]*v)*u;wt=wt/wt.sum()
  length=.11+.085*rand.random();rise=.03+.038*rand.random()
  side=flow.cross(radial).normalized()
  sw=(rand.random()-.5)*.022;phase=rand.random()*math.tau
  coords=[]
  for m in range(7):
   t=m/6
   coords.append(root+flow*(length*t)+radial*(rise*math.sin(t*math.pi*.5)) + side*(sw*t*t+.003*math.sin(phase+3*t)*t))
  base=len(vs);jitter=.86+.24*rand.random()
  for m,point in enumerate(coords):
   t=m/6;tan=(coords[min(6,m+1)]-coords[max(0,m-1)]).normalized()
   U=tan.cross(radial)
   if U.length<.00001:U=tan.cross(Vector((0,1,0)))
   U.normalize();V=tan.cross(U).normalized()
   rr=(.00118*(1-t)**.78+.00008)*(.80+.35*rand.random())
   c=(col0*(1-t)+col1*t);c[:3]*=jitter;c[3]=1
   for k0 in range(5):
    an=math.tau*k0/5;vs.append(tuple(point+rr*(math.cos(an)*U+math.sin(an)*V)));colors.append(tuple(c));weights.append(wt)
  for m in range(6):
   for k0 in range(5):faces.append((base+m*5+k0,base+m*5+(k0+1)%5,base+(m+1)*5+(k0+1)%5,base+(m+1)*5+k0))
 mesh=bpy.data.meshes.new('Cinema 06 | tapered fine tail fibers');mesh.from_pydata(vs,[],faces);mesh.update()
 obj=bpy.data.objects.new('Cinema 06 • distal tail tip fur',mesh);o.users_collection[0].objects.link(obj)
 obj.parent=rig;obj.matrix_local=o.matrix_local.copy()
 for k,idx in enumerate(ids):
  vg=obj.vertex_groups.new(name=o.vertex_groups[idx].name)
  for i,w in enumerate(weights):
   if w[k]>.00001:vg.add([i],float(w[k]),'REPLACE')
 mo=obj.modifiers.new('Tail follower skin deformation','ARMATURE');mo.object=rig;mo.use_deform_preserve_volume=True
 ca=mesh.color_attributes.new(name='Tail fiber pigments',type='FLOAT_COLOR',domain='POINT');ca.data.foreach_set('color',np.asarray(colors,dtype=np.float32).ravel())
 mat=bpy.data.materials.new('Cinema 06 | tail tip fine keratin fiber');mat.use_nodes=True
 n=mat.node_tree.nodes;l=mat.node_tree.links;b=n.get('Principled BSDF');attr=n.new('ShaderNodeVertexColor');attr.layer_name=ca.name;l.new(attr.outputs[0],b.inputs['Base Color']);b.inputs['Roughness'].default_value=.53;b.inputs['Sheen'].default_value=.31
 mesh.materials.append(mat)
 for p in mesh.polygons:p.use_smooth=True
 obj['role']='Finely aligned distal tail tuft; 640 surface-rooted tapered fibres, follows tail bone weights.'
 return obj

orig=s.frame_current
report={}
# Quantify trial smoothing on the original surface in sampled poses. No groom or subd topology involved here.
for o in objs:
 mods=[(m,m.show_viewport) for m in o.modifiers if m.type!='ARMATURE']
 for m,_ in mods:m.show_viewport=False
 ids,W,A,active=graph_smooth(o,6)
 E=np.array([e.vertices[:] for e in o.data.edges]);a,b=E.T
 rest=np.array([v.co[:] for v in o.data.vertices]);length=np.linalg.norm(rest[a]-rest[b],axis=1)
 def evaluate():
  vals=[]
  for f in frames:
   s.frame_set(f);bpy.context.view_layer.update()
   ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get());assert len(ev.data.vertices)==len(rest)
   P=np.array([v.co[:] for v in ev.data.vertices]);e=np.abs(np.log(np.maximum(np.linalg.norm(P[a]-P[b],axis=1)/length,1e-7)))
   vals.extend(e[(active[a]|active[b])])
  return [float(np.mean(vals)),float(np.quantile(vals,.95)),float(np.quantile(vals,.99))]
 if mode=='master':
  base=evaluate();write_weights(o,ids,A,active);candidate=evaluate()
  take=candidate[2]<=base[2] and candidate[0]<=base[0]*1.03
  if not take:write_weights(o,ids,W,active)
  report[o.name]={'baseline':base,'candidate':candidate,'accepted':bool(take)}
 else:
  prev=json.loads(Path('qa/weight_selection.json').read_text()) if Path('qa/weight_selection.json').is_file() else {};take=prev.get(o.name,{}).get('accepted',False)
  if take:write_weights(o,ids,A,active)
  report[o.name]={'accepted':take}
 for m,v in mods:m.show_viewport=v
 s.frame_set(orig)
 # Move each base and corresponding morph key together, then add surface & hair shaders.
 report[o.name]['max_contour_shift_BU']=edit_shape(o)
 o['Cinema 06']='Soft contour additive across all morphs; retained emitter topology and insertion. Fine directional feather shading.'
seen=set()
for o in objs:
 m=o.data.materials[0]
 if m.name not in seen:skin_shader(m,o.name.startswith('Pendant'));seen.add(m.name)
 adjust_hair(o)
distal_tuft(bpy.data.objects['Tail skin'])
# Material slots remain fixed; original guide count unchanged, update informational children count.
for sc in bpy.data.scenes:
 if 'nominal_hero_children_plus_guides' in sc:
  sc['nominal_hero_children_plus_guides']=sum(ps.settings.count*(1+ps.settings.rendered_child_count) for ob in sc.objects for ps in ob.particle_systems)
if mode=='master':Path('qa/weight_selection.json').write_text(json.dumps(report,indent=2))
else:Path('qa/asset_upgrade.json').write_text(json.dumps(report,indent=2))
s.frame_set(orig)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(args[0]).resolve()),compress=True)
print(json.dumps(report,indent=2))
