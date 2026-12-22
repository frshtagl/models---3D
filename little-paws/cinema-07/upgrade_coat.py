"""Cinema 07 — layered body and face/paw underfur. Original procedures, Blender 3.6.23.
Usage: blender -b Cinema06.blend --python-exit-code 7 --python upgrade_coat.py -- output.blend
Original nine particle systems are retained with their original names. Three more
short native layers target the bulk coat, face and paw dorsal sides; contacts
and other surfaces are not altered. No external textures or geometry edits.
"""
import bpy,sys,math,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from math import exp
def ss(x):
 x=max(0,min(1,x));return x*x*(3-2*x)
def rgba(h):
 a=[int(h[i:i+2],16)/255 for i in (0,2,4)]
 return tuple(v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4 for v in a)+(1,)
def ramp(n,name,points,xy):
 r=n.new('ShaderNodeValToRGB');r.name=r.label=name;r.location=xy;c=r.color_ramp;c.elements.remove(c.elements[1]);c.elements[0].position,c.elements[0].color=points[0]
 for t,col in points[1:]:c.elements.new(t).color=col
 c.interpolation='EASE';return r
def strand_material(m,palette,amount=.62,rough=.48):
 m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links;n.clear()
 out=n.new('ShaderNodeOutputMaterial');out.location=(700,60)
 h=n.new('ShaderNodeHairInfo');h.location=(-750,120)
 ct=ramp(n,'Natural root / midshaft / tip tones',[(0,rgba(palette[0])),(.44,rgba(palette[1])),(1,rgba(palette[2]))],(-520,210));l.new(h.outputs['Intercept'],ct.inputs[0])
 rand=ramp(n,'Individual strand pigment variation',[(0,(.65,.61,.55,1)),(.5,(.96,.91,.85,1)),(1,(1.20,1.14,1.04,1))],(-520,-90));l.new(h.outputs['Random'],rand.inputs[0])
 mix=n.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.location=(-230,170);mix.inputs[0].default_value=.38;l.new(ct.outputs[0],mix.inputs[1]);l.new(rand.outputs[0],mix.inputs[2])
 hair=n.new('ShaderNodeBsdfHairPrincipled');hair.name=hair.label='Directional keratin scattering';hair.parametrization='COLOR';hair.location=(40,-170)
 l.new(mix.outputs[0],hair.inputs['Color']);hair.inputs['Roughness'].default_value=rough;hair.inputs['Radial Roughness'].default_value=.49;hair.inputs['IOR'].default_value=1.55;hair.inputs['Offset'].default_value=math.radians(3)
 b=n.new('ShaderNodeBsdfPrincipled');b.location=(40,230);b.inputs['Roughness'].default_value=.6;b.inputs['Sheen'].default_value=.33;l.new(mix.outputs[0],b.inputs['Base Color'])
 blend=n.new('ShaderNodeMixShader');blend.location=(450,90);blend.inputs[0].default_value=amount;l.new(b.outputs[0],blend.inputs[1]);l.new(hair.outputs[0],blend.inputs[2]);l.new(blend.outputs[0],out.inputs['Surface'])
 m.diffuse_color=rgba(palette[1])
def params(p,children,root,radius,rough1=.003,rough2=.0025,clumping=.045):
 p.rendered_child_count=children;p.root_radius=root;p.radius_scale=radius;p.tip_radius=.012
 p.hair_step=4;p.use_hair_bspline=True;p.child_length=.94
 p.roughness_1=rough1;p.roughness_2=rough2;p.roughness_endpoint=.003;p.clump_factor=clumping
 p.kink_flat=.72
 p.display_percentage=9
def setup_groom(obj,name,palette,count,length,children,mask,root=.28,radius=.0030):
 m=bpy.data.materials.new(name+' | original fiber shader');strand_material(m,palette,.65,.52);obj.data.materials.append(m)
 vg=obj.vertex_groups.new(name=name+' • density');lg=obj.vertex_groups.new(name=name+' • length')
 active=0
 for v in obj.data.vertices:
  p=obj.matrix_local@v.co
  dens,ln=mask(p,v.normal)
  dens=max(0,min(1,dens));ln=max(.04,min(1,ln))
  if dens>.00001:vg.add([v.index],dens,'REPLACE');active+=1
  lg.add([v.index],ln,'REPLACE')
 assert active>0
 bpy.ops.object.select_all(action='DESELECT');obj.select_set(True);bpy.context.view_layer.objects.active=obj
 bpy.ops.object.particle_system_add();ps=obj.particle_systems[-1];ps.name=name;ps.seed=707+len(obj.particle_systems)
 ps.vertex_group_density=vg.name;ps.vertex_group_length=lg.name
 p=ps.settings;p.name=name;p.type='HAIR';p.count=count;p.hair_length=length;p.child_type='INTERPOLATED';p.child_nbr=0;p.material=len(obj.data.materials)
 p.use_modifier_stack=True;params(p,children,root,radius,.0022,.0018,.025);p.kink='NO';p.child_length_threshold=.25
 return {'guides':count,'children':children,'active_vertices':active,'length_BU':length}
