"""Original, texture-free radial iris and eyelid detail. Apply to Cinema 01 in Blender 3.6.23."""
import bpy,sys,math
from mathutils import Vector
from pathlib import Path
assert bpy.app.version==(3,6,23)
out=Path(sys.argv[-1]).resolve();base=bpy.data.materials['LP | Amber iris, limbus and pupil beneath corneal sheen']
def node(t,id,label,x,y):
 n=t.nodes.new(id);n.label=label;n.location=(x,y);return n
def cv(n,k,v):n.inputs[k].default_value=v
def lk(t,a,x,b,y):t.links.new(a.outputs[x],b.inputs[y])
def ease(a,b,x):
 v=max(0,min(1,(x-a)/(b-a)));return v*v*(3-2*v)
def pal(t,a,src,label,xy,stops):
 n=node(t,'ShaderNodeValToRGB',label,*xy)
 e=n.color_ramp.elements
 for i,(p,c) in enumerate(stops):
  ob=e[i] if i<2 else e.new(p);ob.position=p;ob.color=c
 lk(t,a,src,n,'Fac');return n
t=base.node_tree;t.nodes.clear()
bs=node(t,'ShaderNodeBsdfPrincipled','Eye surface: glazed dielectric, no modeled reflection',830,200)
dest=node(t,'ShaderNodeOutputMaterial','Editable surface',1120,180);lk(t,bs,0,dest,'Surface')
co=node(t,'ShaderNodeVertexColor','Radial pigment: pupil, amber iris, brown limbus',-680,480);co.layer_name='Cinema iris tone'
tex=node(t,'ShaderNodeAttribute','Seamless iris coordinates • tangent frame',-930,200);tex.attribute_name='Cinema iris field'
mask=node(t,'ShaderNodeAttribute','Iris only: no fibers on pupil',-920,-260);mask.attribute_name='Cinema iris mask'
n=node(t,'ShaderNodeTexNoise','Fine radial iris fibers',-660,155);cv(n,'Scale',19);cv(n,'Detail',3.4);cv(n,'Roughness',.68);lk(t,tex,'Vector',n,'Vector')
mod=pal(t,n,'Fac','Fibre density tint',(-421,155),[(.18,(.48,.40,.35,1)),(.79,(1,.93,.82,1)),(.52,(.81,.75,.68,1))])
mix=node(t,'ShaderNodeMixRGB','Pigment modulation restricted to iris',80,340);mix.blend_type='MULTIPLY';lk(t,mask,'Fac',mix,0);lk(t,co,'Color',mix,1);lk(t,mod,'Color',mix,2);lk(t,mix,0,bs,'Base Color')
cv(bs,'Roughness',.215);cv(bs,'Clearcoat',.64);cv(bs,'Clearcoat Roughness',.103);cv(bs,'IOR',1.382);cv(bs,'Specular',.27)
base['cinema_pass']='02: procedural original radial iris; geometry unchanged'
for name in [o.name for o in bpy.data.objects if o.name.startswith('Glazed amber canine eye ')]:
 o=bpy.data.objects[name];sign=1 if name.endswith('.L') else -1
 axis=Vector((.47,sign*.86,.18)).normalized();u=Vector((.877,-sign*.479,0)).normalized();v=(axis.cross(u)*(-sign)).normalized();center=Vector((2.309,sign*.281,2.763))-axis*.024
 me=o.data
 for key,id0 in [('Cinema iris mask','FLOAT'),('Cinema iris field','FLOAT_VECTOR'),('Cinema iris tone','FLOAT_COLOR')]:
  if key in me.attributes:me.attributes.remove(me.attributes[key])
  me.attributes.new(key,id0,'POINT')
 tone=me.color_attributes['Cinema iris tone'].data;field=me.attributes['Cinema iris field'].data;msk=me.attributes['Cinema iris mask'].data
 for i,o0 in enumerate(me.vertices):
  p=o0.co-center;ux=p.dot(u);uy=p.dot(v)/.79
  rad=math.hypot(ux,uy);a=math.atan2(uy,ux);z=p.dot(axis)
  ae=a+.028*math.sin(13*a)+rad*.36*math.sin(9*a)
  field[i].vector=(math.cos(ae),math.sin(ae),rad*2.4+.028*math.sin(27*a))
  pupil=ease(.046+.0024*math.cos(a*3+.51),.052+.0024*math.cos(a*3+.51),rad) if z>0 else 1
  lim=ease(.079+.0018*math.cos(9*a+.51),.108,rad) if z>0 else 1
  m=pupil*(1-lim);msk[i].value=m*.86
  ring=math.exp(-((rad-(.063+.002*math.sin(a*11)))/.0052)**2)
  crypt=(.53+.27*math.cos(a*32+rad*540)+.2*math.cos(a*19-rad*270))*(.78+.22*math.sin(a-.71)**2)
  warm=.78+.38*crypt+.13*ring+.11*math.sin(a-.31)
  iris=(.225*warm,.095*warm,.029*warm)
  dark=(.0048,.0029,.0022);edge=(.023,.011,.007)
  tone[i].color=(*(dark[k]*(1-pupil)*(1-lim)+iris[k]*m+lim*edge[k] for k in range(3)),1.)
# Lid material is separate from head coat, so it can be adjusted without affecting the fur.
coat=bpy.data.materials['LP | Warm gold head'];lid=coat.copy();lid.name='LP | Cinema eyelid skin'
bt=lid.node_tree;b=bt.nodes.get('Principled BSDF')
tx=node(bt,'ShaderNodeTexCoord','Object-space micro texture',-780,150)
n=node(bt,'ShaderNodeTexNoise','Fine eyelid grain',-550,160);cv(n,'Scale',144);cv(n,'Detail',2.4);lk(bt,tx,'Object',n,'Vector')
cc=pal(bt,n,'Fac','Warm crease pigment',(-275,340),[(.12,(.351,.149,.052,1)),(.85,(.482,.235,.083,1))])
lk(bt,cc,'Color',b,'Base Color')
bu=node(bt,'ShaderNodeBump','Subtle skin relief',-240,-140);cv(bu,'Strength',.15);cv(bu,'Distance',.00043);lk(bt,n,'Fac',bu,'Height');lk(bt,bu,'Normal',b,'Normal')
cv(b,'Subsurface',.038);cv(b,'Subsurface Radius',(.070,.032,.019));cv(b,'Subsurface Color',(.47,.204,.067,1));cv(b,'Roughness',.52)
for o in bpy.data.objects:
 if o.name.startswith('Upper eyelid • Blink key '):o.data.materials[0]=lid
water=bpy.data.materials['LP | Warm lower waterline'];bw=water.node_tree.nodes.get('Principled BSDF')
cv(bw,'Clearcoat',.43);cv(bw,'Clearcoat Roughness',.18)
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
