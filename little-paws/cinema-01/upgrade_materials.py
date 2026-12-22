"""Original procedural look development, Blender 3.6.23. Geometry untouched."""
import bpy,sys
from pathlib import Path
p=Path(sys.argv[-1]).resolve()
assert bpy.app.version==(3,6,23)
def edit(name,reset=True):
 m=bpy.data.materials[name];nt=m.node_tree
 if reset:
  nt.nodes.clear();bs=nt.nodes.new('ShaderNodeBsdfPrincipled');out=nt.nodes.new('ShaderNodeOutputMaterial')
  out.location=(1090,180);bs.location=(780,180);nt.links.new(bs.outputs[0],out.inputs['Surface'])
 else: bs=nt.nodes.get('Principled BSDF')
 return m,nt,bs
def node(t,id,name,x,y):
 a=t.nodes.new(id);a.label=name;a.location=(x,y);return a
def seti(n,key,v):n.inputs[key].default_value=v
def link(t,a,src,b,dst):t.links.new(a.outputs[src],b.inputs[dst])
def noise(t,tx,name,s,d,x,y):
 a=node(t,'ShaderNodeTexNoise',name,x,y)
 seti(a,'Scale',s);seti(a,'Detail',d);seti(a,'Roughness',.63);link(t,tx,'Object',a,'Vector');return a
def ramp(t,src,key,stops,n,x,y):
 a=node(t,'ShaderNodeValToRGB',n,x,y);e=a.color_ramp.elements
 for i,(p,c) in enumerate(stops):
  b=e[i] if i<2 else e.new(p);b.position=p;b.color=c if isinstance(c,tuple) else (c,c,c,1)
 link(t,src,key,a,'Fac');return a
def bump(t,src,key,strength,dist,n,x,y):
 a=node(t,'ShaderNodeBump',n,x,y);seti(a,'Strength',strength);seti(a,'Distance',dist);link(t,src,key,a,'Height');return a
m,t,b=edit('LP | Pebbled natural nose')
tx=node(t,'ShaderNodeTexCoord','Rest object space • no UV seam',-1000,180)
v=node(t,'ShaderNodeTexVoronoi','Canine leather • pebble boundaries',-780,380);v.feature='DISTANCE_TO_EDGE';seti(v,'Scale',84);seti(v,'Randomness',.83);link(t,tx,'Object',v,'Vector')
fine=noise(t,tx,'Microscopic leather grain',376,2.0,-790,-100)
mar=noise(t,tx,'Regional melanin and wetting',13,3.2,-790,-460)
rounding=ramp(t,v,'Distance',[(.008,.017),(.098,.57),(.234,1)],'Recessed channels, rounded plateaus',-515,425)
tint=ramp(t,mar,'Fac',[(.19,(.017,.010,.009,1)),(.79,(.054,.034,.027,1)),(.49,(.029,.018,.015,1))],'Warm charcoal pigment',-505,-305)
wr=ramp(t,mar,'Fac',[(.25,.24),(.77,.43)],'Patchy moisture roughness',-205,-450)
micro=bump(t,fine,'Fac',.18,.0011,'Micro grain',-260,118)
peb=bump(t,rounding,'Color',.34,.0052,'Primary pebbled relief',65,310);link(t,micro,'Normal',peb,'Normal')
link(t,peb,'Normal',b,'Normal');link(t,peb,'Normal',b,'Clearcoat Normal')
link(t,tint,'Color',b,'Base Color');link(t,wr,'Color',b,'Roughness')
seti(b,'Specular',.44);seti(b,'IOR',1.44);seti(b,'Clearcoat',.36);seti(b,'Clearcoat Roughness',.18)
m['cinema_lookdev']='01: original object-space Pebble + Micrograin + Moisture'
for key,config in {
 'LP | Mouth and lid rims':((.056,.021,.017,1),(.111,.053,.038,1),.45,.61,186,.0015,.13),
 'LP | Recessed nostril lining':((.005,.003,.002,1),(.015,.008,.006,1),.35,.52,152,.0012,.17),
 'LP | Warm lower waterline':((.059,.023,.018,1),(.122,.067,.044,1),.25,.40,200,.0007,.31),
 'LP | Soft inner ear':((.224,.075,.050,1),(.462,.211,.148,1),.56,.70,98,.0043,.08)
}.items():
 c0,c1,r0,r1,sc,dist,clear=config
 m,t,b=edit(key);tx=node(t,'ShaderNodeTexCoord','Seamless rest object space',-1000,100)
 n=noise(t,tx,'Natural pigment region',14,4,-780,220)
 fn=noise(t,tx,'Fine surface relief',sc,2.7,-780,-220)
 tint=ramp(t,n,'Fac',[(.22,c0),(.82,c1)],'Pigment tint',-475,350)
 rr=ramp(t,n,'Fac',[(.22,r0),(.76,r1)],'Roughness variation',-475,35)
 bu=bump(t,fn,'Fac',.2,dist,'Soft microrelief',-210,-220)
 link(t,tint,'Color',b,'Base Color');link(t,rr,'Color',b,'Roughness');link(t,bu,'Normal',b,'Normal')
 if 'ear' in key:
  seti(b,'Subsurface',.074);seti(b,'Subsurface Radius',(.077,.034,.018));seti(b,'Subsurface Color',(.53,.24,.18,1))
 seti(b,'Clearcoat',clear);seti(b,'Clearcoat Roughness',.24)
 m['cinema_lookdev']='01: original object-space pigment, microrelief, roughness'
p.parent.mkdir(exist_ok=True,parents=True)
bpy.ops.wm.save_as_mainfile(filepath=str(p),compress=True)