body=bpy.data.objects['Puppy_Body_Skin'];head=bpy.data.objects['Cranium • crown, brow, cheeks and nasal bridge'];muzzle=bpy.data.objects['Soft cream lip pads and lower muzzle']
# Refine the five original body/face fiber systems. Existing density and length
# groups stay unchanged, with the original eye, lip and sole clearance masks.
settings={
 'Continuous golden guard coat':(7700,23,.37,.0036,('9C6237','C38B54','D7A36C'),.64,.48),
 'Velvet cream bib and chest undercoat':(3200,16,.34,.0030,('B68C59','DAC093','EBD2A1'),.62,.52),
 'Fine clean-faced golden head coat':(3000,18,.33,.0032,('9A6138','C58C53','DBAD77'),.63,.46),
 'Soft retriever cheek furnishings':(1600,16,.34,.0031,('AE7846','D0A06A','E3BA83'),.62,.49),
 'Short uncluttered cream muzzle':(1350,14,.31,.0028,('BB8E52','D8AF78','EBCF9F'),.60,.52)}
report={}
for obj in (body,head,muzzle):
 for ps in obj.particle_systems:
  p=ps.settings
  cnt,chi,r,scale,pal,amt,rough=settings[ps.name]
  before=p.count;p.count=cnt;params(p,chi,r,scale,.0028,.0022,.04 if 'guard' in ps.name else .045)
  if p.kink=='WAVE':p.kink_amplitude*=.74;p.kink_frequency=1.22
  strand_material(obj.data.materials[p.material-1],pal,amt,rough)
  report[ps.name]={'before_guides':before,'guides':cnt,'children':chi}
# Add a blanket of short, fine fluff, taper at distal legs and avoid pad region.
def bulk(p,n):
 x,y,z=p
 chest=exp(-((x-.98)/.57)**2)*ss((2.55-z)/.55)*ss((z-.34)/.88)
 # blend to less density where existing pale bib supplies a distinct undercoat.
 den=ss((z-.53)/.66)*(.86-.45*chest)
 ln=.50+.50*ss((z-.55)/1.65)
 return den,ln
report['Cinema 07 • dense short body underfur']=setup_groom(body,'Cinema 07 • dense short body underfur',('A97543','C48F5A','D9AC75'),4700,.084,15,bulk,.26,.0028)
# Paw-local fleece only on dorsal and lateral surfaces. No growth below
# z=.097 BU, far shorter around pad borders, with exact zero density on underside normals.
def paws(p,n):
 x,y,z=p
 inside=ss((abs(y)-.22)/.11);near=ss((abs(x)-.69)/.5)
 lower=ss((z-.097)/.028);upper=ss((.62-z)/.20)
 slope=ss((n.z+.56)/.76)
 den=inside*near*lower*upper*slope
 ln=.23+.77*ss((z-.105)/.30)
 return den,ln
report['Cinema 07 • fine dorsal paw fleece']=setup_groom(body,'Cinema 07 • fine dorsal paw fleece',('C69B63','DCBA84','E6C89A'),4000,.049,22,paws,.26,.0027)
# Face mask conservatively leaves bare skin immediately around eye and muzzle joins.
def face(p,n):
 x,y,z=p
 gaze=((x-2.36)/.258)**2+((abs(y)-.39)/.163)**2+((z-2.78)/.231)**2
 clear=ss((gaze-1.02)/.78)
 front=ss((2.78-x)/.29)
 # taper towards soft muzzle, retain open mouth region and nose leather.
 lower=ss((z-2.39)/.17)
 den=clear*front*lower*.95
 ln=(.46+.54*ss((2.63-x)/.62))*(.68+.32*clear)
 return den,ln
report['Cinema 07 • short facial underfur']=setup_groom(head,'Cinema 07 • short facial underfur',('B17B47','CC9A62','DEB280'),2400,.043,17,face,.24,.0025)
for sc in bpy.data.scenes:
 if 'groom_guides' in sc:
  sc['groom_guides']=sum(ps.settings.count for ob in sc.objects for ps in ob.particle_systems)
 if 'nominal_hero_children_plus_guides' in sc:
  sc['nominal_hero_children_plus_guides']=sum(ps.settings.count*(1+ps.settings.rendered_child_count) for ob in sc.objects for ps in ob.particle_systems)
body['Cinema 07']='Fine guard fibers, dense short bulk underfur and short dorsal paw fleece. Sole masks exclude weight-bearing surface; rig and body mesh unchanged.'
head['Cinema 07']='Close-spaced secondary fine facial fibers with explicit orbital, nose and mouth clearance envelopes.'
Path('qa').mkdir(exist_ok=True);Path('qa/coat_upgrade.json').write_text(json.dumps(report,indent=2))
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(sys.argv[-1]).resolve()),compress=True)
print(json.dumps(report,indent=2))
